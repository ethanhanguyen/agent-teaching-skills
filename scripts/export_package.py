#!/usr/bin/env python3
"""export_package.py — assemble a Course Package (docs/COURSE_PACKAGE_SPEC.md)
from a completed training project.

Usage:
  python3 scripts/export_package.py <project-dir> [--no-bundle] [--keep-mp3]

Split of responsibilities:
  - YOU (or the packaging-training-package skill) author package/manifest.src.json
    — the semantic fields (course, concepts, modules, labs tiers, license).
  - THIS SCRIPT computes everything mechanical: asset collection, Opus
    transcode, sha256 asset index, package_id, bundle, size report.

If manifest.src.json is missing, a skeleton is generated from 00_MASTER_PLAN.md
CANON parsing and the script exits non-zero — fill it, then re-run.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import shutil
import subprocess
import sys
import tarfile
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent

SPEC_VERSION = "1.2"
OPUS_BITRATE = "32k"
AUDIO_EXTS = {".mp3", ".wav", ".m4a", ".flac"}

ROLE_RULES = [  # (path-prefix under assets/, role)
    ("assets/text/00_MASTER_PLAN.md", "text.masterplan"),  # legacy: not collected by default
    ("assets/text/01_SYLLABUS.md", "text.syllabus"),
    ("assets/text/chapters/", "text.chapter"),
    ("assets/text/quickref/", "text.quickref"),
    ("assets/text/practice/", "text.practice"),
    ("assets/exercises/tests/", "code.tests"),
    ("assets/exercises/", "code.exercise"),
    ("assets/figures/data/", "figure.data"),
    ("assets/figures/", "figure"),
    ("assets/slides/", "slides"),
    ("assets/audio/", "audio.lesson"),   # refined below (quiz/transcript/meta)
    ("assets/labs/src/", "lab.src"),
    ("assets/labs/", "lab"),
    ("assets/drills/", "drills.bank"),
]


def warn(msg: str) -> None:
    print(f"  warn: {msg}")


def sha256_file(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


# ---------------------------------------------------------------- MASTER_PLAN
def parse_master_plan(path: Path) -> dict:
    """Defensive parse of 00_MASTER_PLAN.md — CANON + diagnosis + build spec.
    Anything missing comes back empty; the manifest.src.json is authoritative."""
    out: dict = {"goal": None, "keystone": None, "glossary": [], "facts": [],
                 "stories": [], "modules": [], "diagnosis": {}, "build_spec": {}}
    if not path.exists():
        return out
    lines = path.read_text(encoding="utf-8").splitlines()
    section = None
    for raw in lines:
        line = raw.strip()
        if line.startswith("**Goal:**"):
            out["goal"] = line[len("**Goal:**"):].strip().strip("*").strip() or None
        if line.startswith("**Keystone:**"):
            out["keystone"] = line[len("**Keystone:**"):].strip() or None
        # CANON sub-sections come in two shapes: bold headers (**Glossary**) in
        # bullet-style plans and ###-numbered headers in table-style plans —
        # accept both, parse both (plan format drifted; canon projection must not).
        mh = re.match(r"^###\s*(?:\d+\.?\s*)?(.*)$", line)
        if mh:
            head = mh.group(1).lower()
            section = next((s for k, s in (("glossary", "glossary"),
                                           ("numbered facts", "facts"), ("facts", "facts"),
                                           ("story bank", "stories"), ("module ids", "modules"))
                            if k in head), None)
            continue
        m = re.match(r"\*\*(Keystone|Glossary|Numbers|Story bank|Modules)\b", line)
        if m:
            section = {"Keystone": "keystone", "Glossary": "glossary",
                       "Numbers": "facts", "Story bank": "stories",
                       "Modules": "modules"}[m.group(1)]
            continue
        if line.startswith("**Learner diagnosis"):
            section = "diagnosis"
            continue
        if line.startswith("**BUILD SPEC"):
            section = "build_spec"
            continue
        if line.startswith("#") or (line.startswith("**") and line.endswith("**")):
            if not line.startswith("**Learner"):
                section = None if not line.startswith("**") else section
            continue
        if section == "diagnosis" and line.startswith("- "):
            body = line[2:]
            key, _, val = body.partition(":")
            out["diagnosis"][key.strip()] = val.strip()
        elif section == "build_spec" and line.startswith("|") and not line.startswith("| Field"):
            cells = [c.strip() for c in line.strip("|").split("|")]
            if len(cells) >= 2 and cells[0] and cells[0] != "---":
                out["build_spec"][cells[0]] = cells[1]
        elif section == "glossary" and line.startswith("- "):
            body = line[2:]
            term, _, rest = body.partition(":")
            banned = []
            mb = re.search(r"\(banned:\s*([^)]+)\)", rest)
            if mb:
                banned = [b.strip() for b in mb.group(1).split(",") if b.strip()]
                rest = rest[:mb.start()].strip()
            if term.strip():
                out["glossary"].append({"term": term.strip(),
                                        "definition": rest.strip(" ;"),
                                        "banned": banned})
        elif section == "facts" and line.startswith("- "):
            m = re.match(r"([Ff]\d+):\s*(.+)", line[2:])
            if m:
                fid, rest = m.group(1).upper(), m.group(2)
                value, _, src = rest.partition("—")
                value, _, src2 = value.partition("-- source")
                src = src.strip() if src.strip() else (src2.strip() if src2 else None)
                ms = re.search(r"source:\s*(.+)$", rest)
                out["facts"].append({"id": fid, "value": value.strip(),
                                     "measures": None,
                                     "source": (ms.group(1).strip() if ms else src)})
        elif section == "stories" and line.startswith("- "):
            m = re.match(r"([Ss]\d+):\s*(.+)", line[2:])
            if m:
                sid, rest = m.group(1).upper(), m.group(2)
                parts = [p.strip() for p in rest.split("→")]
                out["stories"].append({"id": sid, "project": parts[0] if parts else rest,
                                       "numbers": parts[1] if len(parts) > 1 else None,
                                       "module": parts[2] if len(parts) > 2 else None})
        elif section == "modules" and line.startswith("- "):
            m = re.match(r"([Mm]\d+):\s*(.+)", line[2:])
            if m:
                out["modules"].append({"id": m.group(1).upper(), "scope": m.group(2).strip()})
        elif section and line.startswith("|"):
            # table-style CANON rows: | F01 | fact | provenance |, | term | banned |,
            # | story | module | numbers | status |, | M01 | day | title |
            cells = [c.strip() for c in line.strip("|").split("|")]
            if len(cells) < 2 or not cells[0] or set(cells[0]) <= set("-—: "):
                continue  # header/separator rows
            if cells[0].lower() in ("story", "fact", "id", "canonical term",
                                    "module", "field", "card", "term"):
                continue  # the table's header row, not data
            if section == "facts" and re.fullmatch(r"F\d+", cells[0], re.I):
                out["facts"].append({"id": cells[0].upper(),
                                     "value": cells[1] if len(cells) > 1 else "",
                                     "measures": None,
                                     "source": cells[2] if len(cells) > 2 else None})
            elif section == "glossary":
                banned_cell = re.sub(r"\([^)]*\)\s*$", "", cells[1] if len(cells) > 1 else "")
                banned = [b.strip().strip('"').strip()
                          for b in banned_cell.split(",") if b.strip()]
                out["glossary"].append({"term": cells[0], "definition": "",
                                        "banned": banned})
            elif section == "stories":
                msid = re.match(r"([Ss]\d+)\b", cells[0])
                sid = msid.group(1).upper() if msid else f"S{len(out['stories']) + 1:02d}"
                project = cells[0] if not msid else (cells[1] if len(cells) > 1 else "")
                numbers = cells[2] if len(cells) > 2 else None
                module = cells[1] if msid else (cells[1] if len(cells) > 1 and re.fullmatch(r"M\d+", cells[1]) else None)
                out["stories"].append({"id": sid, "project": project,
                                       "numbers": numbers, "module": module})
            elif section == "modules":
                if re.fullmatch(r"M\d+", cells[0]):
                    out["modules"].append({"id": cells[0],
                                           "scope": cells[2] if len(cells) > 2 else cells[1]})
    return out


# ---------------------------------------------------------------- collection
def collect(project: Path, include_masterplan: bool = False) -> dict[str, list[Path]]:
    """Project-relative file groups by layer convention."""
    g: dict[str, list[Path]] = {"masterplan": [], "syllabus": [], "chapters": [],
                                "quickref": [], "pdf": [], "figures": [], "figdata": [],
                                "figparams": [], "exercises": [], "exercisetests": [],
                                "slides": [], "audio": [], "transcripts": [],
                                "chaptermeta": [], "labs": [], "labsrc": [],
                                "drills": [], "practice": [], "verify": []}
    # v1.1 (ADR-027): the master plan is a creator-side source — the manifest
    # already carries its projections (diagnosis/build_spec/canon). Opt-in only.
    if include_masterplan and (project / "00_MASTER_PLAN.md").exists():
        g["masterplan"].append(project / "00_MASTER_PLAN.md")
    if (project / "01_SYLLABUS.md").exists():
        g["syllabus"].append(project / "01_SYLLABUS.md")
    if (project / "chapters").exists():
        g["chapters"] = sorted((project / "chapters").glob("*.md"))
    g["quickref"] = [p for p in sorted(project.glob("0[2-9]*.md")) if p.is_file()]
    # v1.1: text PDFs are platform-derived from rendered HTML — not collected.
    if (project / "figures").exists():
        svgs = sorted((project / "figures").glob("*.svg"))
        g["figures"] = svgs or sorted((project / "figures").glob("*.png"))
        if svgs:
            g["figures"] += sorted((project / "figures").glob("*.png"))  # png fallback rides along
        if (project / "figures" / "data").exists():
            g["figdata"] = sorted((project / "figures" / "data").iterdir())
        g["figparams"] = sorted((project / "figures").glob("*.params.json"))
    if (project / "slides" / "pdf").exists():
        g["slides"] = sorted((project / "slides" / "pdf").glob("*.pdf"))
    if (project / "exercises").exists():
        g["exercises"] = sorted((project / "exercises").glob("*.md"))
        if (project / "exercises" / "tests").exists():
            g["exercisetests"] = sorted((project / "exercises" / "tests").glob("*.py"))
    if (project / "audio").exists():
        # built audio lives in audio/mp3/ by convention (gitignored); wav/opus
        # from TTS tools (tts_quiz.py) are collected alongside mp3s — the
        # transcoder normalizes everything to Opus
        for ext in ("*.mp3", "*.wav", "*.opus"):
            g["audio"] += sorted((project / "audio" / "mp3").glob(ext))
        for p in sorted((project / "audio").rglob("*")):
            if p.suffix == ".json":
                stem = p.name
                if ".transcript." in stem:
                    g["transcripts"].append(p)
                elif ".chapters." in stem or stem.endswith(".timestamps.json"):
                    g["chaptermeta"].append(p)
    if (project / "notebooks").exists():
        g["labs"] = sorted((project / "notebooks").glob("*.ipynb"))
        if (project / "notebooks" / "src").exists():
            g["labsrc"] = sorted((project / "notebooks" / "src").glob("*.py"))
    if (project / "drills").exists():
        g["drills"] = sorted((project / "drills").glob("drill_bank.json"))
        # paper-first practice sheets (calc drills, mocks, case reviews) ride
        # along as read-only documents — the drill engine doesn't gamify them.
        # cheat_sheet.md is excluded: it IS the quickref (root 02_*.md)
        g["practice"] = sorted(p for p in (project / "drills").glob("*.md")
                               if p.name != "drill_bank.json"
                               and p.name != "cheat_sheet.md")
    for cand in ("verify/coherence.json", "coherence.json", "scripts/coherence.json"):
        if (project / cand).exists():
            g["verify"].append(project / cand)
    for cand in ("verify/lab_qa.json", "lab_qa.json"):
        if (project / cand).exists():
            g["verify"].append(project / cand)
    for cand in ("verify/exercises.json", "exercises_qa.json"):
        if (project / cand).exists():
            g["verify"].append(project / cand)
    for cand in ("verify/provenance.json", "provenance.json"):
        if (project / cand).exists():
            g["verify"].append(project / cand)
    prov_dir = project / "verify" / "provenance"
    if prov_dir.is_dir():
        g["verify"] += sorted(prov_dir.glob("*.md"))
    return g


def copy_into(pkg: Path, groups: dict[str, list[Path]], project: Path) -> None:
    dest_map = [("masterplan", "assets/text"), ("syllabus", "assets/text"),
                ("chapters", "assets/text/chapters"), ("quickref", "assets/text/quickref"),
                ("practice", "assets/text/practice"),
                ("figures", "assets/figures"),
                ("figdata", "assets/figures/data"), ("figparams", "assets/figures"),
                ("exercises", "assets/exercises"),
                ("exercisetests", "assets/exercises/tests"),
                ("slides", "assets/slides"),
                ("labs", "assets/labs"), ("labsrc", "assets/labs/src"),
                ("drills", "assets/drills"), ("verify", "verify")]
    for key, dst in dest_map:
        for p in groups.get(key, []):
            target = pkg / dst / p.name
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(p, target)
    _ = project


# workspace dir → package dir, longest prefix first (mirrors copy_into's
# dest map for the dirs a module ref can point at)
_SRC_PREFIXES = [
    ("slides/pdf/", "assets/slides/"),
    ("figures/data/", "assets/figures/data/"),
    ("figures/", "assets/figures/"),
    ("exercises/tests/", "assets/exercises/tests/"),
    ("exercises/", "assets/exercises/"),
    ("notebooks/src/", "assets/labs/src/"),
    ("notebooks/", "assets/labs/"),
    ("chapters/", "assets/text/chapters/"),
    ("audio/", "assets/audio/"),
]


def package_rel(ref: str, pkg: Path) -> str:
    """One module path ref: workspace-relative → package-relative (spec §3 —
    module `*` fields are asset-index references). manifest.src.json authors
    refs against the workspace layout (chapters/, notebooks/, …); the package
    relocates those dirs under assets/. Refs that already resolve inside the
    package pass through unchanged; a ref nothing resolves to comes back
    as-is and the validator's module-ref MUST check reports it."""
    ref = ref.strip()
    if not ref or (pkg / ref).is_file():
        return ref
    if "/" not in ref:
        # a bare filename — authors write figure/audio refs without the
        # workspace dir. Resolve against the packaged dirs it can mean.
        for d in ("assets/figures/", "assets/audio/"):
            if (pkg / d / ref).is_file():
                return d + ref
    for src, dst in _SRC_PREFIXES:
        if ref.startswith(src):
            cand = dst + ref[len(src):]
            if (pkg / cand).is_file():
                return cand
            if src == "audio/":
                # transcode renames mp3/wav → .opus — match by stem
                stem = Path(ref).stem
                for p in sorted((pkg / "assets/audio").glob("*")):
                    if p.is_file() and p.stem == stem:
                        return f"assets/audio/{p.name}"
    return ref


