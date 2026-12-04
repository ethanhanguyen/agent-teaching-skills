#!/usr/bin/env python3
"""provenance_check.py — the truthfulness gate for CANON facts.

Every fact in the MASTER_PLAN's CANON **Numbers** section must carry TYPED
provenance — where the number comes from in reality, not in model memory:

    exec:<path>   measured by a run: <path> exists and contains the fact's
                  numeric value. If <path> is a receipt carrying a `run_mode`
                  field (lab QA harness), the run MUST be real — stub-mode
                  numbers are placeholders, not truth.
    src:<URL>     fetched during the build. Receipt `verify/provenance/<FID>.md`
                  records the URL, fetch date, and the verbatim quote that
                  backs the fact. (--live re-fetches and re-checks the quote;
                  URL rot warns, never fails.)
    user:<path>   learner-provided material; <path> exists in the project.

"From memory" is not a provenance type. A fact without one of these FAILS the
gate: coherence propagates truth, it does not create it.

This is a mechanical pre-pass, not a proof: it verifies provenance EXISTS and
is checkable, then you review hits with judgment.
Exit 0 = clean, 1 = unprovenanced / failed facts, 2 = setup problem.
Writes a machine-readable receipt to verify/provenance.json (input to the
Course Package's verify/ section — see docs/COURSE_PACKAGE_SPEC.md §8).

Usage: provenance_check.py [project-dir] [--live]   (default: .)
"""
import json
import re
import sys
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

RECEIPT = {"gate": "provenance", "generated_at": None, "status": "pass",
           "facts": {}, "skipped": [], "warnings": []}

PLAN_GLOBS = ("00_MASTER_PLAN.md", "*MASTER_PLAN*.md")
PROV_RE = re.compile(r"^(?P<val>.+?)\s+[—–-]\s+source:\s+(?P<prov>\S+)\s*$")
FACT_RE = re.compile(r"^\s*[-*]\s+(F\d+)\s*:\s*(.+?)\s*$")
NUM_RE = re.compile(r"\d+(?:\.\d+)?")
RECEIPT_FIELDS = ("url", "fetched", "quote")


def master_plan(project: Path) -> Path | None:
    for g in PLAN_GLOBS:
        hits = sorted(project.glob(g))
        if hits:
            return hits[0]
    return None


def canon_block(plan: Path) -> str:
    lines, inside = [], False
    for ln in plan.read_text(encoding="utf-8").splitlines():
        if ln.startswith("## "):
            if inside:
                break
            inside = ln.strip().startswith("## CANON")
            continue
        if inside:
            lines.append(ln)
    return "\n".join(lines)


def canon_facts(block: str) -> dict[str, str]:
    """Fact ID -> raw line body, from the **Numbers** subsection only."""
    facts, in_numbers = {}, False
    for ln in block.splitlines():
        if ln.startswith("**"):
            in_numbers = ln.startswith("**Numbers**")
            continue
        if not in_numbers:
            continue
        m = FACT_RE.match(ln)
        if m:
            facts[m.group(1)] = m.group(2)
    return facts


def load_maybe_json(path: Path):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None


def check_exec(fact_id, val, ref, project):
    p = project / ref
    if not p.is_file():
        return "fail", f"exec target not found: {ref}"
    text = p.read_text(encoding="utf-8", errors="replace")
    data = load_maybe_json(p)
    if isinstance(data, dict):
        mode = data.get("run_mode")
        if mode and mode != "real":
            return "fail", (f"{ref} is a {mode}-mode receipt — stub numbers are "
                            f"placeholders, not truth. Re-run for real, or use src:/user:.")
        if data.get("gate") == "lab_qa" and data.get("steps", {}).get("SMOKE") != "pass":
            return "fail", (f"{ref} is a lab-QA receipt whose SMOKE never ran "
                            f"pass — not evidence of a real system.")
    nums = NUM_RE.findall(val)
    if nums:
        matched = [n for n in nums if n in text]
        if not matched:
            return "fail", f"none of {nums} found in {ref}"
        return "pass", f"{ref} contains {matched}"
    return "pass", f"{ref}"


def norm(s: str) -> str:
    return re.sub(r"\s+", " ", s).strip().casefold()


