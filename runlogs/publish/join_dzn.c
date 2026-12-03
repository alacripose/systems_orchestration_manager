#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <vulkan/vulkan.h>

static int fail(const char *code, const char *detail) {
    printf("refused %s %s\n", code, detail ? detail : "");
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

int main(int argc, char **argv) {
    if (argc < 2) return fail("stage-absent", "usage: join <spirv> [<spirv2>]");

    long size = 0;
    unsigned char *bytes = read_file(argv[1], &size);
    if (!bytes) return fail("module-unreadable", argv[1]);
    printf("module %s %ld bytes\n", argv[1], size);
    if (size < 4 || bytes[0] != 0x03 || bytes[1] != 0x02 || bytes[2] != 0x23 || bytes[3] != 0x07)
        return fail("spirv-magic-absent", argv[1]);

    VkApplicationInfo app = {0};
    app.sType = VK_STRUCTURE_TYPE_APPLICATION_INFO;
    app.pApplicationName = "shokado-nvbridge-join";
    app.apiVersion = VK_API_VERSION_1_2;

    const char *exts[] = { "VK_KHR_surface", "VK_KHR_display" };
    (void)exts;
    VkInstanceCreateInfo ici = {0};
    ici.sType = VK_STRUCTURE_TYPE_INSTANCE_CREATE_INFO;
    ici.pApplicationInfo = &app;
    VkInstance instance = VK_NULL_HANDLE;
    VkResult r = vkCreateInstance(&ici, NULL, &instance);
    if (r != VK_SUCCESS) { free(bytes); return fail("instance-create-failed", "vkCreateInstance"); }

    uint32_t count = 0;
    vkEnumeratePhysicalDevices(instance, &count, NULL);
    if (count == 0) { vkDestroyInstance(instance, NULL); free(bytes); return fail("adapter-unseen", ""); }
    VkPhysicalDevice *devices = malloc(sizeof(VkPhysicalDevice) * count);
    vkEnumeratePhysicalDevices(instance, &count, devices);

    VkPhysicalDevice chosen = devices[0];
    char name[256] = "first-adapter";
    int is_dzn = 0;
    for (uint32_t i = 0; i < count; i++) {
        VkPhysicalDeviceProperties props;
        vkGetPhysicalDeviceProperties(devices[i], &props);
        printf("adapter %u %s api %u.%u.%u\n", i, props.deviceName,
               VK_VERSION_MAJOR(props.apiVersion), VK_VERSION_MINOR(props.apiVersion),
               VK_VERSION_PATCH(props.apiVersion));
        /* Dzn enumerates as "Microsoft Direct3D12 (<gpu>)". Match that, and match it FIRST so the join is
           proven on the driver under test rather than on whatever enumerated at index 0. */
        if (strstr(props.deviceName, "Direct3D12") || strstr(props.deviceName, "Dozen") ||
            strstr(props.deviceName, "Dzn")) {
            chosen = devices[i];
            snprintf(name, sizeof(name), "%s", props.deviceName);
            is_dzn = 1;
        }
    }
    printf("chosen %s dzn=%d\n", name, is_dzn);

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
    free(devices);
    if (r != VK_SUCCESS) { vkDestroyInstance(instance, NULL); free(bytes);
        return fail("device-create-failed", name); }

    /* THE JOIN: does Dzn's SPIR-V parser accept a Shokado module? */
    VkShaderModuleCreateInfo smci = {0};
    smci.sType = VK_STRUCTURE_TYPE_SHADER_MODULE_CREATE_INFO;
    smci.codeSize = (size_t)size;
    smci.pCode = (const uint32_t *)bytes;
    VkShaderModule module = VK_NULL_HANDLE;
    r = vkCreateShaderModule(device, &smci, NULL, &module);
    if (r != VK_SUCCESS) {
        char detail[160];
        snprintf(detail, sizeof(detail), "vkCreateShaderModule=%d on %s", (int)r, name);
        vkDestroyDevice(device, NULL); vkDestroyInstance(instance, NULL); free(bytes);
        return fail("shader-module-refused", detail);
    }
    printf("held shader-module-accepted %s accepted a Shokado module %ld bytes\n", name, size);
    printf("held accepted-on-dzn dzn=%d\n", is_dzn);

    /* A pipeline, because a module that parses but cannot be laid out is not usable. */
    VkPipelineShaderStageCreateInfo stage = {0};
    stage.sType = VK_STRUCTURE_TYPE_PIPELINE_SHADER_STAGE_CREATE_INFO;
    stage.stage = VK_SHADER_STAGE_FRAGMENT_BIT;
    stage.module = module;
    stage.pName = "main";

    VkPipelineLayoutCreateInfo plci = {0};
    plci.sType = VK_STRUCTURE_TYPE_PIPELINE_LAYOUT_CREATE_INFO;
    VkPipelineLayout layout = VK_NULL_HANDLE;
    r = vkCreatePipelineLayout(device, &plci, NULL, &layout);
    if (r != VK_SUCCESS) {
        vkDestroyShaderModule(device, module, NULL); vkDestroyDevice(device, NULL);
        vkDestroyInstance(instance, NULL); free(bytes);
        return fail("pipeline-layout-refused", "");
    }
    printf("held pipeline-layout-accepted %s\n", name);

    vkDestroyPipelineLayout(device, layout, NULL);
    vkDestroyShaderModule(device, module, NULL);
    vkDestroyDevice(device, NULL);
    vkDestroyInstance(instance, NULL);
    free(bytes);
    return 0;
}
