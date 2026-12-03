"""Read the per-app audio route: which endpoint Python is assigned to, by id.

The owner clarified what was already set:

> in windows audio settings I set python from the dialin desk to Speakers (4 - High Definition Audio device)

That changes what this probe must measure. The previous version looked for **the system default** render
endpoint; Windows 11 also keeps a **per-application** device assignment, and that is what routes Python's
audio to Speakers (4) regardless of what the global default is. Reading the global default would have
answered a question the owner had already settled by hand, and reported the wrong device as the family's.

## Where Windows keeps it

    HKCU\\Software\\Microsoft\\Internet Explorer\\LowRegistry\\Audio\\PolicyConfig\\PropertyStore

One subkey per application. Each subkey carries the render endpoint GUID for that application, sometimes
under the default value and sometimes under a named role value. The subkey also carries the application's
identifier, so an entry can be attributed to `python3.13.exe` rather than guessed at from order.

## Three claims, and the third is the one that matters

  1. **the assignment exists** — Python has a per-app render endpoint recorded;
  2. **it names an endpoint that is active**, not one of the nine `state=4` (not present) entries;
  3. **that endpoint is the High Definition Audio Device** the owner named.

A per-app assignment pointing at a dead endpoint is a setting that looks configured and plays nothing, which
is exactly the class of failure this project keeps finding. So the probe resolves the GUID against the
render endpoint table and names the device, rather than reporting the GUID as if it were an answer.

    python probes/audio_output_route.py --receipt
"""
from __future__ import annotations

import argparse
import json
import pathlib
import struct
import sys
import wave

OWN = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(OWN))

PROJECT = OWN / "projects" / "family_radio"
BASE = PROJECT.relative_to(OWN).as_posix()

from devkit.dispatch import Dispatch  # noqa: E402
from devkit.ledger import Ledger, digest  # noqa: E402

RENDER_ROOT = r"SOFTWARE\Microsoft\Windows\CurrentVersion\MMDevices\Audio\Render"
POLICY_ROOT = (r"SOFTWARE\Microsoft\Internet Explorer\LowRegistry\Audio\PolicyConfig"
               r"\PropertyStore")
NAME_KEYS = (r"{b3f8fa53-0004-438e-9003-51a46e139bfc},6",
             r"{a45c254e-df1c-4efd-8020-67d146a850e0},2",
             r"{b3f8fa53-0004-438e-9003-51a46e139bfc},14")
STATE_NAMES = {1: "active", 2: "disabled", 4: "not-present", 8: "unplugged"}


def enum_endpoints() -> dict[str, dict]:
    """Every render endpoint by its GUID, so a per-app GUID can be resolved to a device name."""
    import winreg

    endpoints: dict[str, dict] = {}
    try:
        root = winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, RENDER_ROOT)
    except FileNotFoundError:
        return endpoints

    index = 0
    while True:
        try:
            guid = winreg.EnumKey(root, index)
        except OSError:
            break
        index += 1
        key = None
        try:
            key = winreg.OpenKey(root, rf"{RENDER_ROOT}\{guid}")
            row: dict = {"id": guid}
            try:
                row["state"] = winreg.QueryValueEx(key, "DeviceState")[0]
            except FileNotFoundError:
                row["state"] = None
            row["state_name"] = STATE_NAMES.get(row["state"], str(row["state"]))
            try:
                props = winreg.OpenKey(key, "Properties")
            except FileNotFoundError:
                props = None
            if props is not None:
                for name_key in NAME_KEYS:
                    try:
                        value = winreg.QueryValueEx(props, name_key)[0]
                    except FileNotFoundError:
                        continue
                    if value and not row.get("name"):
                        row["name"] = str(value)
                winreg.CloseKey(props)
            endpoints[guid.lower()] = row
        except FileNotFoundError:
            continue
        finally:
            if key is not None:
                winreg.CloseKey(key)
    winreg.CloseKey(root)
    return endpoints


