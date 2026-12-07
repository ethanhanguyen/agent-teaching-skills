#!/usr/bin/env python3
"""revision_check.py — the revise route's mechanical gates.

A revision republishes over a course that learners are mid-flight in; their
mastery ledger keys on concept/module ids, so id stability is not a style
preference — it is the difference between a revision and a data-loss event
(ADR: "identifiers would orphan learner history on every course revision").

Given the previous shipped manifest and the new one, this checks:

  1. the version actually bumped (`course.version` increased);
  2. lineage is recorded (`course.previous_version` == the previous version);
  3. every previously-shipped concept id still exists, on the same module
     (additions are fine; renames/removals/module-moves are not);
  4. every previously-shipped module id still exists.

Accepts file paths (manifest.json / manifest.src.json) or directories (a
project dir resolves manifest.src.json first, then package/manifest.json).
Exit 0 = the revision may publish; exit 1 = plain-language failures.

Usage: revision_check.py <previous-manifest|dir> <new-manifest|dir>
"""
from __future__ import annotations

import json
import sys
from pathlib import Path


def resolve(arg: str) -> Path:
    p = Path(arg)
    if p.is_file():
        return p
    if p.is_dir():
        for cand in (p / "manifest.src.json", p / "package" / "manifest.json",
                     p / "manifest.json"):
            if cand.is_file():
                return cand
    sys.exit(f"revision_check: no manifest found at {arg} (looked for "
             "manifest.src.json / package/manifest.json)")


def fail(msgs: list[str], problem: str, hint: str) -> None:
    msgs.append(f"  ✗ {problem}\n    fix: {hint}")


def main() -> int:
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    prev = json.loads(resolve(sys.argv[1]).read_text())
    new = json.loads(resolve(sys.argv[2]).read_text())
    problems: list[str] = []

    pv, nv = (prev.get("course") or {}).get("version"), \
             (new.get("course") or {}).get("version")
    if not isinstance(nv, int) or not isinstance(pv, int):
        fail(problems, f"version not an integer (prev={pv!r}, new={nv!r})",
             "course.version is an integer — bump it (v+1) in "
             "manifest.src.json")
    elif nv <= pv:
        fail(problems,
             f"version did not increase (prev={pv}, new={nv})",
             "republishing under an already-shipped version is rejected as "
             "'same version, different content' — bump course.version")

    new_prev = (new.get("course") or {}).get("previous_version")
    if isinstance(pv, int) and new_prev != pv:
        fail(problems,
             f"previous_version is {new_prev!r}, expected {pv} (the "
             "version this revision replaces)",
             "set course.previous_version to the shipped version — lineage "
             "is how consumers chain the delta")

    prev_concepts = {c.get("id"): c for c in (prev.get("concepts") or [])}
    new_concepts = {c.get("id"): c for c in (new.get("concepts") or [])}
    for cid, c in prev_concepts.items():
        if cid not in new_concepts:
            fail(problems,
                 f"concept {cid!r} disappeared — renaming or removing it "
                 "orphans learner history",
                 "keep the id; if the concept is truly gone, deprecate its "
                 "content in place (a new major version is the only id break)")
        elif c.get("module") != new_concepts[cid].get("module"):
            fail(problems,
                 f"concept {cid!r} moved modules "
                 f"({c.get('module')!r} → {new_concepts[cid].get('module')!r})"
                 " — a module move re-keys the ledger",
                 "keep the concept on its module; if the restructure is the "
                 "point, that is a new major version")

    prev_modules = {m.get("id") for m in (prev.get("modules") or [])}
    new_modules = {m.get("id") for m in (new.get("modules") or [])}
    for mid in sorted(prev_modules - new_modules):
        fail(problems, f"module {mid!r} disappeared",
             "keep the module id (its concepts hang off it); empty or "
             "deprecate in place instead")

    if problems:
        print(f"revision_check FAILED — {len(problems)} problem(s):")
        print("\n".join(problems))
        return 1
    print(f"revision_check OK — v{pv} → v{nv}: ids stable, lineage recorded; "
          "the revision may publish")
    return 0


if __name__ == "__main__":
    sys.exit(main())
