#!/usr/bin/env python3
"""profile_lint.py — the skills' non-deadlock + profile contract, machine-checked.

Two invariants, both born from the platform's headless build runner (there the
agent's `question` tool is denied and a stalled layer dies on the wall-clock
cap — an unresolved interactive step is a dead layer, not a paused one):

1. Any SKILL.md that contains an agent-directed interactive directive
   ("ask the user", "sign-off", "learner picks", …) must carry an
   "Interaction contract (non-deadlock)" section.
2. The orchestrator carries the full contract: every known interactive step
   (diagnosis questions, directory, layer-table confirm, sample gate, voice
   sign-off, format preferences) has a headless resolution.
3. The profile plumbing is coherent end to end: the master-plan template
   carries the Destination/Approvals rows with the exact placeholders
   scaffold.sh rewrites, and the drills skill carries the publish drill-bank
   conventions (previously hardcoded platform-side).

Exit 0 = contract holds; exit 1 = list of violations. CI runs this.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

# Agent-directed interactive directives (learner-facing prompt *content* does
# not count — e.g. the mock examiner's "Ask me the questions" template).
DIRECTIVES = (
    r"ask the user",
    r"ask explicitly",
    r"learner sign-?off",
    r"learner picks",
    r"confirm the learner profile",
    r"user confirms",
    r"get explicit answers",
)

ORCHESTRATOR = "creating-training-materials"
ORCH_REQUIRED = (
    "## Interaction contract (non-deadlock",
    "DIAGNOSIS.json",
    "design-gate",
    "sign-off candidate",
    "never block",
    "resolve from",
)
TEMPLATE_REQUIRED = (
    "| Destination | <destination> |",
    "| Approvals | <approval-mode> |",
    "| PDF exports | <pdf-default> |",
)
SCAFFOLD_REQUIRED = (
    "--dest",
    "--approvals",
    "| Destination | <destination> |",
    "| Approvals | <approval-mode> |",
    "| PDF exports | <pdf-default> |",
    "DEST ?= personal",
)
MAKEFILE_REQUIRED = (
    "DEST ?= personal",
    "all: qa coherence",
    "Destination: publish (the platform derives PDFs from rendered HTML)",
)
DRILLS_REQUIRED = (
    "c<module number>.1",
    "D-<MODULE>-<NNN>",
    "free_recall",
    "number_meaning",
    "mechanism_why",
)


def read(rel: str) -> str:
    return (ROOT / rel).read_text()


def norm(s: str) -> str:
    """Whitespace-normalize so a markdown line wrap can't break a needle —
    the lint checks the contract, not its typesetting."""
    return " ".join(s.split())


def main() -> int:
    violations: list[str] = []

    skill_files = sorted(str(p.relative_to(ROOT))
                         for p in (ROOT / "skills").glob("*/SKILL.md"))
    for rel in skill_files:
        text = read(rel)
        has_contract = "## Interaction contract" in text
        hits = [pat for pat in DIRECTIVES
                if re.search(pat, norm(text), re.IGNORECASE)]
        if hits and not has_contract:
            violations.append(
                f"{rel}: interactive directive(s) {hits} but no "
                f"'## Interaction contract' section")

    orch = read(f"skills/{ORCHESTRATOR}/SKILL.md")
    for needle in ORCH_REQUIRED:
        if norm(needle) not in norm(orch):
            violations.append(
                f"skills/{ORCHESTRATOR}/SKILL.md: missing {needle!r}")

    template = read("templates/master-plan-starter.md")
    for needle in TEMPLATE_REQUIRED:
        if norm(needle) not in norm(template):
            violations.append(
                f"templates/master-plan-starter.md: missing row {needle!r}")

    makefile = read("templates/Makefile")
    for needle in MAKEFILE_REQUIRED:
        if norm(needle) not in norm(makefile):
            violations.append(
                f"templates/Makefile: missing {needle!r}")

    scaffold = read("scripts/scaffold.sh")
    for needle in SCAFFOLD_REQUIRED:
        if norm(needle) not in norm(scaffold):
            violations.append(
                f"scripts/scaffold.sh: missing {needle!r}")

    drills = read("skills/running-training-drills/SKILL.md")
    for needle in DRILLS_REQUIRED:
        if norm(needle) not in norm(drills):
            violations.append(
                f"skills/running-training-drills/SKILL.md: missing "
                f"publish convention {needle!r}")

    if violations:
        print("profile_lint FAILED:")
        for v in violations:
            print(f"  - {v}")
        return 1
    print(f"profile_lint OK — {len(skill_files)} SKILL.md files, "
          "contract + profile plumbing coherent")
    return 0


if __name__ == "__main__":
    sys.exit(main())
