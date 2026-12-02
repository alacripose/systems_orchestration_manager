"""Write nvbridge's documents through the dev kit, and file its ticket.

The project needs the family's own register at its root, not a stub: `AGENTS.md` carries the
permanent fixture block verbatim, and its own rules are nvbridge's, written after measurement. This
writes them through `Dispatch.call("write_file", ...)` so every byte has a kit receipt, and records
the project's ticket as a file the office can hand to GitHub.

    python probes/nvbridge_docs.py
"""
from __future__ import annotations

import argparse
import json
import pathlib
import sys

OWN = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(OWN))

from devkit.dispatch import Dispatch  # noqa: E402
from devkit.ledger import Ledger, digest  # noqa: E402

PROJECT = OWN / "projects" / "nvbridge"
BASE = PROJECT.relative_to(OWN).as_posix()
SCHEMA = "popit.nvbridge-docs/1"

# The permanent fixture, carried verbatim from the office AGENTS.md. A project that paraphrases it
# has not carried it: the block is the register, and its digest is how an auditor checks it moved
# intact.
FIXTURE_BEGIN = "**family-permanent-fixture:begin**"
FIXTURE_END = "**family-permanent-fixture:end**"

AGENTS_HEAD = """# nvbridge — AGENTS.md

**Sibling of [`QuixiAI/nvdriver`](https://github.com/QuixiAI/nvdriver).** nvdriver is a clean-room
`#![no_std]` Rust **Linux kernel** driver for NVIDIA GPUs. nvbridge asks the question it provokes:
can the Linux graphics stack it belongs to be made to render a Windows game — Deadlock — on this
machine?

## What this project is, measured

The project's own capability report (`reports/capability.json`, written by
`probes/nvbridge_build.py` through the dev kit) establishes four things and refuses to assume any of
them:

1. **The GPU is reachable as D3D12 and CUDA, never as an NVIDIA Vulkan ICD.** `/dev/dxg`,
   `libd3d12.so`, `libdxcore.so` and `libcuda.so.1` are present; `nvidia_icd.json` is absent and
   NVIDIA publishes none for WSL. Vulkan does not reach this GPU through the NVIDIA driver inside
   the distro, and no configuration change makes it.
2. **Vulkan-on-D3D12 (Mesa Dzn) is the only route, and Debian 13 does not ship it.** D3D12 is what
   WSL actually exposes; Dzn is the translator. Mesa 25.0.7 in Debian builds `lavapipe` (software)
   but not `libvulkan_dzn.so`. The driver has to be built from source.
3. **Deadlock already contains a native Vulkan renderer and its shaders.** `rendersystemvulkan.dll`
   and `shaders_vulkan*.vpk` ship with the game, so a renderer has a real consumer.
4. **nvdriver cannot bind inside WSL2.** It builds `nvidia_rs.ko` against Linux kernel headers and
   binds a GPU on a PCI bus. WSL2 runs a Microsoft kernel with no PCI access to the host GPU. The
   project therefore uses nvdriver as *documented hardware knowledge*, not as a loadable module.

## Rules this project adds

- **A measurement before an architecture.** Every claim in this project's documents carries a row
  in `reports/capability.json` or `reports/wsl-probe.json`, which a reader can re-run.
- **Dzn is the deliverable, not a workaround.** The experiment is whether a Mesa driver built from
  source inside WSL can render Deadlock's Vulkan path on real NVIDIA hardware. It is not a claim
  that WSL has Vulkan.
- **No hand-authored graphics.** No landing page, report page or diagram in this project is written
  by hand; they come from the devkit.
- **Office acts go through the kit.** The owner ruled on 2026-12-02 that this office may use WSL as a
  workspace (`logs/authority/2026-12-02-office-may-use-wsl-as-workspace.jsonl`), because the Debian
  machine is not a good fit for a Windows-side Vulkan experiment. The workspace is authorized; the
  act still runs through `devkit.dispatch`, and the kit's rule that a Debian project may not answer
  a Debian act from WSL is untouched.
- **A blocked route is reported as blocked.** If Dzn cannot be built or cannot present to the game,
  that is the result and it is written down with its evidence, not replaced by a smaller claim.

"""

