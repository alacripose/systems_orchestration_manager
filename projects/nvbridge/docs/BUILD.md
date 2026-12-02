# Building Mesa Dzn inside the Debian WSL distro

Dzn is Mesa's Vulkan-on-D3D12 driver. Debian 13 ships Mesa `25.0.7-2+deb13u1` without it, so it is
built from source. These are the steps, and what each one is expected to prove or fail on.

## Prerequisites

```sh
sudo apt-get update
sudo apt-get install -y build-essential meson ninja-build pkg-config git \
    python3-mako python3-yaml python3-packaging \
    directx-headers-dev libvulkan-dev libd3d12-dev 2>/dev/null || true
```

`directx-headers-dev` is measured available (`Candidate: 1.614.1-1`). `libd3d12-dev` may not exist in
Debian; if it does not, the D3D12 headers come from DirectX-Headers and the DXCore interface is
resolved at runtime from `/usr/lib/wsl/lib/libdxcore.so`, which **is** present.

## Configure

```sh
git clone --depth 1 --branch mesa-25.0.7 https://gitlab.freedesktop.org/mesa/mesa.git
cd mesa
meson setup build --buildtype=release \
    -Dvulkan-drivers=dzn -Dgallium-drivers= -Dglx=disabled \
    -Dplatforms=x11 -Dvulkan-beta=true
```

`-Dplatforms=x11` matters: the surface has to come from WSLg's X server, which is the only display
this distro has.

## Build

```sh
ninja -C build
```

Expect failures here and read them rather than work around them. The two known-hard parts:

- **DXCore discovery.** Dzn finds the adapter through DXCore. In WSL that library lives at
  `/usr/lib/wsl/lib/libdxcore.so`, which is not on the default linker path; a build that links
  against a Debian-provided stub will fail at *runtime*, not at build time.
- **DirectX-Headers version.** Dzn tracks the headers closely. Version skew appears as missing
  `D3D12_*` symbols at compile time, which is the honest failure to record.

## Install and verify

```sh
sudo cp build/src/vulkan/dzn/libvulkan_dzn.so /usr/lib/x86_64-linux-gnu/
sudo install -m644 build/src/vulkan/dzn/dzn_icd.x86_64.json \
    /usr/share/vulkan/icd.d/dzn_icd.x86_64.json
```

Then verify — and verify the *right thing*:

```sh
vulkaninfo --summary
```

**The gate:** the enumerated device must be a physical NVIDIA adapter through Dzn. If it reports
`llvmpipe` / `lavapipe`, the test has passed on Mesa's software rasteriser and proved nothing about
the GPU. `lavapipe` is present on this system (`libvulkan_lvp.so`), so this mistake is available and
is the one to refuse.

## What is expected to fail

Recorded in advance so a failure is recognised rather than explained away:

1. **Dzn may refuse the WSL adapter.** Dzn targets D3D12 feature level 12_1 and specific
   tunnelling behaviours. WSL's paravirtual D3D12 is not identical to native D3D12, and Dzn may
   reject it at `vkEnumeratePhysicalDevices`. If so, the route is blocked at step 2 and the project
   reports that, with the Dzn error.
2. **WSLg's X server may not accept a D3D12-backed swapchain.** Presentation goes through a
   shared-memory path that Dzn must support. A failure here blocks rendering but not enumeration.
3. **Deadlock's feature requirements may exceed what Dzn implements.** The game ships its own
   Vulkan renderer; its required extensions and limits are the acceptance target, and Dzn is not
   built for a Source 2 title.

A blocked route, reported with its error and its evidence, is a completed experiment. A route
reported as working because software rendering answered is not.
