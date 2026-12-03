/* Which final layout does the copy need on Dzn: TRANSFER_SRC_OPTIMAL or GENERAL?
 *
 * Buffy reported the refusal twice, "with a TRANSFER_SRC_OPTIMAL final layout and again with GENERAL
 * plus a barrier". The previous test settled that the copy works with GENERAL and a barrier when the
 * image carries TRANSFER_SRC. This one runs both layouts on the same operation so the difference is
 * measured rather than inherited.
 *
 * Written as a file and copied, not a heredoc: this office recorded that fault six times and it
 * corrupted this very probe on the first attempt, with PowerShell interpolating a parenthesis inside
 * a printf.
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <vulkan/vulkan.h>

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

static int try_layout(VkImageLayout final_layout, const char *name) {
    const uint32_t W = 8, H = 8;
    const VkDeviceSize bytes = (VkDeviceSize)W * H * 4;

    VkImageCreateInfo ii = { VK_STRUCTURE_TYPE_IMAGE_CREATE_INFO };
    ii.imageType = VK_IMAGE_TYPE_2D;
    ii.extent = (VkExtent3D){ W, H, 1 };
    ii.format = VK_FORMAT_R8G8B8A8_UNORM;
    ii.mipLevels = 1;
    ii.arrayLayers = 1;
    ii.samples = VK_SAMPLE_COUNT_1_BIT;
    ii.tiling = VK_IMAGE_TILING_OPTIMAL;
    ii.usage = VK_IMAGE_USAGE_COLOR_ATTACHMENT_BIT | VK_IMAGE_USAGE_TRANSFER_SRC_BIT;
    ii.initialLayout = VK_IMAGE_LAYOUT_UNDEFINED;
    VkImage image;
    if (vkCreateImage(device, &ii, NULL, &image) != VK_SUCCESS) {
        printf("  %-24s image-create FAILED\n", name);
        return -1;
    }
    VkMemoryRequirements r;
    vkGetImageMemoryRequirements(device, image, &r);
    VkMemoryAllocateInfo ma = { VK_STRUCTURE_TYPE_MEMORY_ALLOCATE_INFO };
    ma.allocationSize = r.size;
    ma.memoryTypeIndex = find_memory(r, VK_MEMORY_PROPERTY_DEVICE_LOCAL_BIT);
    VkDeviceMemory imem;
    vkAllocateMemory(device, &ma, NULL, &imem);
    vkBindImageMemory(device, image, imem, 0);

    VkBufferCreateInfo bi = { VK_STRUCTURE_TYPE_BUFFER_CREATE_INFO };
    bi.size = bytes;
    bi.usage = VK_BUFFER_USAGE_TRANSFER_DST_BIT;
    VkBuffer buffer;
    vkCreateBuffer(device, &bi, NULL, &buffer);
    VkMemoryRequirements br;
    vkGetBufferMemoryRequirements(device, buffer, &br);
    VkMemoryAllocateInfo bm = { VK_STRUCTURE_TYPE_MEMORY_ALLOCATE_INFO };
    bm.allocationSize = br.size;
    bm.memoryTypeIndex = find_memory(br, VK_MEMORY_PROPERTY_HOST_VISIBLE_BIT);
    VkDeviceMemory bmem;
    vkAllocateMemory(device, &bm, NULL, &bmem);
    vkBindBufferMemory(device, buffer, bmem, 0);

    VkCommandPoolCreateInfo pc = { VK_STRUCTURE_TYPE_COMMAND_POOL_CREATE_INFO };
    pc.queueFamilyIndex = 0;
    VkCommandPool pool;
    vkCreateCommandPool(device, &pc, NULL, &pool);
    VkCommandBufferAllocateInfo ca = { VK_STRUCTURE_TYPE_COMMAND_BUFFER_ALLOCATE_INFO };
    ca.commandPool = pool;
    ca.level = VK_COMMAND_BUFFER_LEVEL_PRIMARY;
    ca.commandBufferCount = 1;
    VkCommandBuffer cmd;
    vkAllocateCommandBuffers(device, &ca, &cmd);
    VkCommandBufferBeginInfo cb = { VK_STRUCTURE_TYPE_COMMAND_BUFFER_BEGIN_INFO };
    cb.flags = VK_COMMAND_BUFFER_USAGE_ONE_TIME_SUBMIT_BIT;
    vkBeginCommandBuffer(cmd, &cb);

    VkImageSubresourceRange sr = { VK_IMAGE_ASPECT_COLOR_BIT, 0, 1, 0, 1 };
    VkImageMemoryBarrier mb = { VK_STRUCTURE_TYPE_IMAGE_MEMORY_BARRIER };
    mb.oldLayout = VK_IMAGE_LAYOUT_UNDEFINED;
    mb.newLayout = VK_IMAGE_LAYOUT_TRANSFER_DST_OPTIMAL;
    mb.srcQueueFamilyIndex = mb.dstQueueFamilyIndex = VK_QUEUE_FAMILY_IGNORED;
    mb.image = image;
    mb.subresourceRange = sr;
    mb.dstAccessMask = VK_ACCESS_TRANSFER_WRITE_BIT;
    vkCmdPipelineBarrier(cmd, VK_PIPELINE_STAGE_TOP_OF_PIPE_BIT, VK_PIPELINE_STAGE_TRANSFER_BIT,
                         0, 0, NULL, 0, NULL, 1, &mb);

    VkClearColorValue blue = { .float32 = { 0.0f, 0.0f, 1.0f, 1.0f } };
    vkCmdClearColorImage(cmd, image, VK_IMAGE_LAYOUT_TRANSFER_DST_OPTIMAL, &blue, 1, &sr);

    VkImageMemoryBarrier mb2 = mb;
    mb2.oldLayout = VK_IMAGE_LAYOUT_TRANSFER_DST_OPTIMAL;
    mb2.newLayout = final_layout;
    mb2.srcAccessMask = VK_ACCESS_TRANSFER_WRITE_BIT;
    mb2.dstAccessMask = VK_ACCESS_TRANSFER_READ_BIT;
    vkCmdPipelineBarrier(cmd, VK_PIPELINE_STAGE_TRANSFER_BIT, VK_PIPELINE_STAGE_TRANSFER_BIT,
                         0, 0, NULL, 0, NULL, 1, &mb2);

    VkBufferImageCopy region = {0};
    region.imageSubresource = (VkImageSubresourceLayers){ VK_IMAGE_ASPECT_COLOR_BIT, 0, 0, 1 };
    region.imageExtent = (VkExtent3D){ W, H, 1 };
    vkCmdCopyImageToBuffer(cmd, image, final_layout, buffer, 1, &region);

    VkResult end = vkEndCommandBuffer(cmd);
    if (end != VK_SUCCESS) {
        printf("  %-24s refused at endCommandBuffer, result %d\n", name, (int)end);
        return -1;
    }
    VkSubmitInfo si = { VK_STRUCTURE_TYPE_SUBMIT_INFO };
    si.commandBufferCount = 1;
    si.pCommandBuffers = &cmd;
    if (vkQueueSubmit(queue, 1, &si, VK_NULL_HANDLE) != VK_SUCCESS) {
        printf("  %-24s refused at submit\n", name);
        return -1;
    }
    vkQueueWaitIdle(queue);

    void *mapped;
    if (vkMapMemory(device, bmem, 0, bytes, 0, &mapped) != VK_SUCCESS) {
        printf("  %-24s refused at map\n", name);
        return -1;
    }
    unsigned char *px = mapped;
    printf("  %-24s ended, pixel %u %u %u %u  (blue expected)\n",
           name, px[0], px[1], px[2], px[3]);
    vkUnmapMemory(device, bmem);
    return (px[2] > 200 && px[0] < 60 && px[1] < 60) ? 0 : -2;
}

int main(void) {
    VkApplicationInfo a = { VK_STRUCTURE_TYPE_APPLICATION_INFO };
    a.apiVersion = VK_API_VERSION_1_0;
    VkInstanceCreateInfo ic = { VK_STRUCTURE_TYPE_INSTANCE_CREATE_INFO };
    ic.pApplicationInfo = &a;
    VkInstance instance;
    vkCreateInstance(&ic, NULL, &instance);

    uint32_t n = 0;
    vkEnumeratePhysicalDevices(instance, &n, NULL);
    VkPhysicalDevice *devs = calloc(n, sizeof(*devs));
    vkEnumeratePhysicalDevices(instance, &n, devs);
    VkPhysicalDeviceProperties props;
    VkPhysicalDevice phys = VK_NULL_HANDLE;
    for (uint32_t i = 0; i < n; i++) {
        vkGetPhysicalDeviceProperties(devs[i], &props);
        if (strstr(props.deviceName, "Direct3D12")) phys = devs[i];
    }
    if (phys == VK_NULL_HANDLE) { printf("no Dzn adapter\n"); return 1; }

    float prio = 1.0f;
    VkDeviceQueueCreateInfo qc = { VK_STRUCTURE_TYPE_DEVICE_QUEUE_CREATE_INFO };
    qc.queueFamilyIndex = 0;
    qc.queueCount = 1;
    qc.pQueuePriorities = &prio;
    VkDeviceCreateInfo dc = { VK_STRUCTURE_TYPE_DEVICE_CREATE_INFO };
    dc.queueCreateInfoCount = 1;
    dc.pQueueCreateInfos = &qc;
    vkCreateDevice(phys, &dc, NULL, &device);
    vkGetDeviceQueue(device, 0, 0, &queue);
    vkGetPhysicalDeviceMemoryProperties(phys, &memprops);

    printf("the same copy on Dzn, two final layouts:\n");
    int a_ok = try_layout(VK_IMAGE_LAYOUT_TRANSFER_SRC_OPTIMAL, "TRANSFER_SRC_OPTIMAL");
    int b_ok = try_layout(VK_IMAGE_LAYOUT_GENERAL, "GENERAL");

    printf("\n");
    if (a_ok == 0 || b_ok == 0) {
        printf("RESULT: the copy carries the pixels back on Dzn.\n");
        printf("  TRANSFER_SRC_OPTIMAL: %s\n", a_ok == 0 ? "WORKED" : "did not carry");
        printf("  GENERAL:              %s\n", b_ok == 0 ? "WORKED" : "did not carry");
        printf("\nSo a rendered frame CAN leave the GPU, and the cell rasterizer is not\n");
        printf("the only path to a visible pixel.\n");
        return 0;
    }
    printf("RESULT: neither layout carried the pixels. The refusal stands.\n");
    return 2;
}