AGENTS_TAIL = """
## Where the work lives

| path | what it is |
|---|---|
| `probes/nvbridge_build.py` | the kit-dispatched build and capability run (in the office) |
| `probes/wsl_probe.py` | carries one measurement script into the Debian distro |
| `reports/capability.json` | the findings, each naming the rows it rests on |
| `reports/wsl-probe.json` | the raw rows: one measurement per line, plus exit code |
| `docs/ARCHITECTURE.md` | the three routes considered and the one being built |
| `docs/BUILD.md` | how to build Mesa Dzn in WSL, and what is expected to fail |
| `tickets/NVB-0001.md` | the evidence-backed ticket for this work |

## The permanent fixture

Carried verbatim from the office `AGENTS.md`. It is the family's register; this project obeys it.
"""

ARCHITECTURE = """# Architecture: three routes to a Linux Vulkan renderer on this machine

The goal is a Linux/Debian Vulkan renderer that renders Deadlock on Windows. "On Windows" and
"Linux renderer" pull in opposite directions, so the honest move is to name the possible routes and
measure which are open, rather than assume one.

## Route A — nvdriver on a real Linux install (not available here)

`nvdriver` is the Linux kernel driver for the GPU. On bare-metal Linux it binds the card and provides
`nvidia-drm`, and a Linux Vulkan ICD from the NVIDIA userspace stack renders on it. That is the
route nvdriver exists for, and it does not run in this environment: WSL2's kernel is Microsoft's,
with no PCI access to the host GPU, so `nvidia_rs.ko` has nothing to bind. **Measured:** the probed
kernel is `6.18.33.2-microsoft-standard-WSL2` and `systemd-detect-virt` answers `wsl`.

This route is where nvdriver's value actually goes: its documentation of the hardware, its
`CONFIG_MODVERSIONS` bridge technique and its GSP-RM framing are the knowledge base. It is not a
module this experiment loads.

## Route B — Mesa Dzn (Vulkan-on-D3D12) inside WSL2 — **the route being built**

WSL2 exposes the host GPU as a paravirtual D3D12 device (`/dev/dxg` + `libd3d12.so`). Mesa's Dzn
driver translates Vulkan calls into D3D12 ones, so a Vulkan renderer built from Linux sources can
drive the real NVIDIA GPU through Microsoft's translation layer.

What this requires, and what is measured about it:

| requirement | state |
|---|---|
| `/dev/dxg` present | **present** |
| `libd3d12.so`, `libdxcore.so` | **present** |
| DirectX-Headers (build dependency) | available: candidate `1.614.1-1` |
| `libvulkan_dzn.so` | **absent** — must be built |
| Mesa version | `25.0.7-2+deb13u1`, builds `lavapipe` but not Dzn |
| Vulkan loader | present; `ldconfig` resolves `libvulkan_virtio.so` |
| A display for presentation | `/mnt/wslg/.X11-unix/X0`, `DISPLAY=:0` |

That last row is the one that decides whether this is a renderer or a compute path: **WSLg presents
an X display**, so a Vulkan swapchain has somewhere to go. Whether Dzn can back that swapchain on
this GPU is the open question the build answers.

## Route C — drive Deadlock's own Vulkan renderer from Linux (rejected as written)

Deadlock ships `rendersystemvulkan.dll` and `shaders_vulkan*.vpk`. A tempting reading is "the game
already speaks Vulkan, so point Linux Vulkan at it". It does not follow: `rendersystemvulkan.dll` is
a **Windows PE** loaded by `deadlock.exe` through the Windows Vulkan loader. A Linux Mesa driver
cannot be injected into that process, and no Linux `.so` can satisfy a Windows `LoadLibrary`. The game
would have to be re-linked, which is not this project.

What that file *does* give the project is a consumer: it fixes the Vulkan feature set and shader
compilation the renderer must satisfy, which is a much better target than a synthetic triangle.

## What is being built, concretely

1. Build Mesa with `-Dvulkan-drivers=dzn` inside the Debian WSL distro, against DirectX-Headers
   (`docs/BUILD.md`).
2. Install the resulting ICD and confirm the loader enumerates a **physical** device — not
   `lavapipe`, whose presence would otherwise make a Vulkan test pass while proving nothing about
   the GPU.
3. Present a swapchain through WSLg's X display, and record what Dzn reports about the adapter.
4. Only then attempt Deadlock: the game's Vulkan feature requirements are the acceptance target.

Step 2 is the project's real gate. A `vulkaninfo` that lists `llvmpipe` is a **failure** dressed as
a success, and this project treats it as one.
"""

