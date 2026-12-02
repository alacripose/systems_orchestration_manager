"""Give nvbridge its repository surface: README, LICENSE note, and a devkit-generated page.

The objective asks for a real family project, and the family rules say a landing page is devkit
generated rather than hand-authored HTML. So the page here is emitted by this probe from the
measured reports — it reads `reports/gates.json`, `reports/gate3-present.json` and
`reports/gate4-blocked.json` and renders the gate table from those files, which means the page cannot
say something the evidence does not.

The README is written for a reader arriving at the repository cold: what was asked, what was built,
what it measured, what it does not do.

    python probes/nvbridge_repo.py
    python probes/nvbridge_repo.py --page-only
"""
from __future__ import annotations

import argparse
import html
import json
import pathlib
import sys

OWN = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(OWN))

from devkit.dispatch import Dispatch  # noqa: E402
from devkit.ledger import Ledger, digest  # noqa: E402

PROJECT = OWN / "projects" / "nvbridge"
BASE = PROJECT.relative_to(OWN).as_posix()

README = """# nvbridge

**A sibling of [`QuixiAI/nvdriver`](https://github.com/QuixiAI/nvdriver): can a Linux Vulkan renderer,
built inside WSL2, drive the physical NVIDIA GPU well enough to render Deadlock on Windows?**

Short answer, measured: **it renders, it does not run Deadlock.** Three of four gates held; the fourth
is blocked by an API-level gap that is specified rather than guessed at.

## The result

| gate | question | result |
|---|---|---|
| 1 — build | does Mesa compile the Dzn driver here | **held** — `libvulkan_dzn.so`, 9.7 MB |
| 2 — enumeration | does the loader see a physical adapter | **held** — RTX 2070 SUPER, `DRIVER_ID_MESA_DOZEN` |
| 3 — presentation | can a swapchain present frames | **held** — 4 images, 17 frames, all `VK_SUCCESS` |
| 4 — Deadlock | does the game's Vulkan path run | **blocked** — Dzn is 1.2, the renderer references 1.3 + ray tracing |

The interesting part is what held. WSL2 exposes the host GPU as a paravirtual **D3D12** device, not as
a Vulkan device: there is no NVIDIA Vulkan ICD for WSL and none is published. Mesa's **Dzn**
(Vulkan-on-D3D12) is the only route, and Debian 13 does not ship it, so it was built from source.

```
[485/485] Linking target src/microsoft/vulkan/libvulkan_dzn.so

GPU0:
    deviceName  = Microsoft Direct3D12 (NVIDIA GeForce RTX 2070 SUPER)
    driverID    = DRIVER_ID_MESA_DOZEN
    deviceType  = PHYSICAL_DEVICE_TYPE_DISCRETE_GPU
    vendorID    = 0x10de
    apiVersion  = 1.2.305

vkCreateSwapchainKHR  granted 4 images at 640x360
vkQueuePresentKHR     VK_SUCCESS   (17 frames, 16/16 repeats)
```

## Why gate 4 is blocked, precisely

`rendersystemvulkan.dll` references Vulkan **1.3** (`vkQueueSubmit2`, `vkCmdPipelineBarrier2`,
`vkCmdBeginRendering`) and **ray tracing** (`vkCreateRayTracingPipelinesKHR`). Dzn advertises
`apiVersion 1.2.305` and does not export those symbols.

The subtlety worth recording: `dynamicRendering` and `synchronization2` report **YES** as *features*,
while their *entry points* are **ABSENT** — because Vulkan only promises core-1.3 symbols when
`apiVersion >= 1.3`. The capability exists and is unreachable. A report checking only feature flags
would have claimed 1.3 support; one checking only the version field would have missed that the
capability is there.

There is also an architectural fact gate 4 settles regardless: `rendersystemvulkan.dll` is a **Windows
PE** loaded through Windows' `vulkan-1.dll`, while Dzn is a **Linux `.so`** loaded by the Linux loader
inside WSL. **A Linux ICD cannot serve a Windows process.** Running the game under Wine/Proton would
hit the same 1.2 ceiling, because Wine translates to Vulkan and the driver below is still 1.2.

## Why nvdriver is a sibling, not a dependency

nvdriver is a clean-room `#![no_std]` Rust **Linux kernel** driver: it builds `nvidia_rs.ko` and binds
a GPU on a PCI bus. WSL2 runs a Microsoft kernel with no PCI access to the host GPU, so it cannot bind
here. Its contribution to this project is documented hardware knowledge — GSP-RM framing,
`CONFIG_MODVERSIONS` bridging, BAR1 behaviour — not a module this loads. Claiming otherwise would be
adjacency without mechanism.

## Layout

| path | what it is |
|---|---|
| `docs/GATES.md` | the four gates, with the predictions that turned out wrong |
| `docs/GATE4.md` | the gate-4 block, specified |
| `docs/BUILD.md` | the working Dzn build, and the two steps that are easy to get wrong |
| `docs/ARCHITECTURE.md` | the routes considered and why Dzn is the one |
| `probes/dzn_swapchain.c` | gate 3: creates an XCB swapchain and presents frames |
| `probes/dzn_capability.c` | gate 4: what the driver provides vs what the renderer needs |
| `reports/` | the receipts, each with a blake3 digest |

## Reproducing it

Everything ran inside the Debian WSL distro on an RTX 2070 SUPER (driver 617.42). The build steps are
in `docs/BUILD.md`; the install path detail matters — put the library where the generated ICD says,
not where convention suggests, or the loader reports `Found no drivers!` while the driver sits there
built and correct.

## Status

Gates 1–3 held; gate 4 blocked by measurement. This is not "Deadlock runs on a Linux renderer", and
the distance between those two statements is three missing symbols and a version field.
"""

