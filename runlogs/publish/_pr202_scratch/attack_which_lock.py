"""Prove which lock actually does the excluding, and whether a big row can be read torn."""
import importlib.util
import pathlib
import shutil
import sys
import threading
import time

WT = pathlib.Path(r"F:\Documents\systems_orchestration_manager\runlogs\publish\popit-shell-worktree")
SRC = WT / "tools" / "cua_devkit" / "ledger.py"
S = pathlib.Path(r"F:\Documents\systems_orchestration_manager\runlogs\publish\_pr202_scratch")
text = SRC.read_text(encoding="utf-8")


def load(body: str, name: str):
    path = S / f"{name}.py"
    path.write_text(body, encoding="utf-8")
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


nullproc = ("with _PROCESS_LOCK, _exclusive(lock_path):",
            "with contextlib.nullcontext(), _exclusive(lock_path):")
nullexcl = ("with _PROCESS_LOCK, _exclusive(lock_path):",
            "_null = _PROCESS_LOCK\n        with _PROCESS_LOCK, contextlib.nullcontext():")

print("=== which lock excludes two THREADS of one process? ===")
for label, (old, new) in (
        ("both locks (as shipped)", (None, None)),
        ("_PROCESS_LOCK only (file lock removed)", nullexcl),
        ("file lock only (_PROCESS_LOCK removed)", nullproc)):
    body = text if old is None else text.replace(old, new)
    assert body
    module = load(body, "cov_" + label.split()[0].replace("_", ""))
    Ledger = module.Ledger
    root = S / ("cov_" + label.split()[0])
    shutil.rmtree(root, ignore_errors=True)
    root.mkdir(parents=True)
    writers, ok = 8, 0
    errs = []
    for trial in range(10):
        r = root / f"t{trial}"
        shutil.rmtree(r, ignore_errors=True)
        r.mkdir(parents=True)
        b = threading.Barrier(writers)
        seen = []

        def w(i):
            try:
                b.wait()
                Ledger(r).record("act", code=f"c{i}")
            except BaseException as error:
                seen.append(repr(error))

        ts = [threading.Thread(target=w, args=(i,)) for i in range(writers)]
        for t in ts:
            t.start()
        for t in ts:
            t.join()
        chain = Ledger(r).chain()
        if not seen and chain["rows"] == writers and not chain["broken_links"]:
            ok += 1
        elif len(errs) < 2:
            errs.append((seen[:1], chain["rows"], len(chain["broken_links"])))
    print(f"  {label:42s} {ok}/10 trials held   {errs[:2]}")