def read_policy_store() -> list[dict]:
    """One row per application that Windows has a per-app audio route for."""
    import winreg

    rows: list[dict] = []
    try:
        root = winreg.OpenKey(winreg.HKEY_CURRENT_USER, POLICY_ROOT)
    except FileNotFoundError:
        return rows

    index = 0
    while True:
        try:
            subkey = winreg.EnumKey(root, index)
        except OSError:
            break
        index += 1
        full = rf"{POLICY_ROOT}\{subkey}"
        key = None
        try:
            key = winreg.OpenKey(winreg.HKEY_CURRENT_USER, full)
        except FileNotFoundError:
            continue
        row: dict = {"policy_key": subkey, "values": {}}
        value_index = 0
        while True:
            try:
                name, value, kind = winreg.EnumValue(key, value_index)
            except OSError:
                break
            value_index += 1
            if isinstance(value, bytes):
                text = None
                for encoding in ("utf-16-le", "utf-8", "mbcs"):
                    try:
                        candidate = value.decode(encoding, errors="strict").strip("\x00")
                    except (UnicodeDecodeError, LookupError):
                        continue
                    if candidate and candidate.isprintable():
                        text = candidate
                        break
                value = text if text is not None else value.hex()
            row["values"][name or "default"] = str(value)
        winreg.CloseKey(key)
        rows.append(row)
    winreg.CloseKey(root)
    return rows


def find_guids(value: str) -> list[str]:
    """Pull every GUID-shaped token out of a policy value, so an endpoint id is not missed by format."""
    import re

    pattern = re.compile(r"\{?([0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-"
                         r"[0-9a-fA-F]{12})\}?")
    return [match.group(1).lower() for match in pattern.finditer(value or "")]