BUILD = """# Building Mesa Dzn inside the Debian WSL distro

Dzn is Mesa's Vulkan-on-D3D12 driver. Debian 13 ships Mesa `25.0.7-2+deb13u1` without it, so it is
built from source. These are the steps, and what each one is expected to prove or fail on.

## Prerequisites

```sh
sudo apt-get update
sudo apt-get install -y build-essential meson ninja-build pkg-config git \\
    python3-mako python3-yaml python3-packaging \\
    directx-headers-dev libvulkan-dev libd3d12-dev 2>/dev/null || true
```

`directx-headers-dev` is measured available (`Candidate: 1.614.1-1`). `libd3d12-dev` may not exist in
Debian; if it does not, the D3D12 headers come from DirectX-Headers and the DXCore interface is
resolved at runtime from `/usr/lib/wsl/lib/libdxcore.so`, which **is** present.

## Configure

```sh
git clone --depth 1 --branch mesa-25.0.7 https://gitlab.freedesktop.org/mesa/mesa.git
cd mesa
meson setup build --buildtype=release \\
    -Dvulkan-drivers=dzn -Dgallium-drivers= -Dglx=disabled \\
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
sudo install -m644 build/src/vulkan/dzn/dzn_icd.x86_64.json \\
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
"""

TICKET = """# NVB-0001 — Build a Linux Vulkan renderer for Deadlock on Windows through WSL2

**Project:** nvbridge (sibling of [QuixiAI/nvdriver](https://github.com/QuixiAI/nvdriver))
**Opened:** 2026-12-02
**Owner direction:** *"make a sibling family project that takes this project: https://github.com/QuixiAI/nvdriver and using WSL, creates an experimental linux based debian vulkan renderer that runs on windows for deadlock"*

## Goal

A Linux/Debian Vulkan renderer, built inside WSL2, that can render Deadlock on this Windows machine.

## Measured starting point

Every row below is from `reports/wsl-probe.json`, produced by kit-dispatched
`probes/nvbridge_build.py`. Digest of the findings report: `reports/capability.json`.

| Fact | Value |
|---|---|
| Distro | Debian GNU/Linux 13 (trixie) |
| Kernel | `6.18.33.2-microsoft-standard-WSL2` (`systemd-detect-virt` = `wsl`) |
| GPU | NVIDIA GeForce RTX 2070 SUPER, driver 617.42, compute 7.5 |
| `/dev/dxg` | present |
| `libd3d12.so` / `libdxcore.so` | present |
| `libcuda.so.1` | present |
| NVIDIA Vulkan ICD | **absent** (and none is published for WSL) |
| Mesa | `25.0.7-2+deb13u1`, builds `lavapipe`, **not** Dzn |
| `libvulkan_dzn.so` | **absent** |
| Display | WSLg `/mnt/wslg/.X11-unix/X0`, `DISPLAY=:0` |
| Deadlock | present at `/mnt/d/SteamLibrary/steamapps/common/Deadlock` |
| `rendersystemvulkan.dll` | present |
| `shaders_vulkan_dir.vpk` | present |

## Why nvdriver is a sibling and not a dependency

nvdriver is a `#![no_std]` Rust **Linux kernel** driver. It builds `nvidia_rs.ko` and binds a GPU on
a PCI bus. WSL2 has no PCI access to the host GPU and no loadable NVIDIA kernel module, so it cannot
bind here. Its contribution is documented hardware knowledge — GSP-RM framing, `CONFIG_MODVERSIONS`
bridging, PCIe/BAR1 behaviour — not a module this experiment loads. Claiming otherwise would be
the kind of adjacency-without-mechanism this family refuses.

## Acceptance gates

1. **Build gate** — Mesa configured with `-Dvulkan-drivers=dzn` compiles in the distro, or its
   failure is recorded with the compiler error.
2. **Enumeration gate** — the Vulkan loader enumerates a **physical** NVIDIA adapter through Dzn.
   `llvmpipe` / `lavapipe` does **not** satisfy this gate; it is the failure mode that looks like
   success.
3. **Presentation gate** — a swapchain is created and presented through WSLg's X display.
4. **Deadlock gate** — the game's Vulkan path is attempted, with its feature requirements as the
   target.

Each gate is pass, refused-with-evidence, or not-run. No gate is inferred from another.

## Evidence

- `probes/nvbridge_build.py` — kit-dispatched build and measurement
- `reports/capability.json` — findings, each naming the rows it rests on
- `reports/wsl-probe.json` — the raw measurements and exit code
- `docs/ARCHITECTURE.md` — the three routes and why two are rejected
- `docs/BUILD.md` — the Dzn build steps and the three expected failure points

## Honest status

Started, not finished. The capability report is complete and held at 4/4; the Dzn build is the
next act. If Dzn cannot be built or cannot enumerate the real adapter, that is this ticket's result.
"""


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args(argv[1:])

    office_agents = (OWN / "AGENTS.md").read_text(encoding="utf-8", errors="replace")
    start = office_agents.find(FIXTURE_BEGIN)
    end = office_agents.find(FIXTURE_END)
    if start < 0 or end < 0:
        print("  REFUSED: the office AGENTS.md carries no fixture block to copy")
        return 2
    fixture = office_agents[start:end + len(FIXTURE_END)]
    fixture_digest = digest({"fixture": fixture})

    documents = {
        "AGENTS.md": AGENTS_HEAD + "\n" + fixture + "\n" + AGENTS_TAIL,
        "docs/ARCHITECTURE.md": ARCHITECTURE,
        "docs/BUILD.md": BUILD,
        "tickets/NVB-0001.md": TICKET,
    }

    if args.check:
        print(json.dumps({"fixture_digest": fixture_digest,
                          "documents": sorted(documents)}, indent=2))
        return 0

    ledger = Ledger(OWN)
    dispatch = Dispatch(OWN, ledger)
    written = []
    for name, content in documents.items():
        result = dispatch.call("write_file", {"path": f"{BASE}/{name}", "content": content})
        written.append({"path": name, "bytes": result.get("bytes")})

    record = {"schema": SCHEMA, "project": BASE, "written": written,
              "fixture_digest": fixture_digest,
              "fixture_bytes": len(fixture.encode("utf-8")),
              "fixture_verbatim": True}
    record["digest"] = digest({k: v for k, v in record.items() if k != "digest"})
    dispatch.call("write_file", {"path": f"{BASE}/reports/documents.json",
                                 "content": json.dumps(record, indent=2) + "\n"})
    ledger.record("act", code="nvbridge-documents", written=len(written),
                  fixture_digest=fixture_digest, digest=record["digest"])

    print(f"  documents written through the kit: {len(written)}")
    for entry in written:
        print(f"    {entry['path']:28s} {entry['bytes']} bytes")
    print(f"  fixture carried verbatim: {len(fixture.encode('utf-8'))} bytes "
          f"({fixture_digest[:30]})")
    print(f"  digest: {record['digest']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
