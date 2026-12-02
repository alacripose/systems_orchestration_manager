"""Does the thread test cover `_exclusive`? Does anything cover the process lock?

Variant A: keep _PROCESS_LOCK, make _exclusive a no-op  -> does the 8-thread test still pass?
Variant B: keep _exclusive, drop _PROCESS_LOCK          -> does the 8-thread test still pass?
"""
import importlib.util
import pathlib
import shutil
import sys
import threading

WT = pathlib.Path(r"F:\Documents\systems_orchestration_manager\runlogs\publish\popit-shell-worktree")
SRC = WT / "tools" / "cua_devkit" / "ledger.py"
SCRATCH = pathlib.Path(r"F:\Documents\systems_orchestration_manager\runlogs\publish\_pr202_scratch")
text = SRC.read_text(encoding="utf-8")

variants = {
    "A: _exclusive disabled, _PROCESS_LOCK kept": (
        "with _PROCESS_LOCK, _exclusive(lock_path):",
        "with _PROCESS_LOCK, _exclusive_disabled(lock_path):"),
    "B: _PROCESS_LOCK disabled, _exclusive kept": (
        "with _PROCESS_LOCK, _exclusive(lock_path):",
        "with _nullprocess(), _exclusive(lock_path):"),
}
shim = (
    "\n\nimport contextlib as _cl\n"
    "_exclusive_disabled = _cl.nullcontext\n"
    "_nullprocess = _cl.nullcontext\n"
)


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


def trial(Ledger, root, writers=8):
    shutil.rmtree(root, ignore_errors=True)
    root.mkdir(parents=True)
    barrier = threading.Barrier(writers)
    errors = []

    def write(i):
        try:
            barrier.wait()
            Ledger(root).record("act", code=f"c{i}")
        except BaseException as error:
            errors.append(repr(error))

    threads = [threading.Thread(target=write, args=(i,)) for i in range(writers)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    chain = Ledger(root).chain()
    return errors, chain


for label, (old, new) in variants.items():
    body = text.replace(old, new)
    assert body != text, label
    if "A:" in label:
        body = body.replace("def _exclusive(lock,", "def _exclusive(lock,")
    body = body.replace("_PROCESS_LOCK = threading.Lock()",
                        "_PROCESS_LOCK = threading.Lock()\nimport contextlib as _cl\n"
                        "if False:\n    pass\n" + shim, 1)
    path = SCRATCH / ("variant_" + ("A" if "A:" in label else "B") + ".py")
    path.write_text(body, encoding="utf-8")
    module = load(path, "variant_" + ("A" if "A:" in label else "B"))
    fails, samples = 0, []
    for i in range(25):
        errs, chain = trial(module.Ledger, SCRATCH / f"v{label[0]}_{i}")
        if errs or chain["rows"] != 8 or chain["broken_links"]:
            fails += 1
            if len(samples) < 2:
                samples.append((errs[:1], chain["rows"], len(chain["broken_links"])))
    print(f"{label}: {fails}/25 failed  {samples[:2]}")
