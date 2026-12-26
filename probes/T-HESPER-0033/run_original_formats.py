import pathlib
import sys

ROOT = pathlib.Path("/mnt/f/Documents/systems_orchestration_manager/probes/T-HESPER-0033")
sys.path.insert(0, str(ROOT))
import orig_formats as f

for line in (ROOT / "cases.txt").read_text().splitlines():
    if not line:
        continue
    label, op, family, arg = line.split("|", 3)
    if op == "derive":
        print(f"row {label} ok op derive id {f.derive_id(family, arg)}")
    elif op == "contract":
        text = f.contract(family, int(arg))
        print(f"row {label} ok op contract hex {text.encode('utf-8').hex()}")
    elif op == "current":
        print(f"row {label} ok op current id {f.current(family)}")
    elif op == "same_family":
        v = f.same_family(arg, family)
        print(f"row {label} ok op same_family bool {str(v).lower()}")
    elif op == "is_legacy":
        v = f.is_legacy(arg, family)
        print(f"row {label} ok op is_legacy bool {str(v).lower()}")
    elif op == "upgrade":
        try:
            target, upgraded = f.upgrade(arg, family)
            print(f"row {label} ok op upgrade upgraded {str(upgraded).lower()} id {target}")
        except ValueError as e:
            print(f"row {label} refused op upgrade error {e}")