def normalize_module_refs(modules: list[dict], pkg: Path) -> None:
    """Rewrite every module path ref in place to its packaged location.
    Refs may be bare paths or ``{path: ...}`` objects (legacy authoring)."""
    def _fix(v):
        if isinstance(v, dict):
            return ({**v, "path": package_rel(str(v["path"]), pkg)}
                    if v.get("path") else v)
        return package_rel(str(v), pkg) if v else v

    for mod in modules:
        for key in ("chapter", "lab", "slides"):
            if mod.get(key):
                mod[key] = _fix(mod[key])
        for key in ("audio", "figures"):
            mod[key] = [_fix(r) for r in (mod.get(key) or [])]


def transcode_audio(pkg: Path, groups: dict[str, list[Path]], project: Path,
                    keep_mp3: bool) -> list[str]:
    """Copy/transcode audio into assets/audio. Returns notes for manifest.tool."""
    notes = []
    out_dir = pkg / "assets/audio"
    out_dir.mkdir(parents=True, exist_ok=True)
    have_ffmpeg = shutil.which("ffmpeg") is not None
    for p in groups["audio"]:
        stem = p.stem
        if p.suffix == ".opus":
            shutil.copy2(p, out_dir / p.name)
            continue
        if not have_ffmpeg:
            shutil.copy2(p, out_dir / p.name)
            notes.append(f"transcode skipped (no ffmpeg): {p.name} packaged as-is")
            continue
        target = out_dir / f"{stem}.opus"
        r = subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(p),
                            "-c:a", "libopus", "-b:a", OPUS_BITRATE, "-ac", "1",
                            str(target)], capture_output=True, text=True)
        if r.returncode != 0 or not target.exists():
            warn(f"transcode failed for {p.name}; packaging original")
            shutil.copy2(p, out_dir / p.name)
            notes.append(f"transcode failed: {p.name}")
        else:
            notes.append(f"transcoded: {p.name} -> {target.name} @{OPUS_BITRATE} mono")
    # transcripts + chapter metadata ride next to audio
    for p in groups["transcripts"] + groups["chaptermeta"]:
        shutil.copy2(p, out_dir / p.name)
    _ = keep_mp3, project
    return notes


