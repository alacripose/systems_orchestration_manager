/* Does Dzn refuse image->buffer copies, or did the image lack TRANSFER_SRC_BIT?
 *
 * Buffy's claim, load-bearing for the whole design:
 *   "vkCmdCopyImageToBuffer is refused by Dzn; a linear-tiling colour attachment removes the D3D12 device"
 *   probes/nvbridge_fill.c:190   image_info.usage = VK_IMAGE_USAGE_COLOR_ATTACHMENT_BIT;
 *
 * That image declares COLOR_ATTACHMENT only. Vulkan requires TRANSFER_SRC usage for a copy OUT of an
 * image, so the copy is invalid by spec, whatever the driver. A validation layer reports it as a
 * command buffer that cannot end; without validation it is undefined behaviour that often looks like
 * a driver refusing the command.
 *
 * So this test is the same operation with the usage flag present. Same adapter, same driver, same
 * command. If the clear colour arrives in the mapped buffer, the readback works and the "refused by
 * Dzn" conclusion was the missing flag.
 *
 * Both cases are run so the difference is the measurement rather than the argument:
 *
 *   A. COLOR_ATTACHMENT only          -> the copy must not be used on such an image
 *   B. COLOR_ATTACHMENT | TRANSFER_SRC -> the copy must carry the pixels back
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <vulkan/vulkan.h>

static VkInstance instance;
static VkPhysicalDevice phys;
static VkDevice device;
static VkQueue queue;
static VkPhysicalDeviceMemoryProperties memprops;

static uint32_t find_memory(VkMemoryRequirements req, VkMemoryPropertyFlags want) {
    for (uint32_t i = 0; i < memprops.memoryTypeCount; i++) {
        if ((req.memoryTypeBits & (1u << i)) && (memprops.memoryTypes[i].propertyFlags & want) == want) {
            return i;
        }
    }
    return UINT32_MAX;
}

/* Run one clear-and-copy with the given usage flags and report what came back. */
static int clear_and_copy(VkImageUsageFlags usage, unsigned char out_rgba[4]) {
    const uint32_t W = 8, H = 8;
    const VkDeviceSize bytes = (VkDeviceSize)W * H * 4;

    VkImageCreateInfo img = { VK_STRUCTURE_TYPE_IMAGE_CREATE_INFO };
    img.imageType = VK_IMAGE_TYPE_2D;
    img.extent = (VkExtent3D){ W, H, 1 };
    img.format = VK_FORMAT_R8G8B8A8_UNORM;
    img.mipLevels = 1;
    img.arrayLayers = 1;
    img.samples = VK_SAMPLE_COUNT_1_BIT;
    img.tiling = VK_IMAGE_TILING_OPTIMAL;
    img.usage = usage;
    img.sharingMode = VK_SHARING_MODE_EXCLUSIVE;
    img.initialLayout = VK_IMAGE_LAYOUT_UNDEFINED;

    VkImage image;
    VkResult r = vkCreateImage(device, &img, NULL, &image);
    if (r != VK_SUCCESS) { printf("       image-create -> %d\n", (int)r); return -1; }

    VkMemoryRequirements ireq;
    vkGetImageMemoryRequirements(device, image, &ireq);
    VkMemoryAllocateInfo imai = { VK_STRUCTURE_TYPE_MEMORY_ALLOCATE_INFO };
    imai.allocationSize = ireq.size;
    imai.memoryTypeIndex = find_memory(ireq, VK_MEMORY_PROPERTY_DEVICE_LOCAL_BIT);
    VkDeviceMemory imem;
    if (vkAllocateMemory(device, &imai, NULL, &imem) != VK_SUCCESS) return -1;
    if (vkBindImageMemory(device, image, imem, 0) != VK_SUCCESS) return -1;

    VkBufferCreateInfo bci = { VK_STRUCTURE_TYPE_BUFFER_CREATE_INFO };
    bci.size = bytes;
    bci.usage = VK_BUFFER_USAGE_TRANSFER_DST_BIT;
    bci.sharingMode = VK_SHARING_MODE_EXCLUSIVE;
    VkBuffer buffer;
    if (vkCreateBuffer(device, &bci, NULL, &buffer) != VK_SUCCESS) return -1;

    VkMemoryRequirements breq;
    vkGetBufferMemoryRequirements(device, buffer, &breq);
    VkMemoryAllocateInfo bmai = { VK_STRUCTURE_TYPE_MEMORY_ALLOCATE_INFO };
    bmai.allocationSize = breq.size;
    bmai.memoryTypeIndex = find_memory(breq, VK_MEMORY_PROPERTY_HOST_VISIBLE_BIT);
    VkDeviceMemory bmem;
    if (vkAllocateMemory(device, &bmai, NULL, &bmem) != VK_SUCCESS) return -1;
    if (vkBindBufferMemory(device, buffer, bmem, 0) != VK_SUCCESS) return -1;

    VkCommandPoolCreateInfo pci = { VK_STRUCTURE_TYPE_COMMAND_POOL_CREATE_INFO };
    pci.queueFamilyIndex = 0;
    VkCommandPool pool;
    vkCreateCommandPool(device, &pci, NULL, &pool);
    VkCommandBufferAllocateInfo cbai = { VK_STRUCTURE_TYPE_COMMAND_BUFFER_ALLOCATE_INFO };
    cbai.commandPool = pool;
    cbai.level = VK_COMMAND_BUFFER_LEVEL_PRIMARY;
    cbai.commandBufferCount = 1;
    VkCommandBuffer cmd;
    vkAllocateCommandBuffers(device, &cbai, &cmd);
    VkCommandBufferBeginInfo bi = { VK_STRUCTURE_TYPE_COMMAND_BUFFER_BEGIN_INFO };
    bi.flags = VK_COMMAND_BUFFER_USAGE_ONE_TIME_SUBMIT_BIT;
    vkBeginCommandBuffer(cmd, &bi);

    VkImageSubresourceRange range = { VK_IMAGE_ASPECT_COLOR_BIT, 0, 1, 0, 1 };
    VkImageMemoryBarrier b = { VK_STRUCTURE_TYPE_IMAGE_MEMORY_BARRIER };
    b.oldLayout = VK_IMAGE_LAYOUT_UNDEFINED;
    b.newLayout = VK_IMAGE_LAYOUT_TRANSFER_DST_OPTIMAL;
    b.srcQueueFamilyIndex = b.dstQueueFamilyIndex = VK_QUEUE_FAMILY_IGNORED;
    b.image = image;
    b.subresourceRange = range;
    b.srcAccessMask = 0;
    b.dstAccessMask = VK_ACCESS_TRANSFER_WRITE_BIT;
    vkCmdPipelineBarrier(cmd, VK_PIPELINE_STAGE_TOP_OF_PIPE_BIT, VK_PIPELINE_STAGE_TRANSFER_BIT,
                         0, 0, NULL, 0, NULL, 1, &b);

    /* A colour no format would produce by accident: green. */
    VkClearColorValue green = { .float32 = { 0.0f, 1.0f, 0.0f, 1.0f } };
    vkCmdClearColorImage(cmd, image, VK_IMAGE_LAYOUT_TRANSFER_DST_OPTIMAL, &green, 1, &range);

    VkImageMemoryBarrier b2 = b;
    b2.oldLayout = VK_IMAGE_LAYOUT_TRANSFER_DST_OPTIMAL;
    b2.newLayout = VK_IMAGE_LAYOUT_GENERAL;
    b2.srcAccessMask = VK_ACCESS_TRANSFER_WRITE_BIT;
    b2.dstAccessMask = VK_ACCESS_TRANSFER_READ_BIT;
    vkCmdPipelineBarrier(cmd, VK_PIPELINE_STAGE_TRANSFER_BIT, VK_PIPELINE_STAGE_TRANSFER_BIT,
                         0, 0, NULL, 0, NULL, 1, &b2);

    VkBufferImageCopy region = {0};
    region.imageSubresource = (VkImageSubresourceLayers){ VK_IMAGE_ASPECT_COLOR_BIT, 0, 0, 1 };
    region.imageExtent = (VkExtent3D){ W, H, 1 };
    vkCmdCopyImageToBuffer(cmd, image, VK_IMAGE_LAYOUT_GENERAL, buffer, 1, &region);

    VkResult end = vkEndCommandBuffer(cmd);
    printf("       vkEndCommandBuffer -> %d\n", (int)end);
    if (end != VK_SUCCESS) return -1;

    VkSubmitInfo si = { VK_STRUCTURE_TYPE_SUBMIT_INFO };
    si.commandBufferCount = 1;
    si.pCommandBuffers = &cmd;
    if (vkQueueSubmit(queue, 1, &si, VK_NULL_HANDLE) != VK_SUCCESS) return -1;
    if (vkQueueWaitIdle(queue) != VK_SUCCESS) return -1;

    void *mapped = NULL;
    if (vkMapMemory(device, bmem, 0, bytes, 0, &mapped) != VK_SUCCESS) return -1;
    memcpy(out_rgba, mapped, 4);
    vkUnmapMemory(device, bmem);
    return 0;
}

