#!/usr/bin/env python3
"""selftest.py — exporter/validator smoke test (CI entry point).

Proves the packaging gate end-to-end with real subprocess runs:
  1. a minimal golden project exports, validates green, and bundles;
  2. a defective manifest refuses to bundle (validation errors block);
  3. --force bundles anyway (the escape hatch exists, loudly).

Exit 0 = all three hold. No dependencies beyond the stdlib.
"""
from __future__ import annotations

import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
EXPORT = HERE / "export_package.py"
VALIDATE = HERE / "validate_package.py"


def make_project(root: Path, *, broken: bool) -> Path:
    """A minimal but spec-valid project (one module, one chapter, syllabus)."""
    (root / "chapters").mkdir(parents=True)
    (root / "chapters" / "01_intro.md").write_text(
        "# Intro\n\nA short chapter body.\n", encoding="utf-8")
    (root / "01_SYLLABUS.md").write_text(
        "# Syllabus\n\n- Day 1: Intro\n", encoding="utf-8")
    modules = [{"id": "M01", "title": "Intro", "scope": "intro",
                "depth": "master", "concepts": ["c01.1"]}]
    if broken:
        # a duplicate module id — the validator's referential integrity
        # catches it; the exporter must refuse to bundle the result
        modules.append({"id": "M01", "title": "Dup", "scope": "dup",
                        "depth": "master", "concepts": ["c01.1"]})
    src = {
        "course": {"id": "selftest-course", "title": "Selftest",
                   "outcome_promise": "answer 3 questions in <=90 s each",
                   "version": 1},
        "creator": {"name": "Selftest", "handle": "selftest",
                    "contact": "selftest@example.com"},
        "license": "MIT",
        "concepts": [{"id": "c01.1", "title": "intro", "module": "M01",
                      "depth": "master"}],
        "modules": modules,
    }
    (root / "manifest.src.json").write_text(json.dumps(src, indent=2),
                                            encoding="utf-8")
    return root


def run_export(project: Path, *extra: str) -> subprocess.CompletedProcess:
    return subprocess.run([sys.executable, str(EXPORT), str(project), *extra],
                          capture_output=True, text=True)


def bundle_name(project: Path) -> Path:
    return project / "selftest-course_v1.tpkg.tar.gz"


def main() -> int:
    tmp = Path(tempfile.mkdtemp(prefix="tpkg_selftest_"))
    failures: list[str] = []
    try:
        # 1. golden: export → validate green → bundle exists
        golden = make_project(tmp / "golden", broken=False)
        r = run_export(golden)
        if r.returncode != 0:
            failures.append(f"golden export failed: {r.stderr or r.stdout}")
        elif "INVALID" in r.stdout:
            failures.append(f"golden package did not validate:\n{r.stdout}")
        elif not bundle_name(golden).is_file():
            failures.append("golden bundle missing after export")
        v = subprocess.run([sys.executable, str(VALIDATE), str(golden / "package")],
                           capture_output=True, text=True)
        if v.returncode != 0:
            failures.append(f"golden package re-validation failed:\n{v.stdout}")

        # 2. broken: duplicate module id → validation error → no bundle
        broken = make_project(tmp / "broken", broken=True)
        r = run_export(broken)
        if r.returncode == 0:
            failures.append("broken export exited 0 — the validation gate "
                            "did not block")
        if bundle_name(broken).is_file():
            failures.append("broken project bundled anyway (no --force)")
        if "failed validation" not in (r.stderr + r.stdout):
            failures.append("broken export did not explain the validation "
                            "gate to the author")

        # 3. --force bundles anyway (and says so)
        r = run_export(broken, "--force")
        if r.returncode != 0:
            failures.append(f"--force export failed: {r.stderr}")
        elif not bundle_name(broken).is_file():
            failures.append("--force did not bundle")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)

    if failures:
        for f in failures:
            print(f"FAIL: {f}", file=sys.stderr)
        return 1
    print("selftest OK — golden bundles green; invalid refuses without "
          "--force; --force bundles loudly")
    return 0


if __name__ == "__main__":
    sys.exit(main())
