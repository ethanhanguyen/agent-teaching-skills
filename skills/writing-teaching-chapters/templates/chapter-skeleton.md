# Chapter N — <Title>: <Subtitle framing it as a teaching session>

> **Reading time:** ~XX minutes. **Lab:** `notebooks/nXX_<topic>.ipynb`.
> **Performance moments served:** <list the real questions/tasks this chapter serves>.
> **Module:** <M0X — module ID from the master plan CANON>.
> **The one sentence for the end:** *<the keystone sentence the reader must be able to say>*.
> **Prose style:** the plain-English pass applies to every section — plain phrase first, CANON term second; one idea per sentence; numbers as lists with reasons; no build debris in learner prose; re-tell gate before shipping (see SKILL.md).

---

## 1. Cold open

<State the real question/task verbatim. Then: why is this asked/performed — what
signal does it probe, what does success look like, what does failure look like?>

## 2. The problem before the solution

<What the world looked like before this technology/practice existed. Make the
reader *feel* the need. The reader cannot value a solution to a problem they
don't have. Show 2-3 naive approaches and why each fails — the winning design
must earn its place.>

## 3. <Mechanism name>, built from zero

<Step-by-step construction. Each step earns the next. Micro-examples throughout.
Analogies made precise — state where the analogy breaks. Predict-first prompts at
key junctures: "Before reading on: what do you think happens if...?">

<!-- FIG slot: <the claim this figure demonstrates> (data: <experiment/dataset>) —
     ~1 figure per mechanism section (§3–§6); see creating-training-figures. -->

<!-- ILL slot: <claim verbatim from the module brief> | form: analogy|schematic|
     contrast|staged | must-show: <elements the text claims about> |
     breaks: <where the analogy breaks> — only when the claim has a shape but
     no dataset; ~1–2/chapter, never a replacement for the data figure. -->

**In 60 seconds:** *<plain-language translation for a non-technical stakeholder — one per load-bearing concept (CANON glossary terms + keystone terms), at first introduction, ≤150 words, one analogy max + where it breaks>*

## 4. <The mechanism in depth>

<Depth layer: the parts practitioners argue about. Embed figures at
point-of-use — referenced from the text, not collected in a gallery.>

<!-- FIG slot: <the claim this figure demonstrates> (data: <experiment/dataset>) —
     this is prime slot territory; the mechanism's argumentative depth usually
     earns a figure the cold open doesn't. -->

<!-- ILL slot: <claim verbatim from the module brief> | form: ... | must-show: ...
     — the mechanism's anatomy (parts, layers, flows between them) is prime
     illustration territory when no dataset backs it. -->

## 5. Worked example — <name>, all the way to numbers

<A complete numerical walkthrough, by hand, end to end. Numbers over adjectives.
If the domain has cost/latency/score arithmetic, compute it here.>

<!-- FIG slot: <the claim this figure demonstrates> (data: <experiment/dataset>) —
     the worked example's arithmetic plotted = the numbers become a shape. -->

## 6. Failure modes as stories

<Real or realistic incidents: symptom → how it surfaced → diagnosis method →
root cause → layered fix → the permanent mechanism that prevents recurrence.>

<!-- FIG slot: <the failure, shown visibly> (data: <experiment/dataset>) —
     the KILLER figure usually lands here: the shape of the failure is the
     module's mandatory anchor (creating-training-figures). -->

## 7. Tradeoff reasoning — why the alternatives lose

<For each alternative approach: what it optimizes, when it genuinely wins, and
the mechanism by which it loses here. Name the boundary of your own
recommendation.>

## 8. Misconception clinic

For each (3–6 entries): the wrong belief → why it's tempting (the kernel of truth)
→ what's actually true → how to notice you're doing it.

## 9. Spiral: <previous topic> → this → <next topic>

<Explicit bridges. How the previous chapter's mechanisms reappear here; what
this chapter sets up for the next. One paragraph, minimum.>

## 10. OPTIONAL Extended: <the production-grade deep dives>

<Optional add-ins between Spiral and Retrieval: full traces, capacity math,
protocol walkthroughs, test-suite specs. Each must add mechanism or arithmetic —
no elaboration for length. Omit freely for standalone chapters.>

## N. Retrieval practice
<!-- N = 10 when no Extended sections are included; 11 (or later) when they
     are — renumber Go-deeper to follow. Two sections never share a number. -->
<!-- Header "Lab:" line: omit if this chapter ships without a lab — say so. -->

**Say it out loud, no notes:**
1. "Explain <concept> to a non-technical stakeholder in 60 seconds" (one per load-bearing concept)
2. <other reconstruction prompts — not "what does X stand for">

**Traps to expect:** <senior follow-up → compressed model answer> ...

**Go deeper (AI-first):** <exact AI-expansion prompt> — then verify against
<primary source>. Skim-tier: <terms to recognize, not master>.

---

*Next: <chapter> — <one-sentence hook>.*
