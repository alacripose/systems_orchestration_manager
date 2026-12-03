#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <vulkan/vulkan.h>

/* Measure the Dzn version gap: what the loader offers, what the adapter reports, what an instance at 1.3 does,
 * and which of the four features a modern renderer reaches for are actually available.
 *
 * Every line is either "held <name> <detail>" or "refused <name> <detail>", so the receipt can be read by name
 * rather than by whichever line came last. */

static void held(const char *name, const char *detail) { printf("held %s %s\n", name, detail); }
static void refused(const char *name, const char *detail) { printf("refused %s %s\n", name, detail); }

static PFN_vkCreateInstance real_create = NULL;
static VkInstance instance = VK_NULL_HANDLE;

int main(void) {
    /* 1. What does the loader itself offer? */
    PFN_vkEnumerateInstanceVersion enumerate_version =
        (PFN_vkEnumerateInstanceVersion)vkGetInstanceProcAddr(NULL, "vkEnumerateInstanceVersion");
    if (enumerate_version) {
        uint32_t version = 0;
        if (enumerate_version(&version) == VK_SUCCESS) {
            char detail[128];
            snprintf(detail, sizeof(detail), "loader api %u.%u.%u",
                     VK_VERSION_MAJOR(version), VK_VERSION_MINOR(version), VK_VERSION_PATCH(version));
            held("loader-version", detail);
        } else {
            refused("loader-version", "vkEnumerateInstanceVersion failed");
        }
    } else {
        refused("loader-version", "vkEnumerateInstanceVersion absent (pre-1.1 loader)");
    }

    /* 2. Create an instance at 1.3 and see what happens. A driver that refuses is a clear answer. */
    VkApplicationInfo app13 = {0};
    app13.sType = VK_STRUCTURE_TYPE_APPLICATION_INFO;
    app13.pApplicationName = "measure-dzn-13";
    app13.apiVersion = VK_API_VERSION_1_3;
    VkInstanceCreateInfo ici13 = {0};
    ici13.sType = VK_STRUCTURE_TYPE_INSTANCE_CREATE_INFO;
    ici13.pApplicationInfo = &app13;
    VkResult r13 = vkCreateInstance(&ici13, NULL, &instance);
    if (r13 == VK_SUCCESS) {
        held("instance-1.3-created", "vkCreateInstance at VK_API_VERSION_1_3 returned VK_SUCCESS");
        vkDestroyInstance(instance, NULL);
        instance = VK_NULL_HANDLE;
    } else {
        char detail[128];
        snprintf(detail, sizeof(detail), "vkCreateInstance at 1.3 returned %d", (int)r13);
        refused("instance-1.3-created", detail);
    }

    /* 3. The adapter, at 1.0 so the instance always exists, then read its apiVersion. */
    VkApplicationInfo app10 = {0};
    app10.sType = VK_STRUCTURE_TYPE_APPLICATION_INFO;
    app10.pApplicationName = "measure-dzn-13";
    app10.apiVersion = VK_API_VERSION_1_0;
    VkInstanceCreateInfo ici10 = {0};
    ici10.sType = VK_STRUCTURE_TYPE_INSTANCE_CREATE_INFO;
    ici10.pApplicationInfo = &app10;
    if (vkCreateInstance(&ici10, NULL, &instance) != VK_SUCCESS) {
        refused("adapter-api", "no instance");
        return 0;
    }

    uint32_t count = 0;
    vkEnumeratePhysicalDevices(instance, &count, NULL);
    if (count == 0) { refused("adapter-api", "no physical device"); return 0; }
    VkPhysicalDevice *devices = malloc(sizeof(VkPhysicalDevice) * count);
    vkEnumeratePhysicalDevices(instance, &count, devices);

    VkPhysicalDevice dzn = VK_NULL_HANDLE;
    for (uint32_t i = 0; i < count; i++) {
        VkPhysicalDeviceProperties props;
        vkGetPhysicalDeviceProperties(devices[i], &props);
        printf("adapter %u %s api %u.%u.%u\n", i, props.deviceName,
               VK_VERSION_MAJOR(props.apiVersion), VK_VERSION_MINOR(props.apiVersion),
               VK_VERSION_PATCH(props.apiVersion));
        if (strstr(props.deviceName, "Direct3D12") || strstr(props.deviceName, "Dzn") ||
            strstr(props.deviceName, "Dozen")) {
            dzn = devices[i];
            char detail[200];
            snprintf(detail, sizeof(detail), "%s api %u.%u.%u", props.deviceName,
                     VK_VERSION_MAJOR(props.apiVersion), VK_VERSION_MINOR(props.apiVersion),
                     VK_VERSION_PATCH(props.apiVersion));
            held("dzn-adapter-api", detail);
            /* Is 1.3 actually available on this adapter? */
            if (props.apiVersion >= VK_API_VERSION_1_3)
                held("adapter-supports-1.3", "adapter apiVersion >= 1.3");
            else
                refused("adapter-supports-1.3", "adapter apiVersion < 1.3");
        }
    }
    free(devices);
    if (dzn == VK_NULL_HANDLE) { refused("dzn-present", "no Dzn adapter enumerated"); return 0; }

    /* 4. Which of the four features a modern renderer reaches for are available? */
    VkPhysicalDeviceVulkan13Features features13 = {0};
    features13.sType = VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_VULKAN_1_3_FEATURES;
    VkPhysicalDeviceFeatures2 query = {0};
    query.sType = VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_FEATURES_2;
    query.pNext = &features13;
    vkGetPhysicalDeviceFeatures2(dzn, &query);

    /* 1.3-only features live in VkPhysicalDeviceVulkan13Features. */
    struct { const char *name; VkBool32 value; } checks[] = {
        { "synchronization-2",      features13.synchronization2 },
        { "dynamic-rendering",      features13.dynamicRendering },
        { "maintenance-4",          features13.maintenance4 },
        { "private-data",           features13.privateData },
        { "pipeline-creation-cache-control", features13.pipelineCreationCacheControl },
    };
    /* The two a renderer also wants that are VULKAN 1.2, not 1.3. Measured separately so a 1.2 feature is
       never attributed to 1.3 -- that would report the gap one version too wide. */
    VkPhysicalDeviceVulkan12Features features12 = {0};
    features12.sType = VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_VULKAN_1_2_FEATURES;
    VkPhysicalDeviceFeatures2 query12 = {0};
    query12.sType = VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_FEATURES_2;
    query12.pNext = &features12;
    vkGetPhysicalDeviceFeatures2(dzn, &query12);
    struct { const char *name; VkBool32 value; } checks12[] = {
        { "timeline-semaphore",     features12.timelineSemaphore },
        { "buffer-device-address",  features12.bufferDeviceAddress },
    };
    for (unsigned i = 0; i < sizeof(checks) / sizeof(checks[0]); i++) {
        char detail[64];
        snprintf(detail, sizeof(detail), "value=%u", checks[i].value);
        if (checks[i].value) held("feature-1.3", checks[i].name);
        else { printf("refused feature-1.3 %s %s\n", checks[i].name, detail); }
    }

    for (unsigned i = 0; i < sizeof(checks12) / sizeof(checks12[0]); i++) {
        if (checks12[i].value) held("feature-1.2", checks12[i].name);
        else printf("refused feature-1.2 %s value=0\n", checks12[i].name);
    }

    /* Ray tracing is an extension, not a 1.3 feature. Query it separately because gate 4 names it. */
    uint32_t ext_count = 0;
    vkEnumerateDeviceExtensionProperties(dzn, NULL, &ext_count, NULL);
    VkExtensionProperties *exts = malloc(sizeof(VkExtensionProperties) * (ext_count ? ext_count : 1));
    vkEnumerateDeviceExtensionProperties(dzn, NULL, &ext_count, exts);
    const char *wanted[] = { "VK_KHR_ray_tracing_pipeline", "VK_KHR_acceleration_structure",
                             "VK_KHR_ray_query" };
    for (unsigned i = 0; i < 3; i++) {
        int found = 0;
        for (uint32_t e = 0; e < ext_count; e++)
            if (strcmp(exts[e].extensionName, wanted[i]) == 0) found = 1;
        if (found) held("extension", wanted[i]);
        else printf("refused extension %s absent\n", wanted[i]);
    }
    free(exts);

    vkDestroyInstance(instance, NULL);
    return 0;
}
