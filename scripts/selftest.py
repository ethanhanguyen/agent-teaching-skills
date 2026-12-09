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


def make_project(root: Path, *, broken: bool = False,
                 strict_bad: bool = False,
                 chapter_ref: str | None = None) -> Path:
    """A minimal but spec-valid project (one module, one chapter, syllabus,
    typed drill bank)."""
    (root / "chapters").mkdir(parents=True)
    (root / "chapters" / "01_intro.md").write_text(
        "# Intro\n\nA short chapter body.\n", encoding="utf-8")
    (root / "01_SYLLABUS.md").write_text(
        "# Syllabus\n\n- Day 1: Intro\n", encoding="utf-8")
    (root / "drills").mkdir(parents=True)
    if strict_bad:
        # publish-profile violations: an untyped item (validator only warns)
        # and an item id outside the D-<MODULE>-<NNN> contract
        items = [{"id": "item-1", "module": "M01", "concept": "c01.1",
                  "question": "No type, bad id",
                  "answer": {"thesis": "x"}, "time_budget_s": 90}]
    else:
        items = [{"id": "D-M01-001", "module": "M01", "concept": "c01.1",
                  "type": "free_recall",
                  "question": "Reconstruct the core mechanism of intro.",
                  "answer": {"thesis": "x", "caveat": "y"},
                  "time_budget_s": 90, "rubric": ["thesis-first"]}]
    (root / "drills" / "drill_bank.json").write_text(
        json.dumps({"course_id": "selftest-course", "version": 1,
                    "items": items}, indent=2),
        encoding="utf-8")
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
    if chapter_ref:
        # authored workspace-relative, like the skills wizard writes it —
        # the exporter must normalize it to the packaged location
        modules[0]["chapter"] = chapter_ref
    (root / "manifest.src.json").write_text(json.dumps(src, indent=2),
                                            encoding="utf-8")
    return root


def run_export(project: Path, *extra: str) -> subprocess.CompletedProcess:
    return subprocess.run([sys.executable, str(EXPORT), str(project), *extra],
                          capture_output=True, text=True)


