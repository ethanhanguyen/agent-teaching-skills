#!/usr/bin/env python3
"""validate_package.py — check a Course Package against docs/COURSE_PACKAGE_SPEC.md.

Usage:
  python3 scripts/validate_package.py <package-dir | .tpkg.tar.gz>

Exit 0 = valid, 1 = invalid (errors), 2 = usage/IO error.
Errors block publishing; warnings publish unbadged or degraded.
"""
from __future__ import annotations

import csv
import hashlib
import json
import re
import sys
import tarfile
import tempfile
from pathlib import Path

SPEC_MAJOR = 1
KNOWN_MAX_MINOR = 2  # highest minor this validator's vocabulary knows
                     # (v1.2: figure.params ↔ figure.data cross-check)
ROLES = {"text.masterplan", "text.syllabus", "text.chapter", "text.quickref",
         "text.practice",
         "pdf", "figure", "figure.params", "figure.data", "slides",
         "audio.lesson", "audio.quiz", "transcript", "audio.meta",
         "lab", "lab.src", "code.exercise", "code.tests",
         "drills.bank", "verify", "misc"}
# v1.1 (ADR-027 material-role criteria): legacy warn-tier roles — valid for
# backward compatibility, but they carry no learner muscle / drift by design.
LEGACY_ROLES = {"text.masterplan": "creator-side source — sources stay home "
                "(the workspace/sources export is the A→B round trip)",
                "slides": "creator rehearsal artifact — consumers render "
                "drills natively from the drill bank",
                "pdf": "platform-derived from rendered HTML — text PDFs are "
                "no longer a package role"}
DRILL_TYPES = {"free_recall", "mechanism_why", "scenario", "contrast", "trap",
               "number_meaning", "code_review", "sketch"}
ATTACHMENT_KINDS = {"code", "sketch", "figure_ref"}
BANNED_DRILL_HINTS = re.compile(r"^\s*(yes/no|true/false|multiple choice)\b", re.I)
CLIENT_ALLOWLIST = {"numpy", "matplotlib"}
# exercises: pytest grades in-browser (pure Python, micropip-installable)
EXERCISE_CLIENT_ALLOWLIST = CLIENT_ALLOWLIST | {"pytest"}
SLUG_RE = re.compile(r"^[a-z0-9][a-z0-9-]{1,63}$")

errors: list[str] = []
warns: list[str] = []


def err(msg: str) -> None:
    errors.append(msg)


def warn(msg: str) -> None:
    warns.append(msg)


