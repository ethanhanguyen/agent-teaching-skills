#!/usr/bin/env python3
"""publish_preflight.py — the Destination: publish gate, run BEFORE shipping.

The validator (validate_package.py) enforces the spec for every consumer.
A publish build promises more — its drill bank feeds a live drill engine and
a mastery ledger keyed on stable ids — so the publish profile adds strict
checks the validator only warns about, plus id-format contracts the spec
states but the validator treats as convention:

  1. the package validates clean (the validator's errors fail here too);
  2. every drill item carries a known `type` — the validator warns, a publish
     package must not degrade items to generic recall cards at serve time;
  3. id formats are contract: concepts `c<module#>.<n>` (numbering starts at
     .1 per module), modules `M<nn>`, items `D-<MODULE>-<NNN>`;
  4. every item's module + concept references resolve.

Output is plain language with a fix hint per failure (the build runner
surfaces these to a creator who cannot read a schema). Exit 0 = ship-ready
under the publish profile; exit 1 = the list of failures.

Usage: publish_preflight.py <project-dir-or-package-dir>
"""
from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

from validate_package import DRILL_TYPES  # noqa: E402  (single source of truth)

CONCEPT_ID = re.compile(r"^c(\d+)\.(\d+)$")
MODULE_ID = re.compile(r"^M(\d+)$")
ITEM_ID = re.compile(r"^D-([A-Za-z0-9]+)-(\d{3})$")


def locate_package(arg: Path) -> Path:
    """Accept a project dir (has package/) or the package dir itself."""
    if (arg / "manifest.json").is_file():
        return arg
    if (arg / "package" / "manifest.json").is_file():
        return arg / "package"
    sys.exit("publish_preflight: no package found — run `make package` "
             f"first ({arg} has neither manifest.json nor package/)")


def fail(msgs: list[str], problem: str, hint: str) -> None:
    msgs.append(f"  ✗ {problem}\n    fix: {hint}")


def main() -> int:
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    target = locate_package(Path(sys.argv[1]))

    # 1. the spec's own gate first — its errors are publish-fatal
    v = subprocess.run(
        [sys.executable, str(HERE / "validate_package.py"), str(target)],
        capture_output=True, text=True)
    if v.returncode != 0:
        print("publish_preflight FAILED — the package does not validate:\n"
              + (v.stdout or v.stderr))
        return 1

    manifest = json.loads((target / "manifest.json").read_text())
    problems: list[str] = []

    modules = {m.get("id") for m in (manifest.get("modules") or [])}
    concepts = manifest.get("concepts") or []
    con_ids = {c.get("id") for c in concepts}

    # 3a. concept id format + numbering starts at .1 per module
    first_suffix: dict[int, int] = {}
    for c in concepts:
        m = CONCEPT_ID.match(str(c.get("id") or ""))
        if not m:
            fail(problems,
                 f"concept id {c.get('id')!r} is not c<module#>.<n>",
                 "rename to c<module number>.<n> (e.g. c03.1) — ids are "
                 "stable across versions, so fix before first publish")
            continue
        mod_n, suffix = int(m.group(1)), int(m.group(2))
        first_suffix[mod_n] = min(first_suffix.get(mod_n, 99), suffix)
    for mod_n, suffix in sorted(first_suffix.items()):
        if suffix != 1:
            fail(problems,
                 f"module M{mod_n:02d}'s concept numbering starts at "
                 f".{suffix} — numbering must start at .1",
                 f"renumber that module's concepts from c{mod_n}.1 upward")

    for m_id in modules:
        if not MODULE_ID.match(str(m_id or "")):
            fail(problems, f"module id {m_id!r} is not M<nn>",
                 "rename to M01, M02, … — module ids are referenced by "
                 "every layer and are stable across versions")

    # 2 + 3b + 4. the drill bank, strictly
    bank_path = target / "assets" / "drills" / "drill_bank.json"
    if bank_path.is_file():
        items = (json.loads(bank_path.read_text()).get("items")) or []
        if not items:
            fail(problems, "drill bank has zero items",
                 "emit the bank from the deck (running-training-drills → "
                 "package export) before publishing")
        for it in items:
            tag = f"item {it.get('id') or '(no id)'}"
            if not it.get("type"):
                fail(problems, f"{tag}: missing `type`",
                     "set one of: " + ", ".join(sorted(DRILL_TYPES)) +
                     " — an untyped item degrades to a generic recall card "
                     "at serve time")
            elif it["type"] not in DRILL_TYPES:
                fail(problems, f"{tag}: unknown type {it['type']!r}",
                     "use one of: " + ", ".join(sorted(DRILL_TYPES)))
            if not ITEM_ID.match(str(it.get("id") or "")):
                fail(problems, f"{tag}: id is not D-<MODULE>-<NNN>",
                     "rename to D-M01-001 style (module id + 3 digits)")
            if it.get("module") not in modules:
                fail(problems, f"{tag}: unknown module {it.get('module')!r}",
                     "point it at a module in manifest.src.json modules[]")
            if it.get("concept") not in con_ids:
                fail(problems, f"{tag}: unknown concept {it.get('concept')!r}",
                     "point it at a concept in manifest.src.json concepts[]")
    else:
        fail(problems, "no drill bank in the package (assets/drills/)",
             "emit drills/drill_bank.json before publishing — the drill "
             "engine serves from the bank, not the md deck")

    if problems:
        print(f"publish_preflight FAILED — {len(problems)} problem(s):")
        print("\n".join(problems))
        return 1
    n_items = len((json.loads(bank_path.read_text()).get("items")) or []) \
        if bank_path.is_file() else 0
    print(f"publish pre-flight OK — {len(concepts)} concepts, "
          f"{len(modules)} modules, {n_items} typed drill items; "
          "ship-ready under the publish profile")
    return 0


if __name__ == "__main__":
    sys.exit(main())