def run_revision(prev: Path, new: Path) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, str(HERE / "revision_check.py"), str(prev), str(new)],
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

        # 4. publish pre-flight: golden package passes strictly
        pre = subprocess.run(
            [sys.executable, str(HERE / "publish_preflight.py"), str(golden)],
            capture_output=True, text=True)
        if pre.returncode != 0:
            failures.append(f"publish pre-flight rejected the golden "
                            f"package:\n{pre.stdout or pre.stderr}")

        # 5. publish pre-flight: untyped item + bad item id fail with fix hints
        strict = make_project(tmp / "strict_bad", strict_bad=True)
        run_export(strict)
        pre = subprocess.run(
            [sys.executable, str(HERE / "publish_preflight.py"), str(strict)],
            capture_output=True, text=True)
        out = pre.stdout + pre.stderr
        if pre.returncode == 0:
            failures.append("publish pre-flight passed an untyped/bad-id "
                            "drill bank — the strict gate did not bite")
        for needle in ("missing `type`", "id is not D-<MODULE>-<NNN>"):
            if needle not in out:
                failures.append(f"publish pre-flight output lacks fix hint "
                                f"{needle!r}")

        # 6. publish pre-flight: no package yet → actionable error, not a crash
        bare = make_project(tmp / "bare", broken=False)
        pre = subprocess.run(
            [sys.executable, str(HERE / "publish_preflight.py"), str(bare)],
            capture_output=True, text=True)
        if pre.returncode == 0 or "make package" not in (pre.stdout + pre.stderr):
            failures.append("publish pre-flight without a package did not "
                            "fail with the export hint")

        # 7. revision_check: a legal revision (bump + lineage + append) passes
        prev_manifest = golden / "package" / "manifest.json"
        revised = make_project(tmp / "revised", broken=False)
        src = json.loads((revised / "manifest.src.json").read_text())
        src["course"]["version"] = 2
        src["course"]["previous_version"] = 1
        src["concepts"].append({"id": "c01.2", "title": "intro, applied",
                                "module": "M01", "depth": "framework"})
        src["modules"][0]["concepts"].append("c01.2")
        (revised / "manifest.src.json").write_text(json.dumps(src, indent=2),
                                                   encoding="utf-8")
        rc = run_revision(prev_manifest, revised)
        if rc.returncode != 0:
            failures.append(f"revision_check rejected a legal revision:\n"
                            f"{rc.stdout or rc.stderr}")

        # 8. revision_check: concept rename + missing bump fail, with reasons
        badrev = make_project(tmp / "badrev", broken=False)
        src = json.loads((badrev / "manifest.src.json").read_text())
        src["concepts"][0]["id"] = "c01.9"
        src["modules"][0]["concepts"] = ["c01.9"]
        (badrev / "manifest.src.json").write_text(json.dumps(src, indent=2),
                                                  encoding="utf-8")
        rc = run_revision(prev_manifest, badrev)
        out = rc.stdout + rc.stderr
        if rc.returncode == 0:
            failures.append("revision_check passed a concept rename without "
                            "a version bump — the id-stability gate did not bite")
        for needle in ("orphans learner history", "did not increase"):
            if needle not in out:
                failures.append(f"revision_check output lacks the reason "
                                f"{needle!r}")

        # 9. scaffold profile: personal default + publish stamp + Makefile
        #    routing (DEST stamp, PDF-exports row follows the destination)
        scaf = HERE / "scaffold.sh"
        for dest, expect_dest, expect_pdf in (
                (None, "personal", "on (default"),
                ("publish", "publish", "off — the platform derives")):
            proj = tmp / f"scaf_{dest or 'default'}"
            cmd = ["bash", str(scaf), str(proj), "Scaf Test"]
            if dest:
                cmd += ["--dest", dest, "--approvals", "design-gate"]
            r = subprocess.run(cmd, capture_output=True, text=True)
            if r.returncode != 0:
                failures.append(f"scaffold ({dest or 'default'}) failed: "
                                f"{r.stderr or r.stdout}")
                continue
            plan = (proj / "00_MASTER_PLAN.md").read_text()
            mk = (proj / "Makefile").read_text()
            if f"| Destination | {expect_dest} |" not in plan:
                failures.append(f"scaffold ({dest or 'default'}): "
                                "Destination row wrong")
            if f"DEST ?= {expect_dest}" not in mk:
                failures.append(f"scaffold ({dest or 'default'}): Makefile "
                                "DEST stamp wrong")
            if expect_pdf not in plan:
                failures.append(f"scaffold ({dest or 'default'}): PDF exports "
                                "row does not follow the destination")
            if dest and "| Approvals | design-gate |" not in plan:
                failures.append("scaffold (publish): Approvals row wrong")

        # 10. module.chapter authored workspace-relative is normalized to the
        #     packaged path in the shipped manifest (spec §3 asset-index ref)
        chaptered = make_project(tmp / "chaptered", chapter_ref="chapters/01_intro.md")
        r = run_export(chaptered)
        if r.returncode != 0:
            failures.append(f"chaptered export failed: {r.stderr or r.stdout}")
        else:
            mm = json.loads((chaptered / "package" / "manifest.json").read_text())
            got = (mm["modules"][0] or {}).get("chapter")
            if got != "assets/text/chapters/01_intro.md":
                failures.append(f"module.chapter not normalized: {got!r}")

        # 11. a module ref nothing resolves to is a validation error, not a
        #     silent dead link — the export gate refuses the bundle
        stale = make_project(tmp / "stale", chapter_ref="chapters/nope.md")
        r = run_export(stale)
        if r.returncode == 0 and bundle_name(stale).is_file():
            failures.append("stale module.chapter ref bundled anyway — the "
                            "validator's module-ref gate did not bite")
        if "not in asset index" not in (r.stdout + r.stderr):
            failures.append("stale module.chapter ref not reported against "
                            "the asset index")

        # 12. a bare figure filename (no dir) resolves into assets/figures/
        (golden / "figures").mkdir(exist_ok=True)
        (golden / "figures" / "extra.svg").write_text("<svg/>")
        src = json.loads((golden / "manifest.src.json").read_text())
        src["modules"][0]["figures"] = ["extra.svg"]
        (golden / "manifest.src.json").write_text(json.dumps(src, indent=2))
        r = run_export(golden)
        if r.returncode != 0:
            failures.append(f"bare-figure export failed: {r.stderr or r.stdout}")
        else:
            mm = json.loads((golden / "package" / "manifest.json").read_text())
            got = mm["modules"][0]["figures"]
            if got != ["assets/figures/extra.svg"]:
                failures.append(f"bare figure ref not resolved: {got!r}")

        # 13. spec v1.2 figure data contract: valid params ↔ data validates
        #     green (exporter emits spec_version 1.2; validator knows it)
        def add_fig(project: Path, stem: str, csv_text: str, params: dict | None) -> None:
            fdir = project / "figures"
            (fdir / "data").mkdir(parents=True, exist_ok=True)
            (fdir / f"{stem}.svg").write_text("<svg/>", encoding="utf-8")
            (fdir / "data" / f"{stem}.csv").write_text(csv_text, encoding="utf-8")
            if params is not None:
                (fdir / f"{stem}.params.json").write_text(json.dumps(params),
                                                          encoding="utf-8")

        def validate_pkg(project: Path) -> subprocess.CompletedProcess:
            return subprocess.run(
                [sys.executable, str(VALIDATE), str(project / "package")],
                capture_output=True, text=True)

        okfig = make_project(tmp / "okfig", broken=False)
        add_fig(okfig, "curve", "chunk_size,recall\n64,0.12\n512,0.98\n",
                {"params": [{"name": "chunk size", "column": "chunk_size",
                             "min": 64, "max": 512, "step": 64, "default": 128}],
                 "note": "drag"})
        r = run_export(okfig)
        if r.returncode != 0:
            failures.append(f"okfig export failed: {r.stderr or r.stdout}")
        else:
            v = validate_pkg(okfig)
            if v.returncode != 0:
                failures.append(f"valid figure.params rejected:\n{v.stdout}")

        # 14. a knob addressed at a column the data file lacks → INVALID,
        #     naming both the column and the data file (no silent dead knob)
        badcol = make_project(tmp / "badcol", broken=False)
        add_fig(badcol, "curve", "chunk_size,recall\n64,0.1\n",
                {"params": [{"name": "k", "column": "token_budget",
                             "min": 1, "max": 2, "step": 1, "default": 1}]})
        run_export(badcol)
        v = validate_pkg(badcol)
        out = v.stdout + v.stderr
        if v.returncode == 0 or "token_budget" not in out or "not in" not in out:
            failures.append("params knob pointing at a missing column did "
                            "not fail validation with a named fix")

        # 15. bad knob range (default outside [min, max]) → INVALID
        badrng = make_project(tmp / "badrng", broken=False)
        add_fig(badrng, "curve", "chunk_size,recall\n64,0.1\n",
                {"params": [{"name": "k", "column": "chunk_size",
                             "min": 64, "max": 512, "step": 64,
                             "default": 999}]})
        run_export(badrng)
        v = validate_pkg(badrng)
        if v.returncode == 0 or "default 999 outside" not in (v.stdout + v.stderr):
            failures.append("out-of-range knob default did not fail validation")

        # 16. SHOULD-tier: figure without a data companion warns (not fails);
        #     non-CSV figure.data warns; legacy-style package still valid
        nodata = make_project(tmp / "nodata", broken=False)
        (nodata / "figures" / "data").mkdir(parents=True)
        (nodata / "figures" / "lonely.svg").write_text("<svg/>",
                                                       encoding="utf-8")
        (nodata / "figures" / "data" / "legacy.json").write_text("{}",
                                                                 encoding="utf-8")
        r = run_export(nodata)
        if r.returncode != 0:
            failures.append(f"nodata export failed: {r.stderr or r.stdout}")
        else:
            v = validate_pkg(nodata)
            out = v.stdout + v.stderr
            if v.returncode != 0:
                failures.append(f"missing data companion must warn, not "
                                f"reject:\n{v.stdout}")
            for needle in ("without a data companion", "is not CSV"):
                if needle not in out:
                    failures.append(f"figure-data warn missing {needle!r}:\n{out}")

        # 17. spec v1.3: an illustration (source in figures/src/illustrations/,
        #     no data companion) exports with kind=illustration and does NOT
        #     trip the data-companion warning; a plain data-lacking figure in
        #     the same package still warns (default kind=data is unchanged).
        illus = make_project(tmp / "illus", broken=False)
        (illus / "figures" / "src" / "illustrations").mkdir(parents=True)
        (illus / "figures" / "src" / "illustrations" /
         "m01_arch.excalidraw").write_text("{}", encoding="utf-8")
        (illus / "figures" / "m01_arch.svg").write_text("<svg/>",
                                                        encoding="utf-8")
        (illus / "figures" / "lonely.svg").write_text("<svg/>",
                                                      encoding="utf-8")
        r = run_export(illus)
        if r.returncode != 0:
            failures.append(f"illus export failed: {r.stderr or r.stdout}")
        else:
            mm = json.loads((illus / "package" / "manifest.json").read_text())
            kinds = {a["path"]: a.get("kind")
                     for a in mm["assets"] if a.get("role") == "figure"}
            if kinds.get("assets/figures/m01_arch.svg") != "illustration":
                failures.append(f"illustration kind not stamped: {kinds!r}")
            if kinds.get("assets/figures/lonely.svg") not in (None, "data"):
                failures.append(f"data figure misclassified: {kinds!r}")
            v = validate_pkg(illus)
            out = v.stdout + v.stderr
            if v.returncode != 0:
                failures.append(f"illus validate failed:\n{v.stdout}")
            if "without a data companion" not in out:
                failures.append("data-companion warning lost — v1.3 "
                                "illustration exemption broke the data rule")
            if "m01_arch" in out:
                failures.append("illustration flagged for a missing data "
                                "companion it must not have (spec v1.3)")
            # unknown kind degrades to data (warn), never errors
            mm = json.loads((illus / "package" / "manifest.json").read_text())
            for a in mm["assets"]:
                if a["path"] == "assets/figures/lonely.svg":
                    a["kind"] = "sketchy"
            (illus / "package" / "manifest.json").write_text(
                json.dumps(mm, indent=2, sort_keys=True))
            v = validate_pkg(illus)
            out = v.stdout + v.stderr
            if v.returncode != 0:
                failures.append("unknown kind must warn, not reject:\n"
                                f"{v.stdout}")
            if "unknown kind" not in out:
                failures.append("unknown figure.kind not reported")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)

    if failures:
        for f in failures:
            print(f"FAIL: {f}", file=sys.stderr)
        return 1
    print("selftest OK — golden bundles green; invalid refuses without "
          "--force; --force bundles loudly; publish pre-flight strict "
          "and hinted; revisions id-stable; module refs normalized and "
          "gated; scaffold profile sane; figure.params ↔ figure.data "
          "contract enforced (spec v1.2); figure.kind illustration "
          "exempt from the data companion, stamped by the exporter "
          "(spec v1.3)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
