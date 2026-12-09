# Contributing

The bar is simple: **everything here came from a real training build, and
contributions must too.** This repo is a distillation of failure modes, not a
speculation playground — that's what makes the skills trustworthy.

## What we accept

| Contribution | Provenance required |
|---|---|
| A new pattern for an existing skill | A real build where it fired — link or describe the project, and what broke without it |
| A gotcha / pitfall entry | A reproduction: the command, the error, the wrong output |
| Script or tooling fix | The failure it fixes, before/after behavior |
| New skill | A real build that needed it, plus why the existing 8 couldn't absorb the pattern |
| Docs fixes | None — typos and clarity PRs are welcome as-is |

## What we don't accept

- Patterns that *sound* right but haven't survived a real build ("consider
  adding X").
- Rewrites of teaching philosophy — the build-before-compress stance is the
  point, not a preference.
- Feature ideas without a war story behind them. Open an issue describing the
  build where the gap bit you first.

## How to submit

1. Open an issue using the **Pattern proposal** template (for anything
   substantive) or a plain issue for small fixes.
2. PRs should pass CI (byte-compile, ROLES check, schema, packaging selftest,
   profile lint — all run automatically).
3. The PR template includes a provenance checklist — fill it or explain why
   it doesn't apply (docs-only changes).

## Reporting bugs

Use the **Bug report** template. For skill-behavior bugs, include the
relevant SKILL.md section and what the agent actually did — divergence
between the doc and observed behavior is the most valuable report.
