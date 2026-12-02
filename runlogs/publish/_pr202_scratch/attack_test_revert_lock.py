"""Revert ONLY the lock (nullcontext instead of _PROCESS_LOCK + _exclusive) and rerun the PR's test."""
import contextlib
import importlib.util
import pathlib
import shutil
import sys
import threading

WT = pathlib.Path(r"F:\Documents\systems_orchestration_manager\runlogs\publish\popit-shell-worktree")
SRC = WT / "tools" / "cua_devkit" / "ledger.py"
SCRATCH = pathlib.Path(r"F:\Documents\systems_orchestration_manager\runlogs\publish\_pr202_scratch")

text = SRC.read_text(encoding="utf-8")
patched = text.replace("        with _PROCESS_LOCK, _exclusive(lock_path):\n",
                       "        with contextlib.nullcontext():  # UNFIXED: locks reverted\n")
assert patched != text
out = SCRATCH / "ledger_unfixed.py"
out.write_text(patched, encoding="utf-8")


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
            Ledger(root).record("act", code=f"concurrent-{i}")
        except BaseException as error:
            errors.append(repr(error))

    threads = [threading.Thread(target=write, args=(i,)) for i in range(writers)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    chain = Ledger(root).chain()
    return errors, chain


unfixed = load(out, "ledger_unfixed")
fixed = load(SRC, "ledger_fixed")
print("unfixed entry point uses nullcontext:", "nullcontext" in out.read_text(encoding="utf-8"))
for label, module in (("UNFIXED (lock reverted)", unfixed), ("FIXED (this PR)", fixed)):
    fails = 0
    samples = []
    trials = 40
    for i in range(trials):
        errs, chain = trial(module.Ledger, SCRATCH / f"rv_{label[:3]}_{i}")
        ok = (not errs) and chain["rows"] == 8 and chain["broken_links"] == []
        if not ok:
            fails += 1
            if len(samples) < 3:
                samples.append((errs[:1], chain["rows"], len(chain["broken_links"])))
    print(f"{label}: {fails}/{trials} trials failed the test's assertions")
    for s in samples:
        print(f"    errors={s[0]} rows={s[1]} broken_links={s[2]}")
