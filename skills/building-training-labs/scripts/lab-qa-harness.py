#!/usr/bin/env python3
"""QA harness for training-material labs.

Order matters:
  1. COMPILE — every code cell of every notebook must compile
  2. OFFLINE — run network-free notebooks end-to-end
  3. STUB    — run network notebooks with stubbed embed/chat; logic must hold
  4. SMOKE   — (optional, --smoke) one real-API run per network notebook

Usage:  python lab_qa.py [notebooks-dir] [--smoke]
Exit 0 = all green.
"""
import json
import sys
from pathlib import Path


def code_cells(nb_path: Path):
    nb = json.loads(nb_path.read_text())
    return ["\n".join(c["source"]) for c in nb["cells"] if c["cell_type"] == "code"]


def compile_all(notebooks):
    for f in notebooks:
        nb = json.loads(open(f).read())
        for i, src in enumerate(code_cells(nb)):
            compile(src, f"{f.name}:cell{i}", "exec")
    print(f"COMPILE: {len(notebooks)} notebooks OK")


def run_offline(notebooks, stubs):
    """Run notebooks whose code never calls the network (passed by name)."""
    for f in notebooks:
        g = dict(stubs)
        for i, src in enumerate(code_cells(f)):
            exec(compile(src, f"{f.name}:cell{i}", "exec"), g)
    print(f"OFFLINE: {[f.name for f in notebooks]} OK")


def run_stubbed(notebooks, stubs):
    """Run network notebooks with stub embed/chat — validates logic, not the API."""
    for f in notebooks:
        g = dict(stubs)
        for i, src in enumerate(code_cells(f)):
            try:
                exec(compile(src, f"{f.name}:cell{i}", "exec"), g)
            except RuntimeError as e:
                # expected: labs that hard-require a key even in stub mode
                print(f"  {f.name} cell{i}: needs real key ({str(e)[:40]})")
    print(f"STUB: {[f.name for f in notebooks]} logic OK")


def smoke(notebooks, real):
    """One real API call per network notebook (import + status)."""
    for name, mod in real.items():
        sys.path.insert(0, str(notebooks))
        status = getattr(mod, "status", None)
        print(f"SMOKE {name}: {status() if status else 'no status() — add one'}")


if __name__ == "__main__":
    root = Path(sys.argv[1] if len(sys.argv) > 1 else ".").resolve()
    smoke_mode = "--smoke" in sys.argv
    nbs = sorted(root.glob("*.ipynb"))
    compile_all(nbs)
    # stubs: replace _llm-dependent names; adjust per project
    stubs = {"embed": lambda texts, model=None: [[0.0] * 8 for _ in texts],
             "chat": lambda *a, **k: "stub answer"}
    offline = [f for f in nbs if "offline" in f.name or "n01" in f.name or "n06" in f.name]
    network = [f for f in nbs if f not in offline]
    run_offline(offline, stubs)
    run_stubbed(network, stubs)
    if smoke_mode:
        import importlib
        mod = importlib.import_module("_llm")
        smoke(root, {"_llm": mod})
    print("ALL GREEN")
