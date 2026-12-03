/* Does Dzn actually refuse image->buffer copies, or is that the weaker implementation talking?
 *
 * Buffy's claim, from projects/swf-cell-runtime:
 *   "Dzn accepts the pipeline and the draw but refuses every image->buffer copy, and linear images kill
 *    the device."
 *
 * That is a strong claim about the driver, and it is load-bearing: if copies really are refused, a
 * rendered frame can never leave the GPU and the only path to a visible pixel is the cell rasterizer --
 * which is exactly the superseded path, and exactly why the screenshot was a grid of squares.
 *
 * vkCmdCopyImageToBuffer is not an extension. It is core Vulkan 1.0, and any driver that claims 1.0 has
 * to support it against a TRANSFER_SRC/TRANSFER_DST image. Dzn claiming 1.2 and refusing a 1.0 core
 * command would be a driver defect, not a design choice. So this probe tests it directly rather than
 * inheriting the conclusion.
 *
 * The test sequence is the minimum that proves a copy works:
 *   1. create an image with TRANSFER_SRC | TRANSFER_DST | COLOR_ATTACHMENT usage
 *   2. clear it to a known colour with vkCmdClearColorImage (a transfer op, no pipeline needed)
 *   3. copy it to a host-visible buffer
 *   4. map the buffer and read the four bytes back
 *
 * If the clear lands in the buffer, the copy path works and the frame can leave the GPU.
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <vulkan/vulkan.h>

static void check(VkResult r, const char *what) {
    if (r != VK_SUCCESS) {
        fprintf(stderr, "FAILED %s -> %d\n", what, (int)r);
        exit(1);
    }
    printf("held   %s\n", what);
}

int main(void) {
    VkApplicationInfo app = { VK_STRUCTURE_TYPE_APPLICATION_INFO };
    app.apiVersion = VK_API_VERSION_1_0;   /* the core version a copy needs */

    VkInstanceCreateInfo ici = { VK_STRUCTURE_TYPE_INSTANCE_CREATE_INFO };
    ici.pApplicationInfo = &app;
    VkInstance instance;
    check(vkCreateInstance(&ici, NULL, &instance), "instance-created");

    uint32_t count = 0;
    vkEnumeratePhysicalDevices(instance, &count, NULL);
    if (count == 0) { fprintf(stderr, "FAILED no physical device\n"); return 1; }
    VkPhysicalDevice *devices = calloc(count, sizeof(*devices));
    vkEnumeratePhysicalDevices(instance, &count, devices);

    /* Pick the Dzn adapter, and say so: a pass on the wrong adapter proves nothing about Dzn. */
    VkPhysicalDevice phys = VK_NULL_HANDLE;
    VkPhysicalDeviceProperties props;
    for (uint32_t i = 0; i < count; i++) {
        vkGetPhysicalDeviceProperties(devices[i], &props);
        printf("       %s api %u.%u.%u\n", props.deviceName,
               VK_API_VERSION_MAJOR(props.apiVersion),
               VK_API_VERSION_MINOR(props.apiVersion),
               VK_API_VERSION_PATCH(props.apiVersion));
        if (strstr(props.deviceName, "Direct3D12") || strstr(props.deviceName, "Dzn")) {
            phys = devices[i];
        }
    }
    if (phys == VK_NULL_HANDLE) { fprintf(stderr, "FAILED no Dzn adapter\n"); return 1; }

    float priority = 1.0f;
    VkDeviceQueueCreateInfo qci = { VK_STRUCTURE_TYPE_DEVICE_QUEUE_CREATE_INFO };
    qci.queueFamilyIndex = 0;
    qci.queueCount = 1;
    qci.pQueuePriorities = &priority;
    VkDeviceCreateInfo dci = { VK_STRUCTURE_TYPE_DEVICE_CREATE_INFO };
    dci.queueCreateInfoCount = 1;
    dci.pQueueCreateInfos = &qci;
    VkDevice device;
    check(vkCreateDevice(phys, &dci, NULL, &device), "device-created-on-dzn");
    VkQueue queue;
    vkGetDeviceQueue(device, 0, 0, &queue);

    const uint32_t W = 4, H = 4;
    const VkDeviceSize bytes = (VkDeviceSize)W * H * 4;

    /* The image. TRANSFER_SRC is what a copy OUT needs; TRANSFER_DST is what the clear needs. */
    VkImageCreateInfo img = { VK_STRUCTURE_TYPE_IMAGE_CREATE_INFO };
    img.imageType = VK_IMAGE_TYPE_2D;
    img.extent.width = W; img.extent.height = H; img.extent.depth = 1;
    img.format = VK_FORMAT_R8G8B8A8_UNORM;
    img.mipLevels = 1; img.arrayLayers = 1;
    img.samples = VK_SAMPLE_COUNT_1_BIT;
    img.tiling = VK_IMAGE_TILING_OPTIMAL;
    img.usage = VK_IMAGE_USAGE_TRANSFER_SRC_BIT | VK_IMAGE_USAGE_TRANSFER_DST_BIT
              | VK_IMAGE_USAGE_COLOR_ATTACHMENT_BIT;
    img.sharingMode = VK_SHARING_MODE_EXCLUSIVE;
    img.initialLayout = VK_IMAGE_LAYOUT_UNDEFINED;
    VkImage image;
    check(vkCreateImage(device, &img, NULL, &image), "image-created-tiling-optimal");

    VkMemoryRequirements req;
    vkGetImageMemoryRequirements(device, image, &req);
    VkPhysicalDeviceMemoryProperties mp;
    vkGetPhysicalDeviceMemoryProperties(phys, &mp);
    uint32_t imageType = 0;
    for (uint32_t i = 0; i < mp.memoryTypeCount; i++) {
        if ((req.memoryTypeBits & (1u << i)) &&
            (mp.memoryTypes[i].propertyFlags & VK_MEMORY_PROPERTY_DEVICE_LOCAL_BIT)) { imageType = i; break; }
    }
    VkMemoryAllocateInfo mai = { VK_STRUCTURE_TYPE_MEMORY_ALLOCATE_INFO };
    mai.allocationSize = req.size;
    mai.memoryTypeIndex = imageType;
    VkDeviceMemory imageMem;
    check(vkAllocateMemory(device, &mai, NULL, &imageMem), "image-memory-allocated");
    check(vkBindImageMemory(device, image, imageMem, 0), "image-memory-bound");

    /* The read-back buffer: the whole point is that it must be host visible. */
    VkBufferCreateInfo bci = { VK_STRUCTURE_TYPE_BUFFER_CREATE_INFO };
    bci.size = bytes;
    bci.usage = VK_BUFFER_USAGE_TRANSFER_DST_BIT;
    bci.sharingMode = VK_SHARING_MODE_EXCLUSIVE;
    VkBuffer buffer;
    check(vkCreateBuffer(device, &bci, NULL, &buffer), "readback-buffer-created");

    VkMemoryRequirements breq;
    vkGetBufferMemoryRequirements(device, buffer, &breq);
    uint32_t bufType = 0;
    for (uint32_t i = 0; i < mp.memoryTypeCount; i++) {
        if ((breq.memoryTypeBits & (1u << i)) &&
            (mp.memoryTypes[i].propertyFlags & VK_MEMORY_PROPERTY_HOST_VISIBLE_BIT)) { bufType = i; break; }
    }
    VkMemoryAllocateInfo bmai = { VK_STRUCTURE_TYPE_MEMORY_ALLOCATE_INFO };
    bmai.allocationSize = breq.size;
    bmai.memoryTypeIndex = bufType;
    VkDeviceMemory bufMem;
    check(vkAllocateMemory(device, &bmai, NULL, &bufMem), "readback-memory-host-visible");
    check(vkBindBufferMemory(device, buffer, bufMem, 0), "readback-memory-bound");

    /* One command buffer: transition in, clear, transition to TRANSFER_SRC, copy. */
    VkCommandPoolCreateInfo pci = { VK_STRUCTURE_TYPE_COMMAND_POOL_CREATE_INFO };
    pci.queueFamilyIndex = 0;
    VkCommandPool pool;
    check(vkCreateCommandPool(device, &pci, NULL, &pool), "command-pool-created");
    VkCommandBufferAllocateInfo cbai = { VK_STRUCTURE_TYPE_COMMAND_BUFFER_ALLOCATE_INFO };
    cbai.commandPool = pool;
    cbai.level = VK_COMMAND_BUFFER_LEVEL_PRIMARY;
    cbai.commandBufferCount = 1;
    VkCommandBuffer cmd;
    check(vkAllocateCommandBuffers(device, &cbai, &cmd), "command-buffer-allocated");
    VkCommandBufferBeginInfo bi = { VK_STRUCTURE_TYPE_COMMAND_BUFFER_BEGIN_INFO };
    bi.flags = VK_COMMAND_BUFFER_USAGE_ONE_TIME_SUBMIT_BIT;
    check(vkBeginCommandBuffer(cmd, &bi), "command-buffer-recording-started");

    VkImageMemoryBarrier b = { VK_STRUCTURE_TYPE_IMAGE_MEMORY_BARRIER };
    b.oldLayout = VK_IMAGE_LAYOUT_UNDEFINED;
    b.newLayout = VK_IMAGE_LAYOUT_TRANSFER_DST_OPTIMAL;
    b.srcQueueFamilyIndex = b.dstQueueFamilyIndex = VK_QUEUE_FAMILY_IGNORED;
    b.image = image;
    b.subresourceRange = (VkImageSubresourceRange){ VK_IMAGE_ASPECT_COLOR_BIT, 0, 1, 0, 1 };
    b.srcAccessMask = 0;
    b.dstAccessMask = VK_ACCESS_TRANSFER_WRITE_BIT;
    vkCmdPipelineBarrier(cmd, VK_PIPELINE_STAGE_TOP_OF_PIPE_BIT, VK_PIPELINE_STAGE_TRANSFER_BIT,
                         0, 0, NULL, 0, NULL, 1, &b);
    printf("held   pipeline-barrier-to-transfer-dst\n");

    VkClearColorValue red = { .float32 = { 1.0f, 0.0f, 0.0f, 1.0f } };
    VkImageSubresourceRange range = { VK_IMAGE_ASPECT_COLOR_BIT, 0, 1, 0, 1 };
    vkCmdClearColorImage(cmd, image, VK_IMAGE_LAYOUT_TRANSFER_DST_OPTIMAL, &red, 1, &range);
    printf("held   cleared-image-to-red\n");

    /* THIS is the operation Buffy says is refused. Tried with GENERAL, the layout that always works. */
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
    printf("held   vkCmdCopyImageToBuffer-recorded\n");

    VkResult end = vkEndCommandBuffer(cmd);
    if (end != VK_SUCCESS) {
        printf("REFUSED end-command-buffer -> %d\n", (int)end);
        return 2;
    }
    printf("held   command-buffer-ended\n");

    VkSubmitInfo si = { VK_STRUCTURE_TYPE_SUBMIT_INFO };
    si.commandBufferCount = 1;
    si.pCommandBuffers = &cmd;
    check(vkQueueSubmit(queue, 1, &si, VK_NULL_HANDLE), "submitted");
    check(vkQueueWaitIdle(queue), "queue-idle");

    void *mapped = NULL;
    check(vkMapMemory(device, bufMem, 0, bytes, 0, &mapped), "readback-memory-mapped");
    unsigned char *px = mapped;
    printf("       first pixel rgba = %u %u %u %u\n", px[0], px[1], px[2], px[3]);

    /* Red was written, so the copy carried it. Anything else means the copy silently did nothing. */
    if (px[0] > 200 && px[1] < 60 && px[2] < 60) {
        printf("\nheld   the-frame-left-the-gpu-carrying-what-was-drawn\n");
    } else {
        printf("\nREFUSED copy-produced-wrong-pixels\n");
        return 3;
    }
    vkUnmapMemory(device, bufMem);
    printf("\nRESULT: image->buffer read-back WORKS on Dzn\n");
    return 0;
}