def read_prov_receipt(project: Path, fact_id: str):
    p = project / "verify" / "provenance" / f"{fact_id}.md"
    if not p.is_file():
        return None, f"receipt missing: verify/provenance/{fact_id}.md"
    fields = {}
    for raw in p.read_text(encoding="utf-8").splitlines():
        ln = raw.strip()
        if ln.startswith("- "):
            ln = ln[2:]
        for f in RECEIPT_FIELDS:
            if ln.lower().startswith(f"{f}:"):
                fields[f] = ln.split(":", 1)[1].strip()
                break
    missing = [f for f in RECEIPT_FIELDS if not fields.get(f)]
    if missing:
        return None, f"{p.name} missing field(s): {', '.join(missing)}"
    if len(fields["quote"]) < 15:
        return None, f"{p.name}: quote too short to back a fact"
    return fields, None


def live_quote_check(url: str, quote: str) -> str | None:
    """Re-fetch and look for the quote. Returns a warning or None (never fails)."""
    q = norm(quote.strip("\"“”' "))
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "provenance_check/1.0"})
        with urllib.request.urlopen(req, timeout=15) as r:
            page = norm(r.read().decode("utf-8", errors="replace"))
    except Exception as e:  # noqa: BLE001 — warn-only by design
        return f"live re-fetch failed ({e}) — receipt not re-verified"
    if q not in page:
        return "live page no longer contains the receipt quote — re-verify the source"
    return None


def check_fact(fact_id: str, val: str, prov: str, project: Path, live: bool):
    if "<" in val or "<" in prov:
        RECEIPT["skipped"].append(fact_id)
        RECEIPT["warnings"].append(f"{fact_id}: template placeholder — fill CANON before building")
        return "skipped", "template placeholder"
    kind, _, ref = prov.partition(":")
    ref = ref.strip()
    if kind == "exec" and ref:
        return check_exec(fact_id, val, ref, project)
    if kind == "src" and ref.startswith("http"):
        fields, err = read_prov_receipt(project, fact_id)
        if err:
            return "fail", err
        if norm(fields["url"].rstrip("/")) != norm(ref.rstrip("/")):
            return "fail", f"receipt URL != CANON URL ({fields['url']} vs {ref})"
        if live:
            w = live_quote_check(ref, fields["quote"])
            if w:
                RECEIPT["warnings"].append(f"{fact_id}: {w}")
        return "pass", f"receipt verify/provenance/{fact_id}.md ({fields['fetched']})"
    if kind == "user" and ref:
        if not (project / ref).exists():
            return "fail", f"user material not found: {ref}"
        return "pass", f"learner material {ref}"
    return "fail", (f"untyped provenance '{prov}' — must be exec:<path>, "
                    f"src:<URL>, or user:<path>; memory is not a source")


def main() -> int:
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    live = "--live" in sys.argv
    project = Path(args[0] if args else ".").resolve()

    plan = master_plan(project)
    if not plan:
        print("FAIL: no master plan found (expected 00_MASTER_PLAN.md)")
        return 2
    facts = canon_facts(canon_block(plan))
    if not facts:
        print(f"note: {plan.name} has no CANON Numbers facts — nothing to gate")
        RECEIPT["generated_at"] = datetime.now(timezone.utc).isoformat(timespec="seconds")
        out = project / "verify"
        out.mkdir(exist_ok=True)
        (out / "provenance.json").write_text(
            json.dumps(RECEIPT, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        return 0

    print(f"provenance: {len(facts)} CANON fact(s) in {plan.name}")
    fails = 0
    for fid, val in facts.items():
        m = PROV_RE.match(val)
        if not m:
            status, detail = "fail", "no '— source: <typed provenance>' on the fact line"
        else:
            status, detail = check_fact(fid, m.group("val"), m.group("prov"), project, live)
        RECEIPT["facts"][fid] = {"fact": val, "status": status, "detail": detail}
        mark = {"pass": "OK  ", "fail": "FAIL", "skipped": "skip"}[status]
        print(f"  {mark} {fid}: {detail}")
        if status == "fail":
            fails += 1

    RECEIPT["generated_at"] = datetime.now(timezone.utc).isoformat(timespec="seconds")
    RECEIPT["status"] = "pass" if fails == 0 else "fail"
    out = project / "verify"
    out.mkdir(exist_ok=True)
    (out / "provenance.json").write_text(
        json.dumps(RECEIPT, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"receipt: verify/provenance.json ({RECEIPT['status']})")
    for w in RECEIPT["warnings"]:
        print(f"  warn: {w}")
    if fails:
        print(f"FAIL: {fails} fact(s) without checkable provenance — "
              f"an unprovenanced number is an invented number.")
        return 1
    print("ALL PROVENANCED")
    return 0


if __name__ == "__main__":
    sys.exit(main())