int main(void) {
    VkApplicationInfo app = { VK_STRUCTURE_TYPE_APPLICATION_INFO };
    app.apiVersion = VK_API_VERSION_1_0;
    VkInstanceCreateInfo ici = { VK_STRUCTURE_TYPE_INSTANCE_CREATE_INFO };
    ici.pApplicationInfo = &app;
    if (vkCreateInstance(&ici, NULL, &instance) != VK_SUCCESS) return 1;

    uint32_t n = 0;
    vkEnumeratePhysicalDevices(instance, &n, NULL);
    VkPhysicalDevice *devs = calloc(n, sizeof(*devs));
    vkEnumeratePhysicalDevices(instance, &n, devs);
    VkPhysicalDeviceProperties props;
    phys = VK_NULL_HANDLE;
    for (uint32_t i = 0; i < n; i++) {
        vkGetPhysicalDeviceProperties(devs[i], &props);
        printf("       adapter: %s  api %u.%u.%u\n", props.deviceName,
               VK_API_VERSION_MAJOR(props.apiVersion), VK_API_VERSION_MINOR(props.apiVersion),
               VK_API_VERSION_PATCH(props.apiVersion));
        if (strstr(props.deviceName, "Direct3D12") || strstr(props.deviceName, "Dzn")) phys = devs[i];
    }
    if (phys == VK_NULL_HANDLE) { printf("no Dzn adapter\n"); return 1; }

    float prio = 1.0f;
    VkDeviceQueueCreateInfo qci = { VK_STRUCTURE_TYPE_DEVICE_QUEUE_CREATE_INFO };
    qci.queueFamilyIndex = 0;
    qci.queueCount = 1;
    qci.pQueuePriorities = &prio;
    VkDeviceCreateInfo dci = { VK_STRUCTURE_TYPE_DEVICE_CREATE_INFO };
    dci.queueCreateInfoCount = 1;
    dci.pQueueCreateInfos = &qci;
    if (vkCreateDevice(phys, &dci, NULL, &device) != VK_SUCCESS) return 1;
    vkGetDeviceQueue(device, 0, 0, &queue);
    vkGetPhysicalDeviceMemoryProperties(phys, &memprops);

    unsigned char rgba[4] = {0};

    printf("\nA. the image exactly as nvbridge_fill.c declares it (COLOR_ATTACHMENT only)\n");
    int a = clear_and_copy(VK_IMAGE_USAGE_COLOR_ATTACHMENT_BIT, rgba);
    printf("       result: %s  pixel %u %u %u %u\n",
           a == 0 ? "ended" : "did not end", rgba[0], rgba[1], rgba[2], rgba[3]);

    memset(rgba, 0, 4);
    printf("\nB. the same image with TRANSFER_SRC present\n");
    int b = clear_and_copy(VK_IMAGE_USAGE_COLOR_ATTACHMENT_BIT | VK_IMAGE_USAGE_TRANSFER_SRC_BIT, rgba);
    printf("       result: %s  pixel %u %u %u %u\n",
           b == 0 ? "ended" : "did not end", rgba[0], rgba[1], rgba[2], rgba[3]);

    int carried = b == 0 && rgba[1] > 200 && rgba[0] < 60 && rgba[2] < 60;
    printf("\n");
    if (carried) {
        printf("RESULT: the copy WORKS on Dzn with TRANSFER_SRC declared.\n");
        printf("        The green clear arrived in the mapped buffer.\n");
        printf("        So 'Dzn refuses image->buffer copies' was a missing usage flag,\n");
        printf("        and the frame can leave the GPU.\n");
        return 0;
    }
    printf("RESULT: the copy did not carry the clear colour even with TRANSFER_SRC.\n");
    printf("        The driver really does refuse it, and the refusal stands.\n");
    return 2;
}