def write_tone(path: pathlib.Path, rate: int = 44100, seconds: float = 1.5) -> dict:
    """A two-tone chime: two notes, so one stuck tone cannot pass as playback."""
    import math

    frames = bytearray()
    total = int(rate * seconds)
    for index in range(total):
        position = index / rate
        frequency = 440.0 if position < seconds / 2 else 660.0
        envelope = min(1.0, position * 40.0) * min(1.0, (seconds - position) * 40.0)
        sample = int(12000 * envelope * math.sin(2 * math.pi * frequency * position))
        frames += struct.pack("<h", max(-32768, min(32767, sample)))
    with wave.open(str(path), "wb") as handle:
        handle.setnchannels(1)
        handle.setsampwidth(2)
        handle.setframerate(rate)
        handle.writeframes(bytes(frames))
    return {"bytes": path.stat().st_size, "rate": rate, "seconds": seconds,
            "frequencies": [440.0, 660.0]}


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--receipt", action="store_true")
    parser.add_argument("--no-play", action="store_true")
    args = parser.parse_args(argv[1:])

    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, ValueError):
        pass

    ledger = Ledger(OWN)
    dispatch = Dispatch(OWN, ledger)
    report: dict = {
        "schema": "popit.audio-output-route/2",
        "owner_text": ("in windows audio settings I set python from the dialin desk to Speakers (4 - High "
                       "Definition Audio device)"),
        "requirement": ("from npow on as your working make sure I can hear any audio worked on through the "
                        "speakers 4 high definition audio device that's currently the rhe fgamilies output "
                        "audio device"),
    }

    endpoints = enum_endpoints()
    active = {guid: row for guid, row in endpoints.items() if row["state"] == 1}
    report["endpoints"] = {"total": len(endpoints), "active": len(active),
                           "active_rows": [{"id": guid, "name": row.get("name"),
                                            "state_name": row["state_name"]}
                                           for guid, row in active.items()]}
    print(f"  render endpoints: {len(endpoints)} total, {len(active)} active")
    for guid, row in active.items():
        print(f"    active  {row.get('name') or '(unnamed)':42s} {guid}")

    # --- the per-app policy store ---------------------------------------------------
    policy = read_policy_store()
    report["policy_entries"] = len(policy)
    print(f"\n  per-app policy entries: {len(policy)}")

    python_rows, other_rows = [], []
    for row in policy:
        blob = " ".join(row["values"].values())
        guids = [guid for guid in find_guids(blob) if guid in endpoints]
        labelled = row["values"]
        record = {"policy_key": row["policy_key"],
                  "endpoint_guids": guids,
                  "endpoint_names": [endpoints[guid].get("name") for guid in guids
                                     if guid in endpoints],
                  "values": labelled}
        if "python" in json.dumps(labelled).lower():
            python_rows.append(record)
        else:
            other_rows.append(record)
    report["python_routes"] = python_rows
    report["other_routes"] = other_rows[:8]

    if python_rows:
        print("  Python per-app route(s) found:")
        for row in python_rows:
            print(f"    key {row['policy_key']}")
            for name, value in row["values"].items():
                print(f"      {name[:44]:44s} {value[:46]}")
            print(f"      -> endpoints: {row['endpoint_names'] or row['endpoint_guids'] or 'none resolved'}")
    else:
        print("  no policy entry mentions python by name")

    # --- resolve: which endpoint does Python actually land on -----------------------
    resolved = []
    for row in python_rows:
        for guid in row["endpoint_guids"]:
            endpoint = endpoints.get(guid)
            if endpoint:
                resolved.append({"id": guid, "name": endpoint.get("name"),
                                 "state": endpoint["state_name"],
                                 "active": endpoint["state"] == 1})
    report["resolution"] = {
        "resolved": resolved,
        "any_active": any(row["active"] for row in resolved),
        "is_a_high_definition_device": any("high definition" in (row["name"] or "").lower()
                                          for row in resolved),
        "why_it_matters": ("a per-app assignment pointing at a state=4 endpoint is a setting that looks "
                           "configured and plays nothing"),
    }
    print(f"\n  resolved for python: {resolved or 'none'}")
    if resolved:
        for row in resolved:
            print(f"    {row['name'] or '(unnamed)'}  state={row['state']}  active={row['active']}")

    # --- render and play -----------------------------------------------------------
    tone: dict = {}
    played: dict = {"attempted": False}
    if not args.no_play:
        tone_path = PROJECT / "fixtures" / "chime.wav"
        tone = write_tone(tone_path)
        report["tone"] = {"path": "fixtures/chime.wav", **tone}
        print(f"\n  tone: {tone['bytes']} bytes, {tone['seconds']}s, {tone['rate']} Hz, "
              f"{tone['frequencies']} Hz, written as fixtures/chime.wav")
        try:
            import winsound
            winsound.PlaySound(str(tone_path), winsound.SND_FILENAME | winsound.SND_NODEFAULT)
            played = {"attempted": True, "library": "winsound", "returned": "no error",
                      "routed_by": "the per-app assignment for this python process"}
        except Exception as error:      # noqa: BLE001
            played = {"attempted": True, "library": "winsound",
                      "error": f"{type(error).__name__}: {error}"[:200]}
        print(f"  play: {played}")

    report["play"] = played
    report["verified"] = {
        "per_app_route_exists_for_python": bool(python_rows),
        "route_resolves_to_a_real_endpoint": bool(resolved),
        "that_endpoint_is_active": report["resolution"]["any_active"],
        "that_endpoint_is_a_high_definition_device":
            report["resolution"]["is_a_high_definition_device"],
        "wav_is_valid_pcm": tone.get("bytes", 0) > 44,
        "play_call_returned_without_error": played.get("returned") == "no error",
    }
    report["not_verified"] = {
        "audible_to_the_owner": ("nothing in this probe confirms the owner heard it. The receipt carries "
                                 "carriage: a per-app route to an active High Definition endpoint, a valid "
                                 "PCM file, and a play call that returned. Audibility is the owner's "
                                 "report."),
    }
    report["all_held"] = all(report["verified"].values())
    report["digest"] = digest({k: v for k, v in report.items() if k != "digest"})

    print(f"\n  verified: {json.dumps(report['verified'], indent=None)[:300]}")
    print(f"  NOT verified: audibility")
    print(f"  all held: {report['all_held']}")
    print(f"  digest: {report['digest']}")

    if args.receipt:
        dispatch.call("write_file", {"path": f"{BASE}/reports/audio-output-route.json",
                                     "content": json.dumps(report, indent=2) + "\n"})
        ledger.record("act", code="audio-output-route", all_held=report["all_held"],
                      python_route_active=report["resolution"]["any_active"],
                      digest=report["digest"])
        print(f"  receipt: {PROJECT / 'reports' / 'audio-output-route.json'}")
    return 0 if report["all_held"] else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