def sha256_file(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def load(pkg_root: Path) -> tuple[Path, dict]:
    if pkg_root.is_file() and pkg_root.suffixes[-2:] == [".tpkg", ".tar"] or \
       (pkg_root.is_file() and pkg_root.name.endswith(".tpkg.tar.gz")):
        tmp = Path(tempfile.mkdtemp(prefix="tpkg_"))
        with tarfile.open(pkg_root) as tf:
            tf.extractall(tmp, filter="data")
        pkg_root = tmp / "package"
    manifest_path = pkg_root / "manifest.json"
    if not manifest_path.exists():
        err(f"missing {manifest_path}")
        return pkg_root, {}
    return pkg_root, json.loads(manifest_path.read_text(encoding="utf-8"))


def validate(pkg_root: Path, m: dict) -> None:
    # --- spec_version gate (spec §0): major.minor — any minor of the same
    # major is accepted (minors are additive); unknown newer vocabulary
    # degrades gracefully; a major bump is the only coordinated event.
    ver = m.get("spec_version")
    if not isinstance(ver, str) or not re.fullmatch(r"\d+\.\d+", ver or ""):
        err(f"unsupported spec_version: {ver!r}")
        return
    major, minor = (int(p) for p in ver.split("."))
    if major != SPEC_MAJOR:
        err(f"unsupported spec_version: {ver!r} — this consumer accepts "
            f"major {SPEC_MAJOR}; a major bump is a coordinated consumer "
            "upgrade, not a package defect")
        return
    if minor > KNOWN_MAX_MINOR:
        warn(f"spec_version {ver} is newer than this consumer's vocabulary "
             f"(knows {SPEC_MAJOR}.{KNOWN_MAX_MINOR}) — unknown roles/types "
             "degrade gracefully (spec §0)")

    # --- optional requires block (spec §3): the creator declares what a
    # consumer needs to light up every surface; consumers lacking a
    # capability degrade that surface with an honest note (ADR-012 logic).
    req = m.get("requires")
    if isinstance(req, dict):
        rspec = req.get("spec")
        if isinstance(rspec, str) and re.fullmatch(r"\d+\.\d+", rspec):
            rmaj, rmin = (int(p) for p in rspec.split("."))
            if rmaj != SPEC_MAJOR:
                err(f"requires.spec {rspec!r} — this consumer accepts major "
                    f"{SPEC_MAJOR}; a major bump is a coordinated upgrade")
            elif rmin > KNOWN_MAX_MINOR:
                warn(f"requires.spec {rspec} is newer than this consumer's "
                     "vocabulary — unimplemented capabilities degrade "
                     "gracefully (spec §0)")

    # --- course identity
    course = m.get("course") or {}
    cid = course.get("id") or ""
    if not SLUG_RE.match(cid):
        err(f"course.id not a slug: {cid!r}")
    if not course.get("title"):
        err("course.title missing")
    if not (course.get("outcome_promise") or "").strip():
        err("course.outcome_promise missing — it is the course page's contract")
    if not (course.get("keystone") or (m.get("canon") or {}).get("keystone") or "").strip():
        warn("keystone sentence missing")
    if not isinstance(course.get("version"), int) or course.get("version", 0) < 1:
        err("course.version must be a positive integer")
    if not (m.get("license") or "").strip():
        err("license missing")
    creator = m.get("creator") or {}
    if not creator.get("name"):
        warn("creator.name missing")
    if not (creator.get("contact") or creator.get("handle")):
        warn("creator.handle/contact missing — course page will lack attribution")

    # --- asset index integrity
    assets = m.get("assets") or []
    if not assets:
        err("asset index empty")
        return
    indexed: dict[str, dict] = {}
    for a in assets:
        rel = a.get("path", "")
        p = pkg_root / rel
        if rel in indexed:
            err(f"duplicate asset entry: {rel}")
            continue
        indexed[rel] = a
        if not p.is_file():
            err(f"asset missing on disk: {rel}")
            continue
        actual = sha256_file(p)
        if a.get("sha256") != actual:
            err(f"hash mismatch: {rel}")
        if a.get("bytes") != p.stat().st_size:
            err(f"size mismatch: {rel}")
        if a.get("role") not in ROLES:
            # open-world (spec §0): unknown vocabulary degrades, integrity
            # does not — the asset is indexed + hash-verified like any other
            warn(f"unknown role {a.get('role')!r} for {rel} — stored and "
                 "served as raw content; consumers that know the role will "
                 "light it up")
        elif a.get("role") in LEGACY_ROLES:
            warn(f"legacy role {a.get('role')!r} for {rel} — "
                 f"{LEGACY_ROLES[a.get('role')]}")

    for sub in ("assets", "verify"):
        base = pkg_root / sub
        if not base.exists():
            continue
        for p in base.rglob("*"):
            if p.is_file():
                rel = p.relative_to(pkg_root).as_posix()
                if rel not in indexed:
                    err(f"unindexed file in package: {rel}")

    # --- modules & concepts
    modules = m.get("modules") or []
    concepts = m.get("concepts") or []
    mod_ids = [x.get("id") for x in modules]
    if len(modules) < 1:
        err("no modules")
    if len(set(mod_ids)) != len(mod_ids):
        err("duplicate module ids")
    con_ids = [c.get("id") for c in concepts]
    if len(set(con_ids)) != len(con_ids):
        err("duplicate concept ids")
    if not concepts:
        warn("no concepts[] — mastery ledger will have nothing to key on")
    for x in modules:
        if not x.get("id") or not x.get("title"):
            err(f"module missing id/title: {x}")
        refs = x.get("concepts") or []
        if not refs and not concepts:
            pass  # concepts absent entirely already warned
        elif not refs:
            warn(f"module {x.get('id')} has no concepts")
        for c in refs:
            if c not in con_ids:
                err(f"module {x.get('id')} references unknown concept {c!r}")
    for c in concepts:
        if c.get("module") not in mod_ids:
            err(f"concept {c.get('id')} references unknown module {c.get('module')!r}")
        if c.get("depth") not in ("master", "framework", "skim", None):
            err(f"concept {c.get('id')} bad depth {c.get('depth')!r}")

    # --- module path refs (spec §3: asset-index references)
    # A ref that isn't in the index means the consumer renders nothing for
    # that slot — e.g. chapters authored workspace-relative and never
    # normalized. The index is already hash-verified on disk, so membership
    # implies the file exists with the right bytes. Refs may be bare paths
    # or {path: ...} objects (legacy authoring); a missing inner path is the
    # ref's own defect and still fails membership.
    def _ref_path(v: object) -> str | None:
        if isinstance(v, dict):
            v = v.get("path")
        return str(v) if v else None

    for x in modules:
        mid = x.get("id")
        refs: list[tuple[str, str]] = []
        for key in ("chapter", "lab", "slides"):
            ref = _ref_path(x.get(key))
            if ref:
                refs.append((key, ref))
        for key in ("audio", "figures"):
            for v in x.get(key) or []:
                ref = _ref_path(v)
                if ref:
                    refs.append((key, ref))
        for key, ref in refs:
            if ref not in indexed:
                err(f"module {mid} {key} ref not in asset index: {ref!r}")

    # --- syllabus / drills / canon
    syl = m.get("syllabus") or {}
    if not syl.get("path"):
        warn("syllabus not indexed")
    elif syl["path"] not in indexed:
        err(f"syllabus path not in asset index: {syl['path']}")
    canon = m.get("canon") or {}
    fact_ids = {f.get("id") for f in canon.get("facts") or []}
    if not (canon.get("glossary") or []):
        warn("canon.glossary empty — coach grounding will be weaker")
    for f in canon.get("facts") or []:
        if not f.get("id") or not f.get("value"):
            err(f"canon fact incomplete: {f}")

    # --- drill bank
    drills = m.get("drills") or {}
    if not drills.get("path"):
        warn("no drill bank — package publishes without its strongest hook")
    elif drills["path"] not in indexed:
        err(f"drill bank path not in asset index: {drills['path']}")
    else:
        try:
            bank = json.loads((pkg_root / drills["path"]).read_text(encoding="utf-8"))
            items = bank.get("items") or []
            if not items:
                warn("drill bank has zero items")
            n = 0
            for it in items:
                n += 1
                tag = f"drill {it.get('id', n)}"
                if it.get("module") not in mod_ids:
                    err(f"{tag}: unknown module {it.get('module')!r}")
                if it.get("concept") and concepts and it.get("concept") not in con_ids:
                    err(f"{tag}: unknown concept {it.get('concept')!r}")
                if it.get("type") not in DRILL_TYPES:
                    warn(f"{tag}: unknown drill type {it.get('type')!r} — "
                         "served as a generic recall card (open-world)")
                if not (it.get("question") or "").strip():
                    err(f"{tag}: empty question")
                ans = it.get("answer") or {}
                if not (ans.get("thesis") or "").strip():
                    err(f"{tag}: empty answer thesis")
                num = (ans.get("number") or "").strip() if isinstance(ans.get("number"), str) else ans.get("number")
                if isinstance(num, str) and re.fullmatch(r"F\d+", num) and fact_ids \
                        and num not in fact_ids:
                    warn(f"{tag}: answer.number cites {num} which is not in "
                         "canon.facts — the provenanced number dangles")
                if not isinstance(it.get("time_budget_s"), (int, float)) or it.get("time_budget_s", 0) <= 0:
                    err(f"{tag}: time_budget_s must be > 0")
                if BANNED_DRILL_HINTS.match(it.get("question") or ""):
                    err(f"{tag}: recognition-style question banned")
                att = it.get("attachment")
                if att is not None:
                    if not isinstance(att, dict):
                        warn(f"{tag}: attachment is not an object — ignored "
                             "(open-world)")
                    elif att.get("kind") not in ATTACHMENT_KINDS:
                        warn(f"{tag}: unknown attachment kind "
                             f"{att.get('kind')!r} — served raw (open-world)")
                    else:
                        apath = att.get("path")
                        if apath:
                            if apath not in indexed:
                                err(f"{tag}: attachment path not in asset index: {apath!r}")
                            else:
                                arole = indexed[apath].get("role")
                                if arole not in ROLES:
                                    warn(f"{tag}: attachment path {apath!r} "
                                         f"has unknown role {arole!r} — the "
                                         "kind→role contract cannot be "
                                         "verified (open-world)")
                                else:
                                    ok_role = ({"figure_ref": ("figure", "figure.data"),
                                                "code": ("code.exercise",),
                                                "sketch": ("figure",)}.get(att["kind"]) or ())
                                    if arole not in ok_role:
                                        err(f"{tag}: attachment kind {att['kind']!r} "
                                            f"needs role in {ok_role}, got {arole!r}")
                        elif att.get("kind") in ("code", "sketch") and not (att.get("note") or "").strip():
                            err(f"{tag}: {att['kind']} attachment needs a path "
                                "or a note (inline content pointer)")
                if it.get("type") == "code_review" and not att:
                    err(f"{tag}: code_review drill requires an attachment "
                        "(the flawed snippet)")
                if it.get("type") == "sketch" and not att:
                    err(f"{tag}: sketch drill requires an attachment "
                        "(the seeded/blank canvas pointer)")
            if n != (drills.get("count") if drills.get("count") is not None else n):
                err(f"drills.count mismatch: manifest says {drills.get('count')}, bank has {n}")
        except json.JSONDecodeError as e:
            err(f"drill bank not valid JSON: {e}")

    # --- labs
    for lab in m.get("labs") or []:
        tier = lab.get("tier")
        if tier not in ("client", "sandbox"):
            err(f"lab {lab.get('notebook')}: bad tier {tier!r}")
        deps = lab.get("deps") or []
        if tier == "client":
            offenders = [d for d in deps if d not in CLIENT_ALLOWLIST]
            if offenders:
                err(f"lab {lab.get('notebook')}: client tier with deps outside allowlist: {offenders}")
        req = pkg_root / "assets/labs/requirements.txt"
        if lab and not req.exists():
            warn("labs present but assets/labs/requirements.txt missing")

    # --- code exercises (spec v1.1, ADR-027)
    for ex in m.get("exercises") or []:
        tag = f"exercise {ex.get('statement', '?')}"
        if ex.get("module") not in mod_ids:
            err(f"{tag}: unknown module {ex.get('module')!r}")
        if ex.get("concept") and concepts and ex.get("concept") not in con_ids:
            err(f"{tag}: unknown concept {ex.get('concept')!r}")
        stmt = ex.get("statement")
        if not stmt:
            err(f"{tag}: missing statement path")
        elif stmt not in indexed:
            err(f"{tag}: statement path not in asset index: {stmt!r}")
        else:
            srole = indexed[stmt].get("role")
            if srole not in ROLES:
                warn(f"{tag}: statement {stmt!r} has unknown role {srole!r} "
                     "— expected code.exercise (open-world)")
            elif srole != "code.exercise":
                err(f"{tag}: statement {stmt!r} must carry role code.exercise")
        tests = ex.get("tests")
        if not tests:
            err(f"{tag}: missing tests path")
        elif tests not in indexed:
            err(f"{tag}: tests path not in asset index: {tests!r}")
        else:
            trole = indexed[tests].get("role")
            if trole not in ROLES:
                warn(f"{tag}: tests {tests!r} has unknown role {trole!r} "
                     "— expected code.tests (open-world)")
            elif trole != "code.tests":
                err(f"{tag}: tests {tests!r} must carry role code.tests")
        tier = ex.get("tier")
        if tier not in ("client", "sandbox"):
            err(f"{tag}: bad tier {tier!r}")
        elif tier == "client":
            offenders = [d for d in (ex.get("deps") or []) if d not in EXERCISE_CLIENT_ALLOWLIST]
            if offenders:
                err(f"{tag}: client tier with deps outside allowlist: {offenders}")
    if m.get("exercises") and not any(
            a.get("role") == "verify" and "exercises" in a.get("path", "") for a in assets):
        warn("exercises present but no verify/exercises.json receipt — "
             "tests that never ran are an unverified claim; package ships unbadged")

    # --- audio
    transcripts = {Path(a["path"]).name.split(".")[0] for a in assets
                   if a.get("role") == "transcript"}
    audio_stems = {Path(a["path"]).name.rsplit(".", 1)[0] for a in assets
                   if a.get("role") in ("audio.lesson", "audio.quiz")}
    for stem in sorted(audio_stems - transcripts):
        warn(f"audio '{stem}' has no transcript — searchable/accessible audio needs one")
    # audio.quiz with no module assignment is COURSE-LEVEL by design (the
    # learner surface derives quiz tracks from it) — only an unreferenced
    # narrated lesson is drift: it ships bytes no consumer can reach
    module_audio = {p for x in modules for p in (x.get("audio") or [])}
    for a in assets:
        if a.get("role") == "audio.lesson" and a["path"] not in module_audio:
            warn(f"audio.lesson {a['path']!r} is not referenced by any "
                 "modules[].audio — it ships but no module page plays it")

    # --- practice sheets (spec v1.1 draft, additive in 1.0)
    for p in m.get("practice") or []:
        rel = p.get("path")
        if not rel:
            err(f"practice entry missing path: {p}")
        elif rel not in indexed:
            err(f"practice path not in asset index: {rel}")
        else:
            prole = indexed[rel].get("role")
            if prole not in ROLES:
                warn(f"practice {rel!r} has unknown role {prole!r} — "
                     "expected text.practice (open-world)")
            elif prole != "text.practice":
                err(f"practice {rel!r} must carry role text.practice")
        if not p.get("title"):
            err(f"practice entry missing title: {p}")

    # --- figure.params ↔ figure.data cross-check (spec v1.2)
    # A knob addressed at a column the data file doesn't carry is a broken
    # interactive figure: the consumer's explorer would fail loudly at serve
    # time. The contract is mechanical now — every `column` must exist in the
    # data CSV's header and the range arithmetic must be sane. (spec v1.1
    # said "the validator won't check semantics — check by hand"; that ends.)
    def _asset_stem(path: str) -> str:
        return Path(path).stem

    params_assets = sorted(a["path"] for a in assets
                           if a.get("role") == "figure.params")
    fig_paths = sorted(a["path"] for a in assets if a.get("role") == "figure")
    # spec v1.3: figure.kind (data | illustration; absent/unknown = data).
    # illustrations are no-dataset graphics (annotated schematics, analogies)
    # whose provenance is the workspace-side generating source — the
    # figure.data/figure.params rules don't apply to them.
    fig_kind_by_path: dict[str, str] = {}
    for a in assets:
        if a.get("role") != "figure":
            continue
        kind = a.get("kind", "data")
        if kind not in ("data", "illustration"):
            warn(f"figure {a['path']!r} carries unknown kind {kind!r} — "
                 "spec v1.3 vocabulary is data | illustration (absent = "
                 "data); treated as data for the data-companion rule")
            kind = "data"
        fig_kind_by_path[a["path"]] = kind
    data_paths = sorted(a["path"] for a in assets if a.get("role") == "figure.data")
    data_stems: dict[str, list[str]] = {}
    for dp in data_paths:
        data_stems.setdefault(_asset_stem(dp), []).append(dp)
    fig_stems: dict[str, list[str]] = {}
    for fp in fig_paths:
        fig_stems.setdefault(_asset_stem(fp), []).append(fp)
    for dp in data_paths:
        if not dp.endswith(".csv"):
            warn(f"figure.data {dp!r} is not CSV — spec v1.2 pins the data "
                 "contract to CSV with a header row; consumers may not "
                 "parse it for re-rendering")
    for rel in params_assets:
        stem = Path(rel).name
        if stem.endswith(".params.json"):
            stem = stem[: -len(".params.json")]
        tag = f"figure.params {rel!r}"
        if not fig_stems.get(stem):
            warn(f"{tag}: no sibling figure asset with stem {stem!r} — the "
                 "knobs reference nothing the consumer can render")
        matches = data_stems.get(stem) or []
        if not matches:
            warn(f"{tag}: no figure.data companion with stem {stem!r} — the "
                 "explorer has nothing to re-render (spec v1.2: figures "
                 "ship with their generating data)")
            continue
        data_rel = matches[0]
        if len(matches) > 1:
            warn(f"{tag}: {len(matches)} figure.data assets share stem "
                 f"{stem!r} — using {data_rel!r}; rename to disambiguate")
        try:
            pj = json.loads((pkg_root / rel).read_text(encoding="utf-8"))
        except json.JSONDecodeError as e:
            err(f"{tag} not valid JSON: {e}")
            continue
        knobs = pj.get("params") or []
        if not knobs:
            warn(f"{tag}: declares zero params — nothing for the learner to drag")
        try:
            with (pkg_root / data_rel).open(newline="", encoding="utf-8") as f:
                header = next(csv.reader(f), [])
        except (OSError, csv.Error, UnicodeDecodeError) as e:
            err(f"figure.data {data_rel!r} unreadable as CSV: {e}")
            continue
        if not header:
            err(f"figure.data {data_rel!r}: empty header — the knobs have "
                "no columns to address")
        for k in knobs:
            if not isinstance(k, dict):
                err(f"{tag}: params entry is not an object: {k!r}")
                continue
            ktag = f"{tag} knob {k.get('name') or k.get('column') or '?'}"
            col = k.get("column")
            if not col:
                err(f"{ktag}: missing column")
                continue
            if header and col not in header:
                err(f"{ktag}: column {col!r} not in {data_rel} header "
                    f"{header} — the explorer would fail at serve time; "
                    "fix the knob or the data file")
            lo, hi = k.get("min"), k.get("max")
            step, dflt = k.get("step"), k.get("default")
            nums = (lo, hi, step, dflt)
            if not all(isinstance(v, (int, float)) and not isinstance(v, bool)
                       for v in nums):
                err(f"{ktag}: min/max/step/default must all be numbers, "
                    f"got {nums!r}")
                continue
            if lo >= hi:
                err(f"{ktag}: min {lo} must be < max {hi}")
            if step <= 0:
                err(f"{ktag}: step must be > 0, got {step}")
            if not lo <= dflt <= hi:
                err(f"{ktag}: default {dflt} outside [{lo}, {hi}]")
    for fp in fig_paths:
        if fig_kind_by_path.get(fp, "data") == "illustration":
            continue  # spec v1.3: illustrations have no data companion by design
        if not data_stems.get(_asset_stem(fp)):
            warn(f"figure {fp!r} ships without a data companion (spec §3 "
                 "SHOULD: SVG + generating data alongside) — it renders but "
                 "cannot be re-derived or knob-driven")

    # --- build_spec layer claims vs shipped assets (drift detector)
    # build_spec is copied from the MASTER_PLAN verbatim; nothing upstream
    # reconciles it against what actually shipped. A claim with no backing
    # assets misleads every consumer (support matrices, contract cards).
    _LAYER_ROLE = {
        "chapters": "text.chapter",
        "labs": "lab",
        "exercises": "code.exercise",
        "figures": "figure",
        "quickref": "text.quickref",
        "drills": "drills.bank",
        "slides": "slides",
        "narrated-lesson audio": "audio.lesson",
        "quiz-loop audio": "audio.quiz",
        "practice sheets": "text.practice",
    }
    roles_present = {a.get("role") for a in assets}
    layers = (m.get("build_spec") or {}).get("layers") or ""
    if isinstance(layers, dict):
        warn("build_spec.layers is a dict — canonical form is the string "
             "'chapters ON, audio OFF, …' (the exporter normalizes)")
        layers = ", ".join(f"{k} {str(v).upper()}" for k, v in layers.items())
    for layer, state in re.findall(r"([a-z][a-z -]*?)\s+(ON|OFF)\b",
                                   layers, re.IGNORECASE):
        layer = layer.strip().lower()
        role = _LAYER_ROLE.get(layer)
        if role is None:
            continue
        claimed_on = state.upper() == "ON"
        shipped = role in roles_present
        if claimed_on and not shipped:
            warn(f"build_spec claims {layer} ON but the package ships no "
                 f"{role} assets — consumers will degrade or misreport")
        elif not claimed_on and shipped:
            warn(f"build_spec claims {layer} OFF but {role} assets are shipped")

    # --- verify receipts
    ver = m.get("verify") or {}
    if not (ver.get("coherence") or {}).get("path") and \
       not any(a.get("role") == "verify" and "coherence" in a.get("path", "") for a in assets):
        warn("no coherence receipt — publish will be unbadged")
    if not any(a.get("role") == "verify" for a in assets):
        warn("no verify receipts in package")

    # --- package_id sanity
    if not (m.get("package_id") or "").startswith("sha256:"):
        err("package_id must be 'sha256:<hex>'")


def main() -> int:
    if len(sys.argv) != 2:
        print(__doc__, file=sys.stderr)
        return 2
    target = Path(sys.argv[1])
    if not target.exists():
        print(f"error: not found: {target}", file=sys.stderr)
        return 2
    try:
        pkg_root, m = load(target)
    except (json.JSONDecodeError, tarfile.TarError, KeyError) as e:
        print(f"INVALID: unreadable package: {e}")
        return 1
    if m:
        validate(pkg_root, m)
    if errors:
        print(f"INVALID — {len(errors)} error(s), {len(warns)} warning(s)")
        for e in errors:
            print(f"  error: {e}")
        for w in warns:
            print(f"  warn:  {w}")
        return 1
    print(f"VALID — {len(assets_count(m))} assets, {len(warns)} warning(s)")
    for w in warns:
        print(f"  warn: {w}")
    return 0


def assets_count(m: dict) -> list:
    return m.get("assets") or []


if __name__ == "__main__":
    sys.exit(main())
