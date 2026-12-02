# nvbridge gates — measured, with the two predictions that were wrong

The project's acceptance gates, each answered by an artifact rather than an argument.

## Gate 1 — build: **HELD**

Mesa 25.0.7 configured and built with the Dzn driver inside the Debian WSL distro.

```
configure exit: 0
[485/485] Linking target src/microsoft/vulkan/libvulkan_dzn.so
-rwxr-xr-x 1 root root 9727160 Dec  1 23:41 libvulkan_dzn.so
```

The working invocation, which is **not** the one this project first wrote down:

```sh
meson setup build --buildtype=release \
    -Dvulkan-drivers=microsoft-experimental \
    -Dgallium-drivers= -Dglx=disabled -Dplatforms=x11 \
    -Dvulkan-beta=true -Dbuild-tests=false
ninja -C build
```

Dependencies that had to be installed, in the order the configure step demanded them: `meson`,
`ninja-build`, `directx-headers-dev` (1.614.1-1), `libdrm-dev`, `libxudev-dev`, `libsensors-dev`,
`libxml2-dev`, `libelf-dev`, `libxcb-randr0-dev`, `libx11-xcb-dev`, LLVM 19 (`llvm-19-dev`,
`libclang-cpp19-dev`) for NIR, and the xcb/dri3/present/xshmfence family for the WSI.

## Gate 2 — enumeration: **HELD**

The Vulkan loader enumerates a **physical** adapter through Dzn:

```
GPU0:
    apiVersion    = 1.2.305
    driverVersion = 25.0.7
    vendorID      = 0x10de
    deviceID      = 0x1e84
    deviceType    = PHYSICAL_DEVICE_TYPE_DISCRETE_GPU
    deviceName    = Microsoft Direct3D12 (NVIDIA GeForce RTX 2070 SUPER)
    driverID      = DRIVER_ID_MESA_DOZEN
    driverName    = Dozen
```

That is the whole thesis of the project: a Vulkan driver built from Linux sources, running inside
WSL2, reaching the physical RTX 2070 SUPER through D3D12. `vendorID 0x10de` and
`PHYSICAL_DEVICE_TYPE_DISCRETE_GPU` are the fields that distinguish this from the `lavapipe`
software rasteriser, which is installed on this system and would otherwise let a Vulkan test pass
while proving nothing.

## Two predictions this project got wrong, kept rather than deleted

- **The flag.** `docs/BUILD.md` first said `-Dvulkan-drivers=dzn`. Mesa refused it:
  *`Value "dzn" for option "vulkan-drivers" is not in allowed choices`*. The driver's directory is
  `src/microsoft/vulkan/`, and its option value is `microsoft-experimental`. A build plan that names
  a flag nobody has run is a guess, and this one was wrong.
- **Expected failure #1 — "Dzn may refuse the WSL adapter".** It did not. That prediction is why
  the gate was worth running: it was the plausible reason the route would be dead, and it was not
  the reason.

## A third mistake, in the instrument rather than the driver

`probes/dzn_enumerate.sh` first printed `VERDICT: HELD` on a **failed** enumeration. The install put
`libvulkan_dzn.so` in `/usr/lib/x86_64-linux-gnu/` while the generated ICD named
`/usr/local/lib/x86_64-linux-gnu/`, so the loader reported `vkCreateInstance: Found no drivers!` —
and the verdict script grepped the whole log for `dzn|d3d12|microsoft`, which matched the **error
message's own path**. A failure printed as a pass.

Fixed twice over: the library now goes where the ICD says, and the verdict reads the summary's
structured `deviceName` / `driverName` / `driverID` fields instead of substring-matching a log.

## Gates 3 and 4 — not yet run

- **Gate 3 — presentation:** a swapchain created and presented through WSLg's X display
  (`/mnt/wslg/.X11-unix/X0`, `DISPLAY=:0`). Enumeration says the driver loads and describes the
  adapter; it says nothing about whether a swapchain can be presented.
- **Gate 4 — Deadlock:** the game's Vulkan path attempted, with `rendersystemvulkan.dll`'s required
  extensions and limits as the acceptance target. Not started.

Neither is inferred from gates 1 and 2. A driver that enumerates is not a driver that presents, and
a driver that presents is not a game that runs.
