#!/usr/bin/env python3
"""exercises_qa.py — QA harness for auto-graded code exercises (spec v1.1).

Every hidden test battery must pass on the reference solution BEFORE the
package ships — tests that never ran are an unverified claim, exactly like a
CANON fact from memory. This is the exercise twin of lab_qa.py.

Authoring convention (see building-training-labs / the packaging skill):

    exercises/
      M02_collections.md            # statement: task, starter code, hints,
                                    #   collapsed solution (learner-facing)
      tests/M02_collections_tests.py
      solutions/M02_collections_solution.py   # workspace-side; NOT packaged
      requirements.txt

A tests file and its reference solution are stem-matched:
`tests/<stem>_tests.py` imports `from <stem>_solution import ...` — the
harness puts exercises/solutions/ on sys.path and runs pytest on the tests.

Usage:
  python3 scripts/exercises_qa.py [exercises-dir]        # default: exercises/
  python3 scripts/exercises_qa.py exercises --report out # receipt override

Exit 0 = all green. Writes verify/exercises.json (run_mode: "real" — the
tests actually executed), the receipt the Course Package's verify/ section
carries (docs/COURSE_PACKAGE_SPEC.md §8).
"""
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

RECEIPT = {"gate": "exercises_qa", "generated_at": None, "status": "pass",
           "run_mode": "real", "exercises": {}}


def main() -> int:
    root = Path(sys.argv[1] if len(sys.argv) > 1 and not sys.argv[1].startswith("--")
                else "exercises").resolve()
    report = Path("verify/exercises.json")
    if "--report" in sys.argv:
        report = Path(sys.argv[sys.argv.index("--report") + 1])

    if not root.is_dir():
        print(f"error: exercises dir not found: {root}", file=sys.stderr)
        return 2
    tests_dir = root / "tests"
    solutions_dir = root / "solutions"
    test_files = sorted(tests_dir.glob("*_tests.py")) if tests_dir.is_dir() else []
    if not test_files:
        print("no *_tests.py batteries found — nothing to verify")
        RECEIPT["status"] = "skipped"
        RECEIPT["note"] = "no exercises present"
        _write(report)
        return 0

    solutions_dir.mkdir(parents=True, exist_ok=True)
    sys.path.insert(0, str(solutions_dir))

    try:
        import pytest
    except ImportError:
        print("error: pytest not installed — run via `uv run --with pytest "
              "python3 scripts/exercises_qa.py`", file=sys.stderr)
        return 2

    ok = True
    for tf in test_files:
        stem = tf.name[: -len("_tests.py")]
        entry: dict = {"tests": str(tf.relative_to(root))}
        sol = solutions_dir / f"{stem}_solution.py"
        if not sol.exists():
            entry["status"] = "fail"
            entry["error"] = f"missing reference solution: solutions/{stem}_solution.py"
            RECEIPT["exercises"][stem] = entry
            print(f"  {stem}: FAIL — {entry['error']}")
            ok = False
            continue
        # run pytest in-process on ONE battery; a plugin crash cannot take the
        # harness down with it (exit code is the verdict, output the evidence)
        import io
        from contextlib import redirect_stdout
        buf = io.StringIO()
        with redirect_stdout(buf):
            rc = pytest.main(["-q", "--no-header", "-x", str(tf)])
        entry["status"] = "pass" if rc == 0 else "fail"
        if rc != 0:
            entry["output"] = buf.getvalue()[-2000:]
            ok = False
        RECEIPT["exercises"][stem] = entry
        print(f"  {stem}: {entry['status'].upper()}")

    _write(report)
    if ok:
        print(f"ALL GREEN — receipt: {report}")
        return 0
    print(f"FAIL: see {report}")
    return 1


def _write(report: Path) -> None:
    RECEIPT["generated_at"] = datetime.now(timezone.utc).isoformat(timespec="seconds")
    RECEIPT["status"] = RECEIPT["status"] if RECEIPT["status"] == "skipped" else \
        ("pass" if all(e.get("status") == "pass" for e in RECEIPT["exercises"].values())
         else "fail")
    report.parent.mkdir(parents=True, exist_ok=True)
    report.write_text(json.dumps(RECEIPT, indent=2, ensure_ascii=False) + "\n",
                      encoding="utf-8")
    print(f"receipt: {report} ({RECEIPT['status']})")


if __name__ == "__main__":
    sys.exit(main())