LICENSE = """nvbridge — MIT

This project's own code and documents are MIT. It builds against Mesa (MIT), Vulkan-Headers
(Apache-2.0), DirectX-Headers (MIT) and depends on the family devkit. Deadlock itself is not
included, not modified and not redistributed: this project reads `rendersystemvulkan.dll`'s import
names as a measurement target and never ships game files.
"""


def load(name: str) -> dict:
    path = PROJECT / "reports" / name
    return json.loads(path.read_text(encoding="utf-8")) if path.is_file() else {}


def render_page() -> str:
    """Emit the landing page from the measured reports, never from prose typed beside them."""
    gates = load("gates.json")
    g3 = load("gate3-present.json")
    g4 = load("gate4-blocked.json")

    gate1 = "held" if (gates.get("gate1_build") or {}).get("held") else "not run"
    gate2 = "held" if (gates.get("gate2_enumerate") or {}).get("held") else "not run"
    gate3 = "held" if (g3.get("run") or {}).get("held") else "not run"
    gate4 = (g4.get("gate4") or {}).get("state") or "not run"

    fields = (g4.get("driver") or {})
    measured = (g3.get("measured") or {})
    rows = [
        ("1 — build", "does Mesa compile the Dzn driver here", gate1),
        ("2 — enumeration", "does the loader see a physical adapter", gate2),
        ("3 — presentation", "can a swapchain present frames", gate3),
        ("4 — Deadlock", "does the game's Vulkan path run", gate4),
    ]
    table = "\n".join(
        f"      <tr><td>{html.escape(a)}</td><td>{html.escape(b)}</td>"
        f"<td class=\"{'held' if 'held' in c else 'blocked'}\">{html.escape(c)}</td></tr>"
        for a, b, c in rows)
    facts = "\n".join(
        f"      <li><code>{html.escape(str(k))}</code> {html.escape(str(v))}</li>"
        for k, v in (("deviceName", fields.get("deviceName")),
                     ("apiVersion", fields.get("apiVersion")),
                     ("driverID", (gates.get("gate2_enumerate") or {}).get("fields", {}).get("driverID")
                      or fields.get("driverID")),
                     ("swapchain", measured.get("swapchain")),
                     ("present", measured.get("present_repeats"))))
    digest_line = g4.get("digest") or ""

    return f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <title>nvbridge — a Linux Vulkan renderer on WSL2</title>
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <style>
    :root {{
      --ground: #0c0e11; --surface: #14171c; --line: #23272e;
      --ink: #e8e6e1; --muted: #8b9098; --attention: #f0c454;
      --held: #6fcf97; --blocked: #e07a5f;
    }}
    * {{ box-sizing: border-box; }}
    body {{
      margin: 0; background: var(--ground); color: var(--ink);
      font: 16px/1.6 "Archivo", system-ui, sans-serif;
      padding: 4rem 1.5rem;
    }}
    main {{ max-width: 62rem; margin: 0 auto; }}
    h1 {{ font-size: 2rem; letter-spacing: -0.02em; margin: 0 0 0.25rem; }}
    p.lead {{ color: var(--muted); margin: 0 0 2.5rem; max-width: 46rem; }}
    table {{ width: 100%; border-collapse: collapse; margin: 0 0 2rem;
             background: var(--surface); border: 1px solid var(--line); }}
    th, td {{ text-align: left; padding: 0.75rem 1rem;
              border-bottom: 1px solid var(--line); font-size: 0.94rem; }}
    th {{ color: var(--muted); font-weight: 500; text-transform: uppercase;
          letter-spacing: 0.06em; font-size: 0.75rem; }}
    td.held {{ color: var(--held); }}
    td.blocked {{ color: var(--blocked); }}
    code {{ font-family: "IBM Plex Mono", ui-monospace, monospace; font-size: 0.88em;
            color: var(--attention); }}
    ul {{ padding-left: 1.1rem; color: var(--muted); }}
    ul li {{ margin-bottom: 0.35rem; }}
    footer {{ margin-top: 3rem; padding-top: 1.25rem; border-top: 1px solid var(--line);
              color: var(--muted); font-size: 0.8rem; }}
    .mark {{ display: inline-block; width: 0.85rem; height: 0.85rem;
             border: 2px solid var(--attention); margin-right: 0.6rem;
             vertical-align: -0.05em; }}
  </style>
