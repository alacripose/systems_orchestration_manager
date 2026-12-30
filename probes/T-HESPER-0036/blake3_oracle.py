import importlib.util
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ORIG = HERE.parent / "orig" / "blake3_pure.py"
CASES = HERE.parent / "cases.txt"

spec = importlib.util.spec_from_file_location("blake3_pure_orig", ORIG)
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)


def hex_val(c):
    o = ord(c)
    if 48 <= o <= 57:
        return o - 48
    if 97 <= o <= 102:
        return o - 97 + 10
    if 65 <= o <= 70:
        return o - 65 + 10
    return None


def decode_hex(s):
    if len(s) % 2 != 0:
        return None, "odd hex length"
    out = bytearray()
    for i in range(0, len(s), 2):
        hi = hex_val(s[i])
        lo = hex_val(s[i + 1])
        if hi is None or lo is None:
            return None, "bad hex digit"
        out.append(hi * 16 + lo)
    return bytes(out), ""


def main():
    text = CASES.read_text(encoding="utf-8")
    out = []
    for line in text.splitlines():
        if not line:
            continue
        parts = line.split("|")
        label = parts[0]
        op = parts[1] if len(parts) > 1 else ""
        if op == "":
            out.append(f"row {label} refused op {op} code malformed-input detail missing field arg 1")
            continue
        if len(parts) <= 2:
            out.append(f"row {label} refused op {op} code malformed-input detail missing field arg 2")
            continue
        arg = parts[2]
        if op == "hex":
            data, detail = decode_hex(arg)
            if data is None:
                out.append(f"row {label} refused op {op} code malformed-input detail {detail}")
                continue
            d = mod.blake3(data)
            out.append(f"row {label} ok op hex bytes {len(data)} blake3 {d.hex()}")
        elif op == "text":
            d = mod.blake3(arg)
            out.append(f"row {label} ok op text bytes {len(arg.encode('utf-8'))} blake3 {d.hex()}")
        elif op == "int":
            try:
                mod.blake3(int(arg))
                out.append(f"row {label} ok op int blake3 unknown")
            except Exception:
                out.append(f"row {label} refused op int code not-bytes-or-text detail input is not bytes or text")
        else:
            out.append(f"row {label} refused op {op} code malformed-input detail unknown op {op}")
    sys.stdout.write("\n".join(out) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
