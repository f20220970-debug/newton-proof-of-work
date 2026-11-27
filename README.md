# Proof of Work — turning curriculum projects into evidence a recruiter can check

Built for a **Newton School Product Intern** application. A PRD with a working prototype behind it, because a product about verifiable claims should not arrive as an unverifiable document.

📄 **[PRD](reports/prd.md)** · 🌐 **[Live page](https://f20220970-debug.github.io/newton-proof-of-work/)** · [Verifier](src/verify.py) · [Tests](tests/test_verify.py)

---

## The problem

Newton's model is project-first and outcome-paid. Students build for four years — a GenAI CRM in Year 1, route optimisation in Year 2, an IPL auction model in Year 3, an LLM from scratch in Year 4 — and the promise attached to that work is a job.

A curriculum project is assessed as a **submission**: graded once, by someone who already trusts the student. A recruiter does none of that. They see a sentence they cannot tell apart from the same sentence typed by someone who built nothing, so they discount all of it.

**Newton already pays to fix this one level up.** The 2026 internship report is attributed to Sorab S. Engineer & Co., the 2025 report to B2K Analytics. An institution buying third-party assurance on its own placement numbers has conceded the principle. Nothing does it at the level of the individual project.

## How it works

A project carries a **manifest** — each claim paired with the check that backs it. CI writes an **evidence** file: what was measured, at which commit, on what date. The verifier resolves every claim into one of four states.

| State | Meaning | Shown to a recruiter |
|---|---|---|
| **Verified** | Check exists, evidence exists, assertion holds at current HEAD | **Yes** |
| **Failed** | Check exists, assertion does not hold | No |
| **Unverified** | No check attached, or evidence has no such field | No |
| **Stale** | Assertion holds, but the commit or the date has moved on | No |

Three states would be easier and would lie. **Stale** looks checked and isn't — the most misleading state of the four. **Unverified** is not dishonesty: a student writing *"production-grade architecture"* has written something unfalsifiable, a different failure with a different fix.

## What the prototype finds

Run against three projects from Newton's own published curriculum:

| | |
|---|---:|
| Claims written | **7** |
| Claims that survive a check | **3** |
| **Substantiation rate** | **42.9%** |

**The shape of the four withheld claims is the finding.** One is actually wrong — 18% claimed against 11.2% measured. Three are unchecked or stale: an afternoon of work, not a character problem.

That makes this a **workflow product, not an integrity product**, and the roadmap follows from which of the two it is.

## Run it

```bash
pip install pytest
python -m pytest -q          # 13 tests
python src/build_docs.py     # rebuilds the live page from the verifier
```

The tests assert the findings, not the plumbing. If the state rules change, if stale starts counting as verified, or if the substantiation rate stops being claim-weighted, the build breaks rather than the PRD quietly becoming wrong.

## Scope, stated rather than buried

The example projects are **illustrative inputs chosen to exercise each state**, not measurements of any real Newton cohort, and the prototype makes no claim about one.

v1 does not verify that the evidence file is itself honest — a student could write any numbers into it. v1 assumes CI produces it, which makes tampering visible in the commit history rather than impossible. Signed evidence is the v2 answer and is not worth building before anyone uses v1.

Every figure about Newton in the PRD is cited to Newton's own public pages, read on 21 November 2026.

---

Built by Pavitra Seth.
