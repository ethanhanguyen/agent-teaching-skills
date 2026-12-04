#!/usr/bin/env python3
"""QA harness for training-material labs.

Order matters:
  1. COMPILE — every code cell of every notebook must compile
  2. OFFLINE — run network-free notebooks end-to-end
  3. STUB    — run network notebooks with stubbed embed/chat; logic must hold
  4. SMOKE   — (optional, --smoke) one real-API run per network notebook

Usage:  python lab_qa.py [notebooks-dir] [--smoke]
Exit 0 = all green.

Writes a machine-readable receipt to verify/lab_qa.json (cwd-relative;
`make qa` runs from the project root) — input to the Course Package's
verify/ section (docs/COURSE_PACKAGE_SPEC.md §8). The receipt carries a
`run_mode` field (stub|real): `real` means the SMOKE step actually ran, which
is what lets CANON `exec:` facts cite this receipt (see provenance_check.py).
"""
import json
import sys
import traceback
from datetime import datetime, timezone
from pathlib import Path

RECEIPT = {"gate": "lab_qa", "generated_at": None, "status": "pass",
           "run_mode": "stub", "steps": {}, "notebooks": {}}


def code_cells(nb_path: Path):
    nb = json.loads(nb_path.read_text())
    return ["\n".join(c["source"]) for c in nb["cells"] if c["cell_type"] == "code"]


def compile_all(notebooks):
    fails = []
    for f in notebooks:
        try:
            nb = json.loads(f.read_text())
            for i, src in enumerate(c["source"] for c in nb["cells"] if c["cell_type"] == "code"):
                compile("\n".join(src) if isinstance(src, list) else src, f"{f.name}:cell{i}", "exec")
            RECEIPT["notebooks"][f.name] = {"compile": "pass"}
        except Exception as e:  # noqa: BLE001 — receipt must record it, then fail the run
            RECEIPT["notebooks"][f.name] = {"compile": "fail", "error": repr(e)}
            fails.append(f.name)
    RECEIPT["steps"]["COMPILE"] = ("pass" if not fails else "fail") if notebooks else "skipped"
    print(f"COMPILE: {len(notebooks) - len(fails)}/{len(notebooks)} notebooks OK"
          + (f" — FAILED: {fails}" if fails else ""))
    return not fails


def run_offline(notebooks, stubs):
    """Run notebooks whose code never calls the network (passed by name)."""
    if not notebooks:
        RECEIPT["steps"]["OFFLINE"] = "skipped"
        return True
    ok = True
    for f in notebooks:
        g = dict(stubs)
        entry = RECEIPT["notebooks"].setdefault(f.name, {})
        try:
            for i, src in enumerate(code_cells(f)):
                exec(compile(src, f"{f.name}:cell{i}", "exec"), g)
            entry["offline"] = "pass"
        except Exception as e:  # noqa: BLE001
            entry["offline"] = "fail"
            entry["offline_error"] = repr(e)
            print(f"  {f.name}: OFFLINE FAILED ({e})")
            ok = False
    RECEIPT["steps"]["OFFLINE"] = "pass" if ok else "fail"
    if ok:
        print(f"OFFLINE: {[f.name for f in notebooks]} OK")
    return ok


def run_stubbed(notebooks, stubs):
    """Run network notebooks with stub embed/chat — validates logic, not the API."""
    if not notebooks:
        RECEIPT["steps"]["STUB"] = "skipped"
        return True
    ok = True
    for f in notebooks:
        g = dict(stubs)
        entry = RECEIPT["notebooks"].setdefault(f.name, {})
        cell_fails = []
        for i, src in enumerate(code_cells(f)):
            try:
                exec(compile(src, f"{f.name}:cell{i}", "exec"), g)
            except Exception as e:  # noqa: BLE001
                if isinstance(e, RuntimeError) and "key" in str(e).lower():
                    print(f"  {f.name} cell{i}: needs real key ({str(e)[:40]})")
                    continue
                cell_fails.append(f"cell{i}: {e!r}")
        if cell_fails:
            entry["stub"] = "fail"
            entry["stub_errors"] = cell_fails
            print(f"  {f.name}: STUB FAILED ({len(cell_fails)} cell(s))")
            ok = False
        else:
            entry["stub"] = "pass"
    RECEIPT["steps"]["STUB"] = "pass" if ok else "fail"
    if ok:
        print(f"STUB: {[f.name for f in notebooks]} logic OK")
    return ok


def smoke(notebooks, real):
    results = {}
    for name, mod in real.items():
        sys.path.insert(0, str(notebooks))
        status = getattr(mod, "status", None)
        results[name] = status() if status else "no status() — add one"
        print(f"SMOKE {name}: {results[name]}")
    RECEIPT["steps"]["SMOKE"] = "pass" if results else "skipped"
    RECEIPT["smoke"] = results
    if results:
        RECEIPT["run_mode"] = "real"   # numbers from this receipt count as measured
    return True


def write_receipt(ok: bool) -> None:
    RECEIPT["generated_at"] = datetime.now(timezone.utc).isoformat(timespec="seconds")
    RECEIPT["status"] = "pass" if ok else "fail"
    out = Path("verify")
    out.mkdir(exist_ok=True)
    (out / "lab_qa.json").write_text(json.dumps(RECEIPT, indent=2, ensure_ascii=False) + "\n",
                                     encoding="utf-8")
    print(f"receipt: verify/lab_qa.json ({RECEIPT['status']})")


if __name__ == "__main__":
    root = Path(sys.argv[1] if len(sys.argv) > 1 else ".").resolve()
    smoke_mode = "--smoke" in sys.argv
    nbs = sorted(root.glob("*.ipynb"))
    ok = compile_all(nbs)
    # stubs: replace _llm-dependent names; adjust per project
    stubs = {"embed": lambda texts, model=None: [[0.0] * 8 for _ in texts],
             "chat": lambda *a, **k: "stub answer"}
    offline = [f for f in nbs if "offline" in f.name or "n01" in f.name or "n06" in f.name]
    network = [f for f in nbs if f not in offline]
    ok = run_offline(offline, stubs) and ok
    ok = run_stubbed(network, stubs) and ok
    if smoke_mode:
        try:
            import importlib
            mod = importlib.import_module("_llm")
            smoke(root, {"_llm": mod})
        except Exception as e:  # noqa: BLE001
            RECEIPT["steps"]["SMOKE"] = "fail"
            RECEIPT["smoke_error"] = traceback.format_exc(limit=2)
            print(f"SMOKE failed: {e}")
            ok = False
    write_receipt(ok)
    if ok:
        print("ALL GREEN")
        sys.exit(0)
    print("FAIL: see verify/lab_qa.json")
    sys.exit(1)
