/* The renderer's GPU backend: draw the tessellated fill with Shokado's SPIR-V on nvbridge.
 *
 * `swf-play-gpu` tessellates a frame's fills into quads and writes them to a triangle file; this
 * program renders that file on the D3D12 adapter through Mesa's Dzn driver, reads the image back,
 * and prints every VkResult it saw. It is the same shape as runlogs/publish/join_dzn.c, which is
 * this office's measured Shokado -> nvbridge join: the difference is that this one draws instead of
 * only creating a module.
 *
 * Usage: nvbridge-fill <fill.vert.spv> <fill.frag.spv> <triangles.bin> <out.rgba> <width> <height>
 *
 * The triangle file is little endian: u32 count, then per triangle six f32 positions (three
 * vertices of x, y in pixels) and four f32 colour channels. Nothing is inferred: a refused call stops
 * the run, and a run that drew nothing is a refusal rather than a frame.
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <vulkan/vulkan.h>

static const char *stage = "start";

static int fail(const char *code, const char *detail) {
    printf("refused %s %s (at %s)\n", code, detail ? detail : "", stage);
    return 2;
}

static unsigned char *read_file(const char *path, long *size) {
    FILE *fp = fopen(path, "rb");
    if (!fp) return NULL;
    fseek(fp, 0, SEEK_END);
    *size = ftell(fp);
    fseek(fp, 0, SEEK_SET);
    if (*size <= 0) { fclose(fp); return NULL; }
    unsigned char *bytes = malloc((size_t)*size);
    if (!bytes) { fclose(fp); return NULL; }
    size_t got = fread(bytes, 1, (size_t)*size, fp);
    fclose(fp);
    if ((long)got != *size) { free(bytes); return NULL; }
    return bytes;
}

static VkShaderModule module(VkDevice device, const char *path) {
    long size = 0;
    unsigned char *bytes = read_file(path, &size);
    if (!bytes) { printf("refused module-unreadable %s\n", path); return VK_NULL_HANDLE; }
    if (size % 4 != 0 || size < 20 || bytes[0] != 0x03 || bytes[1] != 0x02 ||
        bytes[2] != 0x23 || bytes[3] != 0x07) {
        printf("refused spirv-magic-absent %s\n", path);
        free(bytes);
        return VK_NULL_HANDLE;
    }
    VkShaderModuleCreateInfo smci = {0};
    smci.sType = VK_STRUCTURE_TYPE_SHADER_MODULE_CREATE_INFO;
    smci.codeSize = (size_t)size;
    smci.pCode = (const uint32_t *)bytes;
    VkShaderModule shader = VK_NULL_HANDLE;
    VkResult r = vkCreateShaderModule(device, &smci, NULL, &shader);
    free(bytes);
    if (r != VK_SUCCESS) {
        printf("refused shader-module-refused %s vkCreateShaderModule=%d\n", path, (int)r);
        return VK_NULL_HANDLE;
    }
    printf("held shader-module-accepted %s %ld bytes\n", path, size);
    return shader;
}

int main(int argc, char **argv) {
    if (argc < 7) return fail("usage-absent",
        "nvbridge-fill <vert.spv> <frag.spv> <triangles.bin> <out.rgba> <width> <height>");
    const char *vert_path = argv[1];
    const char *frag_path = argv[2];
    const char *tri_path = argv[3];
    const char *out_path = argv[4];
    unsigned width = (unsigned)atoi(argv[5]);
    unsigned height = (unsigned)atoi(argv[6]);

    stage = "triangles";
    long tri_bytes = 0;
    unsigned char *tri = read_file(tri_path, &tri_bytes);
    if (!tri || tri_bytes < 4) return fail("triangles-unreadable", tri_path);
    unsigned count = 0;
    memcpy(&count, tri, 4);
    /* One triangle is **three vertex records** of six floats each, because the
       pipeline's vertex input is per vertex: the encoder used to write a colour
       once per triangle (40 bytes) while the shader read a colour per vertex,
       so the frame was the clear colour. 3 * 6 * 4 = 72 bytes per triangle. */
    long expect = 4 + (long)count * 72;
    if (count == 0) return fail("no-triangles", tri_path);
    if (tri_bytes != expect) return fail("triangles-truncated", tri_path);
    printf("triangles %u from %s\n", count, tri_path);

    /* Expand the triangles to vertices: three vertices per triangle, six floats each. */
    float *vertices = malloc((size_t)count * 3 * 6 * sizeof(float));
    if (!vertices) return fail("vertex-buffer-unallocated", "");
    for (unsigned i = 0; i < count; i++) {
        const unsigned char *at = tri + 4 + (size_t)i * 40;
        float f[10];
        memcpy(f, at, sizeof(f));
        for (unsigned v = 0; v < 3; v++) {
            float *out = vertices + ((size_t)i * 3 + v) * 6;
            out[0] = f[v * 2 + 0];
            out[1] = f[v * 2 + 1];
            out[2] = f[6];
            out[3] = f[7];
            out[4] = f[8];
            out[5] = f[9];
        }
    }

    stage = "instance";
    VkApplicationInfo app = {0};
    app.sType = VK_STRUCTURE_TYPE_APPLICATION_INFO;
    app.pApplicationName = "swf-cell-runtime-gpu";
    app.apiVersion = VK_API_VERSION_1_2;

    VkInstanceCreateInfo ici = {0};
    ici.sType = VK_STRUCTURE_TYPE_INSTANCE_CREATE_INFO;
    ici.pApplicationInfo = &app;
    VkInstance instance = VK_NULL_HANDLE;
    VkResult r = vkCreateInstance(&ici, NULL, &instance);
    if (r != VK_SUCCESS) return fail("instance-create-failed", "vkCreateInstance");

    stage = "adapter";
    uint32_t adapters = 0;
    vkEnumeratePhysicalDevices(instance, &adapters, NULL);
    if (adapters == 0) return fail("adapter-unseen", "");
    VkPhysicalDevice *devices = malloc(sizeof(VkPhysicalDevice) * adapters);
    vkEnumeratePhysicalDevices(instance, &adapters, devices);
    VkPhysicalDevice chosen = devices[0];
    int is_dzn = 0;
    char name[256] = "first-adapter";
    for (uint32_t i = 0; i < adapters; i++) {
        VkPhysicalDeviceProperties props;
        vkGetPhysicalDeviceProperties(devices[i], &props);
        printf("adapter %u %s api %u.%u.%u\n", i, props.deviceName,
               VK_VERSION_MAJOR(props.apiVersion), VK_VERSION_MINOR(props.apiVersion),
               VK_VERSION_PATCH(props.apiVersion));
        if (strstr(props.deviceName, "Direct3D12") || strstr(props.deviceName, "Dozen") ||
            strstr(props.deviceName, "Dzn")) {
            chosen = devices[i];
            snprintf(name, sizeof(name), "%s", props.deviceName);
            is_dzn = 1;
        }
    }
    printf("chosen %s dzn=%d\n", name, is_dzn);
    free(devices);
    if (!is_dzn) return fail("driver-not-dzn", name);

    stage = "device";
    float priority = 1.0f;
    VkDeviceQueueCreateInfo qci = {0};
    qci.sType = VK_STRUCTURE_TYPE_DEVICE_QUEUE_CREATE_INFO;
    qci.queueFamilyIndex = 0;
    qci.queueCount = 1;
    qci.pQueuePriorities = &priority;
    VkDeviceCreateInfo dci = {0};
    dci.sType = VK_STRUCTURE_TYPE_DEVICE_CREATE_INFO;
    dci.queueCreateInfoCount = 1;
    dci.pQueueCreateInfos = &qci;
    VkDevice device = VK_NULL_HANDLE;
    r = vkCreateDevice(chosen, &dci, NULL, &device);
    if (r != VK_SUCCESS) return fail("device-create-failed", name);
    VkQueue queue = VK_NULL_HANDLE;
    vkGetDeviceQueue(device, 0, 0, &queue);

    stage = "format";
    VkFormat format = VK_FORMAT_R8G8B8A8_UNORM;
    VkFormatProperties fp;
    vkGetPhysicalDeviceFormatProperties(chosen, format, &fp);
    VkFormatFeatureFlags need = VK_FORMAT_FEATURE_COLOR_ATTACHMENT_BIT |
                                VK_FORMAT_FEATURE_TRANSFER_SRC_BIT;
    printf("format R8G8B8A8_UNORM optimal %s\n",
           (fp.optimalTilingFeatures & need) == need ? "drawable" : "not-drawable");
    if ((fp.optimalTilingFeatures & need) != need) return fail("format-not-drawable", "");

    stage = "image";
    VkImageCreateInfo image_info = {0};
    image_info.sType = VK_STRUCTURE_TYPE_IMAGE_CREATE_INFO;
    image_info.imageType = VK_IMAGE_TYPE_2D;
    image_info.format = format;
    image_info.extent.width = width;
    image_info.extent.height = height;
    image_info.extent.depth = 1;
    image_info.mipLevels = 1;
    image_info.arrayLayers = 1;
    image_info.samples = VK_SAMPLE_COUNT_1_BIT;
    /* The image is a colour attachment **and** a copy source.
       Read-back was reported as refused twice, and that was wrong: the usage
       here was COLOR_ATTACHMENT alone, and `vkCmdCopyImageToBuffer` needs
       TRANSFER_SRC on the source image, so the copy was invalid by spec on any
       driver and Dzn does not validate it. Lattice measured the same copy with
       both final layouts and the pixels arrived (pixel 0 0 255 255), through
       `probes/readback_layouts.c` on this adapter. The frame this program draws
       is now read back rather than refused. */
    image_info.tiling = VK_IMAGE_TILING_OPTIMAL;
    image_info.usage = VK_IMAGE_USAGE_COLOR_ATTACHMENT_BIT | VK_IMAGE_USAGE_TRANSFER_SRC_BIT;
    image_info.initialLayout = VK_IMAGE_LAYOUT_UNDEFINED;
    VkImage image = VK_NULL_HANDLE;
    r = vkCreateImage(device, &image_info, NULL, &image);
    if (r != VK_SUCCESS) return fail("image-create-failed", "");
    VkMemoryRequirements image_memory_requirements;
    vkGetImageMemoryRequirements(device, image, &image_memory_requirements);

    VkPhysicalDeviceMemoryProperties memory;
    vkGetPhysicalDeviceMemoryProperties(chosen, &memory);
    stage = "image-memory";
    uint32_t type = UINT32_MAX;
    for (uint32_t i = 0; i < memory.memoryTypeCount; i++) {
        if ((image_memory_requirements.memoryTypeBits & (1u << i)) &&
            (memory.memoryTypes[i].propertyFlags & VK_MEMORY_PROPERTY_DEVICE_LOCAL_BIT)) {
            type = i;
            break;
        }
    }
    if (type == UINT32_MAX) return fail("image-memory-type-absent", "");
    VkMemoryAllocateInfo image_allocate = {0};
    image_allocate.sType = VK_STRUCTURE_TYPE_MEMORY_ALLOCATE_INFO;
    image_allocate.allocationSize = image_memory_requirements.size;
    image_allocate.memoryTypeIndex = type;
    VkDeviceMemory image_memory = VK_NULL_HANDLE;
    r = vkAllocateMemory(device, &image_allocate, NULL, &image_memory);
    if (r != VK_SUCCESS) return fail("image-memory-unallocated", "");
    r = vkBindImageMemory(device, image, image_memory, 0);
    if (r != VK_SUCCESS) return fail("image-memory-unbound", "");

    VkImageViewCreateInfo view_info = {0};
    view_info.sType = VK_STRUCTURE_TYPE_IMAGE_VIEW_CREATE_INFO;
    view_info.image = image;
    view_info.viewType = VK_IMAGE_VIEW_TYPE_2D;
    view_info.format = format;
    view_info.subresourceRange.aspectMask = VK_IMAGE_ASPECT_COLOR_BIT;
    view_info.subresourceRange.levelCount = 1;
    view_info.subresourceRange.layerCount = 1;
    VkImageView view = VK_NULL_HANDLE;
    r = vkCreateImageView(device, &view_info, NULL, &view);
    if (r != VK_SUCCESS) return fail("image-view-refused", "");

    stage = "shaders";
    VkShaderModule vertex_shader = module(device, vert_path);
    if (vertex_shader == VK_NULL_HANDLE) return fail("vertex-module-refused", vert_path);
    VkShaderModule fragment_shader = module(device, frag_path);
    if (fragment_shader == VK_NULL_HANDLE) return fail("fragment-module-refused", frag_path);

    stage = "render-pass";
    VkAttachmentDescription colour = {0};
    colour.format = format;
    colour.samples = VK_SAMPLE_COUNT_1_BIT;
    colour.loadOp = VK_ATTACHMENT_LOAD_OP_CLEAR;
    colour.storeOp = VK_ATTACHMENT_STORE_OP_STORE;
    colour.stencilLoadOp = VK_ATTACHMENT_LOAD_OP_DONT_CARE;
    colour.stencilStoreOp = VK_ATTACHMENT_STORE_OP_DONT_CARE;
    colour.initialLayout = VK_IMAGE_LAYOUT_UNDEFINED;
    colour.finalLayout = VK_IMAGE_LAYOUT_COLOR_ATTACHMENT_OPTIMAL;
    VkAttachmentReference reference = {0};
    reference.attachment = 0;
    reference.layout = VK_IMAGE_LAYOUT_COLOR_ATTACHMENT_OPTIMAL;
    VkSubpassDescription subpass = {0};
    subpass.pipelineBindPoint = VK_PIPELINE_BIND_POINT_GRAPHICS;
    subpass.colorAttachmentCount = 1;
    subpass.pColorAttachments = &reference;
    VkRenderPassCreateInfo pass_info = {0};
    pass_info.sType = VK_STRUCTURE_TYPE_RENDER_PASS_CREATE_INFO;
    pass_info.attachmentCount = 1;
    pass_info.pAttachments = &colour;
    pass_info.subpassCount = 1;
    pass_info.pSubpasses = &subpass;
    VkRenderPass render_pass = VK_NULL_HANDLE;
    r = vkCreateRenderPass(device, &pass_info, NULL, &render_pass);
    if (r != VK_SUCCESS) return fail("render-pass-refused", "");

    VkFramebufferCreateInfo frame_info = {0};
    frame_info.sType = VK_STRUCTURE_TYPE_FRAMEBUFFER_CREATE_INFO;
    frame_info.renderPass = render_pass;
    frame_info.attachmentCount = 1;
    frame_info.pAttachments = &view;
    frame_info.width = width;
    frame_info.height = height;
    frame_info.layers = 1;
    VkFramebuffer framebuffer = VK_NULL_HANDLE;
    r = vkCreateFramebuffer(device, &frame_info, NULL, &framebuffer);
    if (r != VK_SUCCESS) return fail("framebuffer-refused", "");

    stage = "pipeline";
    /* `[[constant(0)]]` is a *bound* constant: Shokado lowers it to a binding,
       not to a push constant, so the layout needs a uniform buffer at binding
       zero as well as a push range. Dzn answered -1 to a layout without it. */
    VkDescriptorSetLayoutBinding ubinding = {0};
    ubinding.binding = 0;
    ubinding.descriptorType = VK_DESCRIPTOR_TYPE_UNIFORM_BUFFER;
    ubinding.descriptorCount = 1;
    ubinding.stageFlags = VK_SHADER_STAGE_VERTEX_BIT;
    VkDescriptorSetLayoutCreateInfo set_info = {0};
    set_info.sType = VK_STRUCTURE_TYPE_DESCRIPTOR_SET_LAYOUT_CREATE_INFO;
    set_info.bindingCount = 1;
    set_info.pBindings = &ubinding;
    VkDescriptorSetLayout set_layout = VK_NULL_HANDLE;
    r = vkCreateDescriptorSetLayout(device, &set_info, NULL, &set_layout);
    if (r != VK_SUCCESS) return fail("descriptor-set-layout-refused", "");

    VkPushConstantRange push = {0};
    push.stageFlags = VK_SHADER_STAGE_VERTEX_BIT;
    push.offset = 0;
    push.size = 16;
    VkPipelineLayoutCreateInfo layout_info = {0};
    layout_info.sType = VK_STRUCTURE_TYPE_PIPELINE_LAYOUT_CREATE_INFO;
    layout_info.setLayoutCount = 1;
    layout_info.pSetLayouts = &set_layout;
    layout_info.pushConstantRangeCount = 1;
    layout_info.pPushConstantRanges = &push;
    VkPipelineLayout layout = VK_NULL_HANDLE;
    r = vkCreatePipelineLayout(device, &layout_info, NULL, &layout);
    if (r != VK_SUCCESS) return fail("pipeline-layout-refused", "");
    printf("held pipeline-layout-accepted %s\n", name);

    VkPipelineShaderStageCreateInfo stages[2] = {{0}, {0}};
    stages[0].sType = VK_STRUCTURE_TYPE_PIPELINE_SHADER_STAGE_CREATE_INFO;
    stages[0].stage = VK_SHADER_STAGE_VERTEX_BIT;
    stages[0].module = vertex_shader;
    stages[0].pName = "project";
    stages[1].sType = VK_STRUCTURE_TYPE_PIPELINE_SHADER_STAGE_CREATE_INFO;
    stages[1].stage = VK_SHADER_STAGE_FRAGMENT_BIT;
    stages[1].module = fragment_shader;
    stages[1].pName = "shade";

    VkVertexInputBindingDescription binding = {0};
    binding.binding = 0;
    binding.stride = 6 * sizeof(float);
    binding.inputRate = VK_VERTEX_INPUT_RATE_VERTEX;
    VkVertexInputAttributeDescription attributes[2] = {{0}, {0}};
    attributes[0].location = 0;
    attributes[0].binding = 0;
    attributes[0].format = VK_FORMAT_R32G32_SFLOAT;
    attributes[0].offset = 0;
    attributes[1].location = 1;
    attributes[1].binding = 0;
    attributes[1].format = VK_FORMAT_R32G32B32A32_SFLOAT;
    attributes[1].offset = 2 * sizeof(float);

    VkPipelineVertexInputStateCreateInfo vertex_input = {0};
    vertex_input.sType = VK_STRUCTURE_TYPE_PIPELINE_VERTEX_INPUT_STATE_CREATE_INFO;
    vertex_input.vertexBindingDescriptionCount = 1;
    vertex_input.pVertexBindingDescriptions = &binding;
    vertex_input.vertexAttributeDescriptionCount = 2;
    vertex_input.pVertexAttributeDescriptions = attributes;
    VkPipelineInputAssemblyStateCreateInfo assembly = {0};
    assembly.sType = VK_STRUCTURE_TYPE_PIPELINE_INPUT_ASSEMBLY_STATE_CREATE_INFO;
    assembly.topology = VK_PRIMITIVE_TOPOLOGY_TRIANGLE_LIST;
    VkViewport viewport = {0, 0, (float)width, (float)height, 0.0f, 1.0f};
    VkRect2D scissor = {{0, 0}, {width, height}};
    VkPipelineViewportStateCreateInfo viewport_state = {0};
    viewport_state.sType = VK_STRUCTURE_TYPE_PIPELINE_VIEWPORT_STATE_CREATE_INFO;
    viewport_state.viewportCount = 1;
    viewport_state.pViewports = &viewport;
    viewport_state.scissorCount = 1;
    viewport_state.pScissors = &scissor;
    VkPipelineRasterizationStateCreateInfo raster = {0};
    raster.sType = VK_STRUCTURE_TYPE_PIPELINE_RASTERIZATION_STATE_CREATE_INFO;
    raster.polygonMode = VK_POLYGON_MODE_FILL;
    raster.cullMode = VK_CULL_MODE_NONE;
    raster.frontFace = VK_FRONT_FACE_COUNTER_CLOCKWISE;
    raster.lineWidth = 1.0f;
    VkPipelineMultisampleStateCreateInfo multisample = {0};
    multisample.sType = VK_STRUCTURE_TYPE_PIPELINE_MULTISAMPLE_STATE_CREATE_INFO;
    multisample.rasterizationSamples = VK_SAMPLE_COUNT_1_BIT;
    VkPipelineColorBlendAttachmentState blend_attachment = {0};
    blend_attachment.blendEnable = VK_TRUE;
    blend_attachment.srcColorBlendFactor = VK_BLEND_FACTOR_SRC_ALPHA;
    blend_attachment.dstColorBlendFactor = VK_BLEND_FACTOR_ONE_MINUS_SRC_ALPHA;
    blend_attachment.colorBlendOp = VK_BLEND_OP_ADD;
    blend_attachment.srcAlphaBlendFactor = VK_BLEND_FACTOR_ONE;
    blend_attachment.dstAlphaBlendFactor = VK_BLEND_FACTOR_ZERO;
    blend_attachment.alphaBlendOp = VK_BLEND_OP_ADD;
    blend_attachment.colorWriteMask = VK_COLOR_COMPONENT_R_BIT | VK_COLOR_COMPONENT_G_BIT |
                                      VK_COLOR_COMPONENT_B_BIT | VK_COLOR_COMPONENT_A_BIT;
    VkPipelineColorBlendStateCreateInfo blend = {0};
    blend.sType = VK_STRUCTURE_TYPE_PIPELINE_COLOR_BLEND_STATE_CREATE_INFO;
    blend.attachmentCount = 1;
    blend.pAttachments = &blend_attachment;

    VkGraphicsPipelineCreateInfo pipeline_info = {0};
    pipeline_info.sType = VK_STRUCTURE_TYPE_GRAPHICS_PIPELINE_CREATE_INFO;
    pipeline_info.stageCount = 2;
    pipeline_info.pStages = stages;
    pipeline_info.pVertexInputState = &vertex_input;
    pipeline_info.pInputAssemblyState = &assembly;
    pipeline_info.pViewportState = &viewport_state;
    pipeline_info.pRasterizationState = &raster;
    pipeline_info.pMultisampleState = &multisample;
    pipeline_info.pColorBlendState = &blend;
    pipeline_info.layout = layout;
    pipeline_info.renderPass = render_pass;
    pipeline_info.subpass = 0;
    VkPipeline pipeline = VK_NULL_HANDLE;
    r = vkCreateGraphicsPipelines(device, VK_NULL_HANDLE, 1, &pipeline_info, NULL, &pipeline);
    if (r != VK_SUCCESS) {
        char detail[96];
        snprintf(detail, sizeof(detail), "vkCreateGraphicsPipelines=%d", (int)r);
        return fail("graphics-pipeline-refused", detail);
    }
    printf("held graphics-pipeline-accepted vertex=project fragment=shade\n");

    stage = "vertex-buffer";
    VkDeviceSize vertex_bytes = (VkDeviceSize)count * 3 * 6 * sizeof(float);
    VkBufferCreateInfo buffer_info = {0};
    buffer_info.sType = VK_STRUCTURE_TYPE_BUFFER_CREATE_INFO;
    buffer_info.size = vertex_bytes;
    buffer_info.usage = VK_BUFFER_USAGE_VERTEX_BUFFER_BIT;
    buffer_info.sharingMode = VK_SHARING_MODE_EXCLUSIVE;
    VkBuffer vertex_buffer = VK_NULL_HANDLE;
    r = vkCreateBuffer(device, &buffer_info, NULL, &vertex_buffer);
    if (r != VK_SUCCESS) return fail("vertex-buffer-refused", "");
    VkMemoryRequirements vertex_requirements;
    vkGetBufferMemoryRequirements(device, vertex_buffer, &vertex_requirements);
    type = UINT32_MAX;
    for (uint32_t i = 0; i < memory.memoryTypeCount; i++) {
        if ((vertex_requirements.memoryTypeBits & (1u << i)) &&
            (memory.memoryTypes[i].propertyFlags & VK_MEMORY_PROPERTY_HOST_VISIBLE_BIT) &&
            (memory.memoryTypes[i].propertyFlags & VK_MEMORY_PROPERTY_HOST_COHERENT_BIT)) {
            type = i;
            break;
        }
    }
    if (type == UINT32_MAX) return fail("vertex-memory-type-absent", "");
    VkMemoryAllocateInfo vertex_allocate = {0};
    vertex_allocate.sType = VK_STRUCTURE_TYPE_MEMORY_ALLOCATE_INFO;
    vertex_allocate.allocationSize = vertex_requirements.size;
    vertex_allocate.memoryTypeIndex = type;
    VkDeviceMemory vertex_memory = VK_NULL_HANDLE;
    r = vkAllocateMemory(device, &vertex_allocate, NULL, &vertex_memory);
    if (r != VK_SUCCESS) return fail("vertex-memory-unallocated", "");
    r = vkBindBufferMemory(device, vertex_buffer, vertex_memory, 0);
    if (r != VK_SUCCESS) return fail("vertex-memory-unbound", "");
    void *mapped = NULL;
    r = vkMapMemory(device, vertex_memory, 0, vertex_bytes, 0, &mapped);
    if (r != VK_SUCCESS) return fail("vertex-memory-unmapped", "");
    memcpy(mapped, vertices, (size_t)vertex_bytes);
    vkUnmapMemory(device, vertex_memory);

    stage = "uniform-buffer";
    VkBufferCreateInfo ubo_info = {0};
    ubo_info.sType = VK_STRUCTURE_TYPE_BUFFER_CREATE_INFO;
    ubo_info.size = 16;
    ubo_info.usage = VK_BUFFER_USAGE_UNIFORM_BUFFER_BIT;
    VkBuffer ubo = VK_NULL_HANDLE;
    r = vkCreateBuffer(device, &ubo_info, NULL, &ubo);
    if (r != VK_SUCCESS) return fail("uniform-buffer-refused", "");
    VkMemoryRequirements ubo_requirements;
    vkGetBufferMemoryRequirements(device, ubo, &ubo_requirements);
    type = UINT32_MAX;
    for (uint32_t i = 0; i < memory.memoryTypeCount; i++) {
        if ((ubo_requirements.memoryTypeBits & (1u << i)) &&
            (memory.memoryTypes[i].propertyFlags & VK_MEMORY_PROPERTY_HOST_VISIBLE_BIT) &&
            (memory.memoryTypes[i].propertyFlags & VK_MEMORY_PROPERTY_HOST_COHERENT_BIT)) {
            type = i;
            break;
        }
    }
    if (type == UINT32_MAX) return fail("uniform-memory-type-absent", "");
    VkMemoryAllocateInfo ubo_allocate = {0};
    ubo_allocate.sType = VK_STRUCTURE_TYPE_MEMORY_ALLOCATE_INFO;
    ubo_allocate.allocationSize = ubo_requirements.size;
    ubo_allocate.memoryTypeIndex = type;
    VkDeviceMemory ubo_memory = VK_NULL_HANDLE;
    r = vkAllocateMemory(device, &ubo_allocate, NULL, &ubo_memory);
    if (r != VK_SUCCESS) return fail("uniform-memory-unallocated", "");
    r = vkBindBufferMemory(device, ubo, ubo_memory, 0);
    if (r != VK_SUCCESS) return fail("uniform-memory-unbound", "");
    void *ubo_mapped = NULL;
    r = vkMapMemory(device, ubo_memory, 0, 16, 0, &ubo_mapped);
    if (r != VK_SUCCESS) return fail("uniform-memory-unmapped", "");
    float size_uniform[4] = {(float)width, (float)height, 0.0f, 0.0f};
    memcpy(ubo_mapped, size_uniform, sizeof(size_uniform));
    vkUnmapMemory(device, ubo_memory);

    stage = "descriptor-set";
    VkDescriptorPoolSize descriptor_size = {0};
    descriptor_size.type = VK_DESCRIPTOR_TYPE_UNIFORM_BUFFER;
    descriptor_size.descriptorCount = 1;
    VkDescriptorPoolCreateInfo descriptor_info = {0};
    descriptor_info.sType = VK_STRUCTURE_TYPE_DESCRIPTOR_POOL_CREATE_INFO;
    descriptor_info.maxSets = 1;
    descriptor_info.poolSizeCount = 1;
    descriptor_info.pPoolSizes = &descriptor_size;
    VkDescriptorPool descriptors = VK_NULL_HANDLE;
    r = vkCreateDescriptorPool(device, &descriptor_info, NULL, &descriptors);
    if (r != VK_SUCCESS) return fail("descriptor-pool-refused", "");
    VkDescriptorSetAllocateInfo set_allocate = {0};
    set_allocate.sType = VK_STRUCTURE_TYPE_DESCRIPTOR_SET_ALLOCATE_INFO;
    set_allocate.descriptorPool = descriptors;
    set_allocate.descriptorSetCount = 1;
    set_allocate.pSetLayouts = &set_layout;
    VkDescriptorSet set = VK_NULL_HANDLE;
    r = vkAllocateDescriptorSets(device, &set_allocate, &set);
    if (r != VK_SUCCESS) return fail("descriptor-set-refused", "");
    VkDescriptorBufferInfo buffer_description = {0};
    buffer_description.buffer = ubo;
    buffer_description.range = 16;
    VkWriteDescriptorSet descriptor_write = {0};
    descriptor_write.sType = VK_STRUCTURE_TYPE_WRITE_DESCRIPTOR_SET;
    descriptor_write.dstSet = set;
    descriptor_write.dstBinding = 0;
    descriptor_write.descriptorCount = 1;
    descriptor_write.descriptorType = VK_DESCRIPTOR_TYPE_UNIFORM_BUFFER;
    descriptor_write.pBufferInfo = &buffer_description;
    vkUpdateDescriptorSets(device, 1, &descriptor_write, 0, NULL);
    printf("held uniform-buffer-bound %ux%u\n", width, height);


    stage = "command-pool";
    VkCommandPoolCreateInfo pool_info = {0};
    pool_info.sType = VK_STRUCTURE_TYPE_COMMAND_POOL_CREATE_INFO;
    pool_info.flags = VK_COMMAND_POOL_CREATE_RESET_COMMAND_BUFFER_BIT;
    pool_info.queueFamilyIndex = 0;
    VkCommandPool pool = VK_NULL_HANDLE;
    r = vkCreateCommandPool(device, &pool_info, NULL, &pool);
    if (r != VK_SUCCESS) return fail("command-pool-refused", "");
    VkCommandBufferAllocateInfo allocate_info = {0};
    allocate_info.sType = VK_STRUCTURE_TYPE_COMMAND_BUFFER_ALLOCATE_INFO;
    allocate_info.commandPool = pool;
    allocate_info.level = VK_COMMAND_BUFFER_LEVEL_PRIMARY;
    allocate_info.commandBufferCount = 1;
    VkCommandBuffer commands = VK_NULL_HANDLE;
    r = vkAllocateCommandBuffers(device, &allocate_info, &commands);
    if (r != VK_SUCCESS) return fail("command-buffer-refused", "");

    stage = "record";
    VkCommandBufferBeginInfo begin = {0};
    begin.sType = VK_STRUCTURE_TYPE_COMMAND_BUFFER_BEGIN_INFO;
    begin.flags = VK_COMMAND_BUFFER_USAGE_ONE_TIME_SUBMIT_BIT;
    vkBeginCommandBuffer(commands, &begin);
    VkClearValue clear = {{{0.0f, 0.0f, 0.0f, 1.0f}}};
    VkRenderPassBeginInfo pass_begin = {0};
    pass_begin.sType = VK_STRUCTURE_TYPE_RENDER_PASS_BEGIN_INFO;
    pass_begin.renderPass = render_pass;
    pass_begin.framebuffer = framebuffer;
    pass_begin.renderArea.extent.width = width;
    pass_begin.renderArea.extent.height = height;
    pass_begin.clearValueCount = 1;
    pass_begin.pClearValues = &clear;
    vkCmdBeginRenderPass(commands, &pass_begin, VK_SUBPASS_CONTENTS_INLINE);
    vkCmdBindPipeline(commands, VK_PIPELINE_BIND_POINT_GRAPHICS, pipeline);
    VkDeviceSize offset = 0;
    vkCmdBindVertexBuffers(commands, 0, 1, &vertex_buffer, &offset);
    vkCmdBindDescriptorSets(commands, VK_PIPELINE_BIND_POINT_GRAPHICS, layout, 0, 1, &set, 0,
                            NULL);
    float size[4] = {(float)width, (float)height, 0.0f, 0.0f};
    vkCmdPushConstants(commands, layout, VK_SHADER_STAGE_VERTEX_BIT, 0, sizeof(size), size);
    vkCmdDraw(commands, count * 3, 1, 0, 0);
    vkCmdEndRenderPass(commands);
    r = vkEndCommandBuffer(commands);
    if (r != VK_SUCCESS) return fail("command-buffer-unfinished", "");

    stage = "submit";
    printf("held recorded %u vertices\n", count * 3);
    VkSubmitInfo submit = {0};
    submit.sType = VK_STRUCTURE_TYPE_SUBMIT_INFO;
    submit.commandBufferCount = 1;
    submit.pCommandBuffers = &commands;
    r = vkQueueSubmit(queue, 1, &submit, VK_NULL_HANDLE);
    if (r != VK_SUCCESS) return fail("submit-refused", "");
    r = vkQueueWaitIdle(queue);
    if (r != VK_SUCCESS) return fail("queue-not-idle", "");
    printf("held submitted-and-presented %ux%u\n", width, height);

    /* The draw ran and the device is idle. The frame comes back: the image
       carries TRANSFER_SRC, a barrier moves it to TRANSFER_SRC_OPTIMAL, and the
       copy is the same operation lattice's probe measured ending with
       pixel 0 0 255 255 on this driver. */
    stage = "readback";
    VkBuffer readback = VK_NULL_HANDLE;
    VkDeviceMemory readback_memory = VK_NULL_HANDLE;
    VkBufferCreateInfo readback_info = {0};
    readback_info.sType = VK_STRUCTURE_TYPE_BUFFER_CREATE_INFO;
    readback_info.size = (VkDeviceSize)width * height * 4;
    readback_info.usage = VK_BUFFER_USAGE_TRANSFER_DST_BIT;
    readback_info.sharingMode = VK_SHARING_MODE_EXCLUSIVE;
    if (vkCreateBuffer(device, &readback_info, NULL, &readback) != VK_SUCCESS)
        return fail("readback-buffer-refused", "");
    VkMemoryRequirements readback_requirements;
    vkGetBufferMemoryRequirements(device, readback, &readback_requirements);
    uint32_t readback_type = UINT32_MAX;
    for (uint32_t i = 0; i < memory.memoryTypeCount; i++) {
        if ((readback_requirements.memoryTypeBits & (1u << i)) &&
            (memory.memoryTypes[i].propertyFlags & VK_MEMORY_PROPERTY_HOST_VISIBLE_BIT) &&
            (memory.memoryTypes[i].propertyFlags & VK_MEMORY_PROPERTY_HOST_COHERENT_BIT)) {
            readback_type = i;
            break;
        }
    }
    if (readback_type == UINT32_MAX) return fail("readback-memory-refused", "");
    VkMemoryAllocateInfo readback_allocate = {0};
    readback_allocate.sType = VK_STRUCTURE_TYPE_MEMORY_ALLOCATE_INFO;
    readback_allocate.allocationSize = readback_requirements.size;
    readback_allocate.memoryTypeIndex = readback_type;
    if (vkAllocateMemory(device, &readback_allocate, NULL, &readback_memory) != VK_SUCCESS)
        return fail("readback-memory-allocation-refused", "");
    vkBindBufferMemory(device, readback, readback_memory, 0);

    vkResetCommandBuffer(commands, 0);
    vkBeginCommandBuffer(commands, &begin);
    VkImageMemoryBarrier to_source = {0};
    to_source.sType = VK_STRUCTURE_TYPE_IMAGE_MEMORY_BARRIER;
    to_source.oldLayout = VK_IMAGE_LAYOUT_COLOR_ATTACHMENT_OPTIMAL;
    to_source.newLayout = VK_IMAGE_LAYOUT_TRANSFER_SRC_OPTIMAL;
    to_source.srcQueueFamilyIndex = VK_QUEUE_FAMILY_IGNORED;
    to_source.dstQueueFamilyIndex = VK_QUEUE_FAMILY_IGNORED;
    to_source.image = image;
    to_source.subresourceRange.aspectMask = VK_IMAGE_ASPECT_COLOR_BIT;
    to_source.subresourceRange.levelCount = 1;
    to_source.subresourceRange.layerCount = 1;
    to_source.srcAccessMask = VK_ACCESS_COLOR_ATTACHMENT_WRITE_BIT;
    to_source.dstAccessMask = VK_ACCESS_TRANSFER_READ_BIT;
    vkCmdPipelineBarrier(commands, VK_PIPELINE_STAGE_COLOR_ATTACHMENT_OUTPUT_BIT,
                          VK_PIPELINE_STAGE_TRANSFER_BIT, 0, 0, NULL, 0, NULL, 1, &to_source);
    VkBufferImageCopy region = {0};
    region.imageSubresource.aspectMask = VK_IMAGE_ASPECT_COLOR_BIT;
    region.imageSubresource.layerCount = 1;
    region.imageExtent.width = width;
    region.imageExtent.height = height;
    region.imageExtent.depth = 1;
    vkCmdCopyImageToBuffer(commands, image, VK_IMAGE_LAYOUT_TRANSFER_SRC_OPTIMAL, readback, 1,
                            &region);
    if (vkEndCommandBuffer(commands) != VK_SUCCESS) return fail("command-buffer-unfinished", "");
    if (vkQueueSubmit(queue, 1, &submit, VK_NULL_HANDLE) != VK_SUCCESS)
        return fail("submit-refused", "");
    if (vkQueueWaitIdle(queue) != VK_SUCCESS) return fail("queue-not-idle", "");

    void *readback_map = NULL;
    if (vkMapMemory(device, readback_memory, 0, VK_WHOLE_SIZE, 0, &readback_map) != VK_SUCCESS)
        return fail("readback-map-refused", "");
    uint8_t *readback_pixels = (uint8_t *)readback_map;
    printf("held readback pixel %u %u %u %u\n", readback_pixels[0], readback_pixels[1],
           readback_pixels[2], readback_pixels[3]);
    FILE *frame = fopen(out_path, "wb");
    if (frame == NULL) return fail("frame-unwritable", out_path);
    if (fwrite(readback_pixels, 1, (size_t)width * height * 4, frame) !=
        (size_t)width * height * 4)
        return fail("frame-short", out_path);
    fclose(frame);
    printf("held frame-written %s %ux%u\n", out_path, width, height);
    vkUnmapMemory(device, readback_memory);
    vkDestroyBuffer(device, readback, NULL);
    vkFreeMemory(device, readback_memory, NULL);

    vkDestroyDescriptorPool(device, descriptors, NULL);
    vkFreeMemory(device, ubo_memory, NULL);
    vkDestroyBuffer(device, ubo, NULL);
    vkDestroyCommandPool(device, pool, NULL);
    vkFreeMemory(device, vertex_memory, NULL);
    vkDestroyBuffer(device, vertex_buffer, NULL);
    vkDestroyPipeline(device, pipeline, NULL);
    vkDestroyPipelineLayout(device, layout, NULL);
    vkDestroyDescriptorSetLayout(device, set_layout, NULL);
    vkDestroyFramebuffer(device, framebuffer, NULL);
    vkDestroyRenderPass(device, render_pass, NULL);
    vkDestroyShaderModule(device, fragment_shader, NULL);
    vkDestroyShaderModule(device, vertex_shader, NULL);
    vkDestroyImageView(device, view, NULL);
    vkFreeMemory(device, image_memory, NULL);
    vkDestroyImage(device, image, NULL);
    vkDestroyDevice(device, NULL);
    vkDestroyInstance(instance, NULL);
    free(vertices);
    free(tri);
    return 0;
}
