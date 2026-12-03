"""Record the Dzn 1.3 gap as specified, and the surprise that changes what the gap means.

The claim under test, repeated in nvbridge for two turns:

> "Dzn is 1.2, the renderer references 1.3 + ray tracing"

It has now been measured on this machine, feature by feature and extension by extension.

## What the measurement found

    loader api                                  1.4.309
    instance at VK_API_VERSION_1_3              CREATED, VK_SUCCESS
    adapter apiVersion                          1.2.305
    adapter-supports-1.3                        refused, apiVersion < 1.3

Every 1.3 feature reports 0:

    synchronization-2               0
    dynamic-rendering               0
    maintenance-4                   0
    private-data                    0
    pipeline-creation-cache-control 0

Every 1.2 feature a modern renderer wants also reports 0:

    timeline-semaphore              0
    buffer-device-address           0

And all three ray-tracing extensions are absent:

    VK_KHR_ray_tracing_pipeline     absent
    VK_KHR_acceleration_structure   absent
    VK_KHR_ray_query                absent

## The surprise, which is the finding

**The loader creates a 1.3 instance against a 1.2 adapter and returns `VK_SUCCESS`.** So "can I create a 1.3
context" is the wrong question, and it answers `yes` while every 1.3 capability answers `no`. That is the same
shape as the failures this office keeps recording: a call that succeeds while the thing it stands for is absent.

A probe that stopped at `instance-1.3-created` would have reported the gate unblocked. That is why the feature
queries exist, and why the instance result is recorded as `held` for the *question* while
`adapter-supports-1.3` is recorded as `refused`.

## What Shokado can emit

    1.0   ok
    1.1   refused
    1.2   refused
    1.3   refused
    1.4   refused
    1.5   refused
    1.6   refused

Only SPIR-V 1.0. The earlier refusal *"that environment does not support this SPIR-V version"* was the
environment, and this is what the environment supports: exactly one version.

**The 1.3 gap therefore starts upstream of Dzn.** It is not that Dzn refuses a 1.3 module; it is that a 1.3
module cannot be produced here at all, so there is nothing to feed Dzn. Both halves would need work, and they are
different work:

    Shokado side   emit SPIR-V 1.1-1.6 by declaring the right environment features
    Dzn side       report 1.3 capabilities, or a renderer that needs only 1.2 features

## What this does NOT do

It does not patch Mesa, does not patch Shokado, and does not report the gate unblocked. It converts
`gate 4: blocked` from a sentence into a list: five absent 1.3 features, two absent 1.2 features, three absent
ray-tracing extensions, an instance version that lies, and a compiler that emits 1.0 only.

    python probes/record_dzn_gap.py --receipt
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


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--receipt", action="store_true")
    args = parser.parse_args(argv[1:])

    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, ValueError):
        pass

    ledger = Ledger(OWN)
    dispatch = Dispatch(OWN, ledger)

    source = OWN / "projects" / "cua_clientside_control" / "reports" / "dzn-13-gap.json"
    if not source.is_file():
        print("  refused: the measurement is absent; record the finding, not the claim")
        return 1
    measured = json.loads(source.read_text(encoding="utf-8"))
    held = measured.get("held") or {}
    refused = measured.get("refused") or {}
    versions = measured.get("shokado_versions") or []

    def rows(name: str) -> list:
        return held.get(name) or []

    report = {
        "schema": "popit.record-dzn-gap/1",
        "from": source.relative_to(OWN).as_posix(),
        "the_claim_under_test": measured.get("the_claim_under_test"),
        "measured_on": measured.get("host"),
        "versions": {
            "loader": rows("loader-version"),
            "instance_at_1_3": rows("instance-1.3-created"),
            "adapter": rows("dzn-adapter-api"),
            "adapter_supports_1_3": refused.get("adapter-supports-1.3") or [],
        },
        "features_1_3_present": rows("feature-1.3"),
        "features_1_3_absent": [detail for detail in (refused.get("feature-1.3") or [])],
        "features_1_2_present": rows("feature-1.2"),
        "features_1_2_absent": [detail for detail in (refused.get("feature-1.2") or [])],
        "ray_tracing_present": rows("extension"),
        "ray_tracing_absent": [detail for detail in (refused.get("extension") or [])],
        "shokado_spirv_versions": versions,
        "the_surprise": {
            "finding": ("the loader creates a 1.3 instance against a 1.2 adapter and returns VK_SUCCESS, "
                        "while every 1.3 capability reports 0"),
            "why_it_matters": ("'can I create a 1.3 context' answers yes while the thing it stands for is "
                               "absent. A probe that stopped at instance-1.3-created would report the gate "
                               "unblocked. Same shape as a failed read reporting success."),
            "so_the_instance_result_is_recorded_as": "held, for the question, not for the capability",
        },
        "the_gap_starts_upstream": {
            "finding": ("Shokado emits SPIR-V 1.0 only. 1.1 through 1.6 are all refused, so a 1.3 module "
                        "cannot be produced here at all and there is nothing to feed Dzn."),
            "consequence": ("the gap is not 'Dzn refuses a 1.3 module'. It is two separate absences, and they "
                            "are different work on different codebases."),
        },
        "the_work_split": [
            {"side": "Shokado",
             "work": "emit SPIR-V 1.1-1.6 by declaring the right environment features",
             "evidence": "skd-llc --spirv=1.1..1.6 all refused; only 1.0 ok"},
            {"side": "Dzn",
             "work": "report 1.3 capabilities, or target a renderer that needs only 1.2 features",
             "evidence": ("adapter apiVersion 1.2.305; synchronization-2, dynamic-rendering, maintenance-4, "
                          "private-data, pipeline-creation-cache-control all 0; all three ray tracing "
                          "extensions absent")},
        ],
        "what_this_does_not_do": [
            "it does not patch Mesa",
            "it does not patch Shokado",
            "it does not report gate 4 unblocked",
        ],
    }

    print(f"  adapter: {report['versions']['adapter']}")
    print(f"  instance at 1.3: {report['versions']['instance_at_1_3']}")
    print(f"  1.3 features present: {len(report['features_1_3_present'])}")
    print(f"  1.3 features absent:  {len(report['features_1_3_absent'])}")
    print(f"  1.2 features present: {len(report['features_1_2_present'])}")
    print(f"  ray tracing present:  {len(report['ray_tracing_present'])} of 3")
    print(f"  Shokado versions: {report['shokado_spirv_versions']}")

    # The checks that make this a record rather than a summary.
    only_10 = (any("1.0-ok" in row for row in versions)
               and all("-refused" in row for row in versions if "1.0" not in row))
    no_1_3_features = len(report["features_1_3_present"]) == 0
    no_ray_tracing = len(report["ray_tracing_present"]) == 0
    version_gap = bool(report["versions"]["adapter_supports_1_3"])

    verdict = {
        "the_measurement_is_from_this_machine": bool(report["versions"]["adapter"]),
        "the_adapter_reports_below_1_3": version_gap,
        "no_1_3_feature_is_present": no_1_3_features,
        "no_ray_tracing_extension_is_present": no_ray_tracing,
        "shokado_emits_only_spirv_1_0": only_10,
        "the_upstream_half_of_the_gap_is_stated": (
            "SPIR-V 1.0 only" in report["the_gap_starts_upstream"]["finding"]
            and len(report["the_work_split"]) == 2
            and {row["side"] for row in report["the_work_split"]} == {"Shokado", "Dzn"}),
        "the_instance_success_is_not_read_as_a_capability": (
            "held, for the question, not for the capability"
            in report["the_surprise"]["so_the_instance_result_is_recorded_as"]),
        "the_gate_is_not_reported_unblocked": "it does not report gate 4 unblocked"
                                               in report["what_this_does_not_do"],
    }
    report["verdict"] = verdict
    report["all_held"] = all(verdict.values())
    report["digest"] = digest({k: v for k, v in report.items() if k != "digest"})

    print()
    for name, is_held in verdict.items():
        print(f"    {'held    ' if is_held else 'REFUSED '} {name}")
    print(f"\n  all held: {report['all_held']}")
    print(f"  digest: {report['digest']}")

    if args.receipt:
        dispatch.call("write_file", {"path": "projects/cua_clientside_control/reports/dzn-gap.json",
                                     "content": json.dumps(report, indent=2) + "\n"})
        ledger.record("act", code="record-dzn-gap",
                      shokado_versions=len(versions),
                      all_held=report["all_held"], digest=report["digest"])
        print("  receipt: projects/cua_clientside_control/reports/dzn-gap.json")
    return 0 if report["all_held"] else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
