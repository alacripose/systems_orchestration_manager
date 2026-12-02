#!/usr/bin/env bash
# What can this WSL2 Debian actually do with Vulkan on the real GPU?
#
# The whole project rests on one question: can a Vulkan renderer inside WSL reach the physical
# NVIDIA GPU? WSL2 does not expose an NVIDIA Vulkan ICD, so the only route is D3D12 through
# /dev/dxg (libd3d12.so + libdxcore.so), which Mesa's Dzn driver (Vulkan-on-D3D12) can drive.
# This script measures what is present instead of assuming.
set -u

echo "=== 1. distro and kernel ==="
. /etc/os-release 2>/dev/null; echo "$PRETTY_NAME"; uname -r

echo
echo "=== 2. GPU passthrough devices ==="
ls -l /dev/dxg 2>&1
ls /usr/lib/wsl/lib/libd3d12.so /usr/lib/wsl/lib/libdxcore.so 2>&1
/usr/lib/wsl/lib/nvidia-smi --query-gpu=name,driver_version,compute_cap --format=csv,noheader 2>&1

echo
echo "=== 3. Vulkan loader and ICDs present ==="
ls /usr/share/vulkan/icd.d/ 2>&1
find / -name 'nvidia_icd.json' -not -path '/proc/*' 2>/dev/null | head -3
echo "loader:"; ls -l /usr/lib/x86_64-linux-gnu/libvulkan.so* 2>&1 | head -3

echo
echo "=== 4. Is Dzn (Vulkan-on-D3D12) available in this Mesa? ==="
echo "mesa-vulkan-drivers files:"
dpkg -L mesa-vulkan-drivers 2>/dev/null | grep -E 'icd|libvulkan_' | head -12
echo "dzn symbol/string probe:"
for lib in /usr/lib/x86_64-linux-gnu/libvulkan_lvp.so \
           /usr/lib/x86_64-linux-gnu/libvulkan_intel.so; do
  [ -f "$lib" ] || continue
  c=$(strings "$lib" 2>/dev/null | grep -c -i 'dzn\|d3d12')
  echo "  $lib -> $c dzn/d3d12 strings"
done

echo
echo "=== 5. Windows-side interop ==="
echo "WSLg:"; ls /mnt/wslg/.X11-unix/ 2>&1; ls /mnt/wslg/runtime-dir 2>&1 | head -3
echo "DISPLAY=${DISPLAY:-<unset>} WAYLAND_DISPLAY=${WAYLAND_DISPLAY:-<unset>}"

echo
echo "=== 6. Deadlock on this machine ==="
ls -d /mnt/*/Steam/steamapps/common/Deadlock 2>/dev/null
ls /mnt/*/Steam/steamapps/common/ 2>/dev/null | head -5

echo
echo "=== 7. What Debian offers for the Dzn route ==="
apt-cache policy mesa-vulkan-drivers directx-headers-dev 2>&1 | grep -E '^[a-z]|Candidate' | head -8
