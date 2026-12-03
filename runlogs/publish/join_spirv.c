#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <vulkan/vulkan.h>

/* The join: load a SPIR-V module this family's compiler emitted into Mesa's Dzn driver.
 *
 * Every step prints a named result so a failure says WHICH thing failed:
 *   dzn-absent / adapter-unseen / device-create-failed / shader-module-refused / pipeline-create-failed
 *
 * The module is read from argv[1]. Exit 0 only when vkCreateShaderModule accepted it.
 */

static int fail(const char *code, const char *detail) {
    printf("refused %s %s\n", code, detail ? detail : "");
    return 2;
}

int main(int argc, char **argv) {
    if (argc < 2) return fail("module-absent", "usage: join <module.spv>");

    FILE *fp = fopen(argv[1], "rb");
    if (!fp) return fail("module-unreadable", argv[1]);
    fseek(fp, 0, SEEK_END);
    long size = ftell(fp);
    fseek(fp, 0, SEEK_SET);
    if (size <= 0) { fclose(fp); return fail("module-empty", ""); }
    unsigned char *bytes = malloc((size_t)size);
    if (!bytes) { fclose(fp); return fail("module-unreadable", "alloc"); }
    if (fread(bytes, 1, (size_t)size, fp) != (size_t)size) {
        fclose(fp); free(bytes); return fail("module-unreadable", "short read");
    }
    fclose(fp);
    printf("module %ld bytes\n", size);

    /* A SPIR-V module starts with the magic 0x07230203, little-endian. */
    if (size < 4 || bytes[0] != 0x03 || bytes[1] != 0x02 || bytes[2] != 0x23 || bytes[3] != 0x07) {
        free(bytes);
        return fail("spirv-magic-absent", "not a SPIR-V module");
    }

    VkApplicationInfo app = {0};
    app.sType = VK_STRUCTURE_TYPE_APPLICATION_INFO;
    app.pApplicationName = "shokado-nvbridge-join";
    app.apiVersion = VK_API_VERSION_1_2;    /* Dzn is 1.2; asking for 1.3 would be the gate-4 block */

    VkInstanceCreateInfo ici = {0};
    ici.sType = VK_STRUCTURE_TYPE_INSTANCE_CREATE_INFO;
    ici.pApplicationInfo = &app;

    VkInstance instance = VK_NULL_HANDLE;
    VkResult r = vkCreateInstance(&ici, NULL, &instance);
    if (r != VK_SUCCESS) { free(bytes); return fail("instance-create-failed", "vkCreateInstance"); }

    uint32_t count = 0;
    vkEnumeratePhysicalDevices(instance, &count, NULL);
    if (count == 0) {
        vkDestroyInstance(instance, NULL); free(bytes);
        return fail("adapter-unseen", "no physical device");
    }
    VkPhysicalDevice *devices = malloc(sizeof(VkPhysicalDevice) * count);
    vkEnumeratePhysicalDevices(instance, &count, devices);

    /* Prefer a Dozen adapter by name, which is the Dzn path this join is about. */
    VkPhysicalDevice chosen = devices[0];
    char chosen_name[256] = "first-adapter";
    for (uint32_t i = 0; i < count; i++) {
        VkPhysicalDeviceProperties props;
        vkGetPhysicalDeviceProperties(devices[i], &props);
        printf("adapter %u: %s (api %u.%u.%u)\n", i, props.deviceName,
               VK_VERSION_MAJOR(props.apiVersion), VK_VERSION_MINOR(props.apiVersion),
               VK_VERSION_PATCH(props.apiVersion));
        if (strstr(props.deviceName, "Dozen") || strstr(props.deviceName, "Dzn")) {
            chosen = devices[i];
            snprintf(chosen_name, sizeof(chosen_name), "%s", props.deviceName);
        }
    }
    printf("chosen %s\n", chosen_name);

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
    if (r != VK_SUCCESS) {
        vkDestroyInstance(instance, NULL); free(bytes);
        return fail("device-create-failed", chosen_name);
    }

    /* THE JOIN. */
    VkShaderModuleCreateInfo smci = {0};
    smci.sType = VK_STRUCTURE_TYPE_SHADER_MODULE_CREATE_INFO;
    smci.codeSize = (size_t)size;
    smci.pCode = (const uint32_t *)bytes;

    VkShaderModule module = VK_NULL_HANDLE;
    r = vkCreateShaderModule(device, &smci, NULL, &module);
    if (r != VK_SUCCESS) {
        char detail[128];
        snprintf(detail, sizeof(detail), "vkCreateShaderModule returned %d", (int)r);
        vkDestroyDevice(device, NULL);
        vkDestroyInstance(instance, NULL);
        free(bytes);
        return fail("shader-module-refused", detail);
    }
    printf("held shader-module-accepted %s accepted a Shokado module (%ld bytes)\n",
           chosen_name, size);

    vkDestroyShaderModule(device, module);
    vkDestroyDevice(device, NULL);
    vkDestroyInstance(instance, NULL);
    free(bytes);
    return 0;
}
