"""Build an 'unfixed' ledger.py (the lock removed) and run the PR's own acceptance test against it.

If `test_two_concurrent_writers_do_not_fork` still passes on the unfixed code, it is not a test.
"""
import importlib.util
import pathlib
import re
import sys
import threading

WT = pathlib.Path(r"F:\Documents\systems_orchestration_manager\runlogs\publish\popit-shell-worktree")
SRC = WT / "tools" / "cua_devkit" / "ledger.py"
SCRATCH = pathlib.Path(r"F:\Documents\systems_orchestration_manager\runlogs\publish\_pr202_scratch")


def build_unfixed() -> pathlib.Path:
    text = SRC.read_text(encoding="utf-8")
    # The pre-fix body: read the tail, then append. No locks at all.
    original = text
    text = text.replace(
        "        with _PROCESS_LOCK, _exclusive(lock_path):\n",
        "        if True:  # UNFIXED: no lock\n")
    text = text.replace("        lock_path = self.path.with_suffix(self.path.suffix + \".lock\")",
                        "        pass  # UNFIXED: no lock file")
    text = text.replace('        lock_path.parent.mkdir(parents=True, exist_ok=True)',
                        '        pass')
    assert text != original, "the replacement did not apply"
    out = SCRATCH / "ledger_unfixed.py"
    out.write_text(text, encoding="utf-8")
    return out


def load(path: pathlib.Path, name: str):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


def run_trial(module, root: pathlib.Path) -> dict:
    import shutil
    shutil.rmtree(root, ignore_errors=True)
    root.mkdir(parents=True)
    Ledger = module.Ledger
    writers = 8
    barrier = threading.Barrier(writers)
    errors = []

    def write(index):
        try:
            barrier.wait()
            Ledger(root).record("act", code=f"concurrent-{index}")
        except BaseException as error:
            errors.append(error)

    threads = [threading.Thread(target=write, args=(i,)) for i in range(writers)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    chain = Ledger(root).chain()
    return {"errors": errors, "rows": chain["rows"], "broken": len(chain["broken_links"]),
            "state": chain["state"]}


if __name__ == "__main__":
    unfixed_path = build_unfixed()
    unfixed = load(unfixed_path, "ledger_unfixed")
    fixed = load(SRC, "ledger_fixed")
    print("unfixed module has _exclusive?", hasattr(unfixed, "_exclusive"))

    for label, module in (("UNFIXED", unfixed), ("FIXED", fixed)):
        fails = 0
        trials = 30
        samples = []
        for i in range(trials):
            result = run_trial(module, SCRATCH / f"trial_{label}_{i}")
            ok = (not result["errors"]) and result["rows"] == 8 and result["broken"] == 0
            if not ok:
                fails += 1
                if len(samples) < 3:
                    samples.append(result)
        print(f"{label}: {fails}/{trials} trials FAILED the test's own assertions")
        for s in samples:
            print(f"   rows={s['rows']} broken_links={s['broken']} errors={s['errors'][:1]}")