# ---------------------------------------------------------------- manifest
def package_id_for(manifest: dict) -> str:
    """package_id = sha256 over the canonical manifest body (the full
    manifest minus the id itself, json.dumps sort_keys) — spec §2. Named
    function because it is a CROSS-REPO contract: the publishing platform
    re-derives exactly this (delegating to the vendored copy of this file)
    and rejects a package whose id does not match. Never inline the recipe —
    a second copy is how Track A and Track B silently diverge."""
    body = json.dumps({k: v for k, v in manifest.items() if k != "package_id"},
                      sort_keys=True)
    return "sha256:" + hashlib.sha256(body.encode()).hexdigest()


def role_for(rel: str) -> str:
    if rel.startswith("assets/audio/"):
        name = Path(rel).name
        if ".transcript." in name:
            return "transcript"
        if ".chapters." in name or ".timestamps." in name:
            return "audio.meta"
        if re.search(r"quiz|mix|recall", name, re.I):
            return "audio.quiz"
        return "audio.lesson"
    if Path(rel).name.endswith(".params.json"):
        return "figure.params"
    for prefix, role in ROLE_RULES:
        if rel.startswith(prefix):
            return role
    if rel.startswith("verify/"):
        return "verify"
    return "misc"


def module_of(rel: str, modules: list[dict]) -> str | None:
    m = re.match(r"[Mm](\d{2})", Path(rel).name)
    if m:
        mid = f"M{m.group(1)}"
        if any(x["id"] == mid for x in modules):
            return mid
    return None


