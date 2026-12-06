#!/usr/bin/env python3
"""emit_roles.py — generate docs/ROLES.json from the validator's constants.

The validator (scripts/validate_package.py) is the single source of role
truth — it is the code enforced at every publish. ROLES.json is its
machine-readable projection for humans, third-party consumers, and the
platform's docs (contract protocol S3: one taxonomy, emitted as data).
Regenerate after any vocabulary change:

    python3 scripts/emit_roles.py          # write docs/ROLES.json
    python3 scripts/emit_roles.py --check  # CI: fail when the JSON is stale
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "docs" / "ROLES.json"
SRC = HERE / "validate_package.py"


def load_validator():
    spec = importlib.util.spec_from_file_location("atp_validate_package", SRC)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def build(v) -> dict:
    roles = {r: {"status": "deprecated", "note": note}
             for r, note in sorted(v.LEGACY_ROLES.items())}
    roles.update({r: {"status": "active"}
                  for r in sorted(v.ROLES - set(v.LEGACY_ROLES))})
    return {
        "generated_from": "agent-teaching-skills/scripts/validate_package.py",
        "spec_major": v.SPEC_MAJOR,
        "known_max_minor": v.KNOWN_MAX_MINOR,
        "roles": roles,
        "drill_types": sorted(v.DRILL_TYPES),
        "attachment_kinds": sorted(v.ATTACHMENT_KINDS),
        "tier_allowlists": {
            "lab_client": sorted(v.CLIENT_ALLOWLIST),
            "exercise_client": sorted(v.EXERCISE_CLIENT_ALLOWLIST),
        },
    }


def render(v) -> str:
    return json.dumps(build(v), indent=2, ensure_ascii=False) + "\n"


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--check", action="store_true",
                    help="fail when docs/ROLES.json is stale (CI)")
    args = ap.parse_args()
    v = load_validator()
    if args.check:
        want = render(v)
        have = OUT.read_text(encoding="utf-8") if OUT.is_file() else ""
        if have != want:
            print(f"ROLES.json is stale — run: python3 scripts/emit_roles.py "
                  f"({OUT})", file=sys.stderr)
            return 1
        print(f"ROLES.json current ({OUT})")
        return 0
    OUT.write_text(render(v), encoding="utf-8")
    print(f"wrote {OUT} ({len(build(v)['roles'])} roles)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