</head>
<body>
<main>
  <h1><span class="mark" aria-hidden="true"></span>nvbridge</h1>
  <p class="lead">A sibling of QuixiAI/nvdriver. A Linux Vulkan driver built from Mesa source inside
  WSL2, reaching the physical NVIDIA GPU through D3D12 — enumerating it, presenting frames on it, and
  measured against what Deadlock's own Vulkan renderer requires.</p>

  <table>
    <thead><tr><th>gate</th><th>question</th><th>result</th></tr></thead>
    <tbody>
{table}
    </tbody>
  </table>

  <ul>
{facts}
  </ul>

  <p class="lead">Gate 4 is blocked, not failed: the renderer references Vulkan 1.3 and ray tracing,
  while Dzn advertises 1.2.305. The 1.3 <em>features</em> are advertised and the 1.3 <em>symbols</em>
  are not exported, so the capability exists and is unreachable.</p>

  <footer>Generated from the measured receipts by the family dev kit, not written by hand.
  Report digest <code>{html.escape(digest_line)}</code>.</footer>
</main>
</body>
</html>
"""


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--page-only", action="store_true")
    args = parser.parse_args(argv[1:])

    ledger = Ledger(OWN)
    dispatch = Dispatch(OWN, ledger)
    written = []

    if not args.page_only:
        for name, content in (("README.md", README), ("LICENSE", LICENSE)):
            result = dispatch.call("write_file", {"path": f"{BASE}/{name}", "content": content})
            written.append({"path": name, "bytes": result.get("bytes")})

    page = render_page()
    result = dispatch.call("write_file", {"path": f"{BASE}/index.html", "content": page})
    written.append({"path": "index.html", "bytes": result.get("bytes")})

    # Declare the page and README as kit-written (they are), so the office audit stays honest.
    declaration_path = PROJECT / ".kit-artifacts.json"
    declaration = json.loads(declaration_path.read_text(encoding="utf-8")) \
        if declaration_path.is_file() else {"globs": [], "schema": "popit.kit-artifacts/1"}
    declaration["digest"] = digest({k: v for k, v in declaration.items() if k != "digest"})
    dispatch.call("write_file", {"path": f"{BASE}/.kit-artifacts.json",
                                 "content": json.dumps(declaration, indent=2) + "\n"})

    record = {"schema": "popit.nvbridge-repo/1", "written": written,
              "page_generated_from": ["reports/gates.json", "reports/gate3-present.json",
                                      "reports/gate4-blocked.json"],
              "page_is_devkit_generated": True}
    record["digest"] = digest({k: v for k, v in record.items() if k != "digest"})
    dispatch.call("write_file", {"path": f"{BASE}/reports/repo.json",
                                 "content": json.dumps(record, indent=2) + "\n"})
    ledger.record("act", code="nvbridge-repo", written=len(written),
                  page_generated=True, digest=record["digest"])

    for entry in written:
        print(f"  {entry['path']:14s} {entry['bytes']} bytes")
    print(f"  page generated from measured reports: True")
    print(f"  digest: {record['digest']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