_LAYER_ORDER = ("chapters", "labs", "figures", "slides", "audio", "drills")


def _build_spec_field(spec: dict | None) -> dict | None:
    """build_spec verbatim, except layers: the canonical form is the string
    'chapters ON, audio OFF, …' (spec §2; the authoring wizard's dict is
    serialized) — the platform validator's drift check regexes that string."""
    if not spec:
        return None
    spec = dict(spec)
    layers = spec.get("layers")
    if isinstance(layers, dict):
        def state(name: str) -> str:
            v = layers.get(name, name in ("chapters", "drills"))
            return "ON" if str(v).lower() in ("on", "true") else "OFF"
        spec["layers"] = ", ".join(f"{name} {state(name)}" for name in _LAYER_ORDER)
    return spec


def build_assets_index(pkg: Path, modules: list[dict],
                       project: Path | None = None) -> list[dict]:
    # spec v1.3: a figure whose stem has a source under the workspace's
    # figures/src/illustrations/ is an ILLUSTRATION (no-dataset graphic) —
    # the exporter stamps kind automatically; authors add nothing by hand.
    ill_stems: set[str] = set()
    if project is not None:
        src_ill = project / "figures" / "src" / "illustrations"
        if src_ill.is_dir():
            ill_stems = {p.stem for p in src_ill.iterdir() if p.is_file()}
    index = []
    for p in sorted(pkg.rglob("*")):
        if not p.is_file() or p.name == "manifest.json":
            continue
        rel = p.relative_to(pkg).as_posix()
        entry = {"path": rel, "sha256": sha256_file(p), "bytes": p.stat().st_size,
                 "role": role_for(rel), "module": module_of(rel, modules)}
        if entry["role"] == "figure" and Path(rel).stem in ill_stems:
            entry["kind"] = "illustration"
        index.append(entry)
    return index


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("project", type=Path)
    ap.add_argument("--no-bundle", action="store_true")
    ap.add_argument("--keep-mp3", action="store_true", help="(reserved) copy mp3s alongside opus")
    ap.add_argument("--include-masterplan", action="store_true",
                    help="v1.1: ship 00_MASTER_PLAN.md anyway (legacy warn-tier — "
                    "the manifest already carries its projections; sources stay home)")
    ap.add_argument("--force", action="store_true",
                    help="bundle even when validation reports errors (the "
                    "platform still rejects them at publish — this only "
                    "skips the local gate)")
    args = ap.parse_args()
    project = args.project.resolve()
    if not project.exists():
        print(f"error: project dir not found: {project}", file=sys.stderr)
        return 2

    parsed = parse_master_plan(project / "00_MASTER_PLAN.md")
    # manifest.src.json lives at the project ROOT (never inside package/ — that
    # dir is regenerated wholesale on every export).
    src_path = project / "manifest.src.json"
    if src_path.exists():
        src = json.loads(src_path.read_text(encoding="utf-8"))
    else:
        skeleton = {"course": {"id": None, "title": None,
                               "outcome_promise": parsed.get("goal"),
                               "keystone": parsed.get("keystone")},
                    "creator": {"name": None, "handle": None, "contact": None},
                    "license": None,
                    "concepts": [], "modules": [], "labs": [], "exercises": []}
        src_path.write_text(json.dumps(skeleton, indent=2) + "\n", encoding="utf-8")
        print("No manifest.src.json at project root — generated a skeleton from MASTER_PLAN.")
        print("Fill it (see skills/packaging-training-package), then re-run.")
        return 1

    missing = [k for k in ("id", "title") if not (src.get("course") or {}).get(k)]
    if missing or not src.get("license") or not (src.get("creator") or {}).get("name"):
        print("error: manifest.src.json incomplete — fill course.id/title, license, creator.name",
              file=sys.stderr)
        return 1

    pkg = project / "package"
    if pkg.exists():
        shutil.rmtree(pkg)
    (pkg / "assets").mkdir(parents=True)
    groups = collect(project, include_masterplan=args.include_masterplan)
    copy_into(pkg, groups, project)
    notes = transcode_audio(pkg, groups, project, args.keep_mp3)

    # labs need a flattened requirements.txt (tier-screening input) — written
    # whenever labs ship, empty-and-labeled for stdlib-only labs (an absent
    # file reads as "creator forgot it", not "no deps")
    pyproject = project / "pyproject.toml"
    if (pkg / "assets/labs").exists() and any((pkg / "assets/labs").glob("*.ipynb")):
        deps: list[str] = []
        if pyproject.exists():
            block = re.search(r"dependencies\s*=\s*\[([^\]]*)\]",
                              pyproject.read_text(encoding="utf-8"), re.S)
            if block:
                deps = [re.split(r"[<>=;~!\s]", q)[0].strip()
                        for q in re.findall(r'"([^"]*)"', block.group(1)) if q.strip()]
        body = "\n".join(deps) + "\n" if deps else "# stdlib-only labs — no third-party deps\n"
        (pkg / "assets/labs/requirements.txt").write_text(body, encoding="utf-8")

    # exercises need the same screening input; pytest rides along (client grader)
    if (pkg / "assets/exercises").exists():
        ex_deps = ["pytest"]
        if pyproject.exists():
            block = re.search(r"dependencies\s*=\s*\[([^\]]*)\]",
                              pyproject.read_text(encoding="utf-8"), re.S)
            if block:
                ex_deps += [re.split(r"[<>=;~!\s]", q)[0]
                            for q in re.findall(r'"([^"]*)"', block.group(1)) if q.strip()]
        (pkg / "assets/exercises/requirements.txt").write_text(
            "\n".join(dict.fromkeys(ex_deps)) + "\n", encoding="utf-8")

    course = dict(src["course"])
    # numeric fields arrive as JSON authoring values — coerce "1" → 1 (the
    # validator requires int; a string version exported verbatim would fail)
    course["version"] = int(course.get("version") or 1)
    pv = course.get("previous_version")
    if isinstance(pv, str) and pv.strip().isdigit():
        course["previous_version"] = int(pv)
    course.setdefault("language", "en")
    course["previous_version"] = course.get("previous_version")
    src_canon = src.get("canon") or {}
    canon = {
        "keystone": (src_canon.get("keystone") or src["course"].get("keystone")
                     or parsed.get("keystone")),
        "glossary": src_canon.get("glossary") or parsed.get("glossary", []),
        "facts": src_canon.get("facts") or parsed.get("facts", []),
        "stories": src_canon.get("stories") or parsed.get("stories", []),
    }
    modules = src.get("modules") or [{"id": m["id"], "title": m["scope"], "scope": m["scope"],
                                      "depth": None, "concepts": []} for m in parsed.get("modules", [])]
    if not modules:
        print("error: no modules — author modules[] in manifest.src.json", file=sys.stderr)
        return 1
    normalize_module_refs(modules, pkg)

    assets = build_assets_index(pkg, modules, project)

    # tool.skills: pin the exact skills revision from the project's skills.lock
    # when present — an unpinned build has unverifiable provenance (warn-tier)
    skills_ref = "unpinned"
    lock = project / "skills.lock"
    if lock.is_file():
        try:
            sha = json.loads(lock.read_text(encoding="utf-8")).get("skills_git_sha")
            if sha:
                skills_ref = f"agent-teaching-skills {sha}"
        except (json.JSONDecodeError, OSError) as e:
            warn(f"skills.lock unreadable ({e}) — tool.skills stays unpinned")

    manifest = {
        "spec_version": SPEC_VERSION,
        "created_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "creator": src["creator"],
        "license": src["license"],
        "course": course,
        "diagnosis": src.get("diagnosis") or parsed.get("diagnosis") or None,
        "build_spec": _build_spec_field(src.get("build_spec") or parsed.get("build_spec")),
        "canon": canon,
        "modules": modules,
        "concepts": src.get("concepts", []),
        "syllabus": next(({"path": a["path"], "sha256": a["sha256"]}
                          for a in assets if a["role"] == "text.syllabus"), None),
        "drills": next(({"path": a["path"], "sha256": a["sha256"]}
                        for a in assets if a["role"] == "drills.bank"), None),
        "labs": src.get("labs", []),
        "exercises": src.get("exercises", []),
        "practice": src.get("practice", []),
        "assets": assets,
        "verify": src.get("verify") or {},
        "tool": {"skills": skills_ref, "exporter": SPEC_VERSION,
                 "transcode": notes or ["none"]},
    }
    # optional requires block (spec §3) — authored in manifest.src.json,
    # passed through verbatim; it must ride inside the package_id body
    if src.get("requires"):
        manifest["requires"] = src["requires"]
    manifest["package_id"] = package_id_for(manifest)
    (pkg / "manifest.json").write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n",
                                       encoding="utf-8")

    # size report
    by_role: dict[str, int] = {}
    for a in assets:
        by_role[a["role"]] = by_role.get(a["role"], 0) + a["bytes"]
    total = sum(by_role.values())
    print(f"\nPackage: {pkg}")
    for role, size in sorted(by_role.items(), key=lambda kv: -kv[1]):
        print(f"  {role:<16} {size / 1e6:8.2f} MB")
    print(f"  {'TOTAL':<16} {total / 1e6:8.2f} MB  ({len(assets)} files)")

    # --- validate BEFORE shipping (the local gate; the platform runs the
    # same script at publish). Errors block the bundle unless --force.
    validator = HERE / "validate_package.py"
    v = subprocess.run([sys.executable, str(validator), str(pkg)],
                       capture_output=True, text=True)
    sys.stdout.write(v.stdout)
    if v.returncode not in (0, 1):
        print(f"error: validator itself failed (exit {v.returncode}) — "
              "see output above", file=sys.stderr)
        return 1
    if v.returncode == 1 and not args.force:
        print("error: package failed validation — fix the errors above, or "
              "re-run with --force to bundle anyway (the platform will "
              "still reject it at publish)", file=sys.stderr)
        return 1

    if not args.no_bundle:
        bundle = project / f"{course['id']}_v{course['version']}.tpkg.tar.gz"
        with tarfile.open(bundle, "w:gz") as tf:
            tf.add(pkg, arcname="package")
        print(f"Bundle:  {bundle}  ({bundle.stat().st_size / 1e6:.2f} MB)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
