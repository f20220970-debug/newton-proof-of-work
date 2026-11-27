# Proof of Work — turning curriculum projects into evidence a recruiter can check

**Status:** draft for discussion · **Written for:** Newton School, Product Intern application · **Date:** November 2026

Every figure about Newton in this document is from Newton's own public pages and is cited. Everything else is labelled as an assumption or as a number produced by the prototype in this repository.

---

## 1. The problem

Newton's model is project-first and outcome-paid. Students build through all four years — a GenAI CRM in Year 1, delivery route optimisation and a news recommendation app in Year 2, an IPL auction decision model and a collaborative editor in Year 3, an LLM from scratch in Year 4 — and the promise attached to that work is a job.

The work is real. What reaches a recruiter is a sentence.

A curriculum project is assessed as a **submission**: it is graded once, by someone who already trusts the student, against a rubric the recruiter never sees. A recruiter does none of that. They spend seconds on a line that says *"built a route optimiser that cut distance 18%"* and have no way to tell that line apart from the same line typed by someone who did not. So they discount all of it, and four years of genuine building arrives at the hiring manager with the same weight as a bullet point.

**Newton already knows unverified outcome claims are a problem, and already pays to fix them — one level up.** The 2026 internship report is attributed to Sorab S. Engineer & Co. and the 2025 report to B2K Analytics, described as affiliated with IIM Ahmedabad's placement auditors. An institution that buys third-party assurance on its own placement numbers has conceded the principle: a claim about outcomes is worth what its verification is worth.

Nothing does this at the level of the individual student project, which is where a project-first curriculum actually competes.

### The same gap is visible on the marketing page

The NST programme page, read on 21 November 2026, reports the same statistic as both **"12 students"** and **"1212 Students"** receiving Google Summer of Code internships; gives the highest stipend as **₹2.5 lakh** in one place and **₹1.9L/month** in another, in different units; and reports **98.3%** paid second-year internships without stating the denominator or defining "internship."

This is not an accusation of bad faith. It is the ordinary result of outcome claims that have no single definition and no automated check — the identical failure mode, one level up from the student. A product that fixes it for students is a product that can later fix it for the institution.

## 2. Who this is for

| User | What they need | What they get today |
|---|---|---|
| **Student** | A project page a recruiter believes | A GitHub link and a sentence |
| **Recruiter / hiring partner** | To tell a real result from a typed one in under a minute | Nothing; they discount everything |
| **Programme manager** | To know which students are actually placement-ready | Grades, which measure submission, not evidence |

The 150+ hiring companies are the ones paying the cost of not being able to tell, and they are the side of the marketplace Newton has to keep.

## 3. What it does

A project carries a **manifest**: each claim the student makes, paired with the check that backs it. The project's CI writes an **evidence** file — what it actually measured, at which commit, on which date. The verifier resolves each claim into one of four states.

| State | Meaning | Shown to a recruiter |
|---|---|---|
| **Verified** | A check exists, evidence exists, the assertion holds at current HEAD | **Yes** |
| **Failed** | A check exists and the assertion does not hold | No |
| **Unverified** | No check attached, or evidence has no such field | No |
| **Stale** | The assertion holds, but against a commit or a date that has moved on | No |

Only **verified** reaches the public profile. The student sees all four.

**Stale is a separate state on purpose.** A green badge computed against a commit that is no longer HEAD is the most misleading of the four, because it looks checked and isn't. Collapsing it into "verified" would rebuild the exact problem this product exists to solve.

**Unverified is a separate state on purpose too.** A student writing *"built with a production-grade architecture"* is not lying; the claim is unfalsifiable, which is a different failure with a different fix. Treating it as a lie teaches students to write less, when the goal is to teach them to write checkably.

## 4. What the prototype shows

`src/verify.py` runs against three example projects drawn from Newton's own published curriculum. 13 tests in `tests/` assert the findings below, so a rule change that would make this section wrong breaks the build.

| | |
|---|---:|
| Claims written across 3 projects | **7** |
| Claims that survive a check | **3** |
| **Substantiation rate** | **42.9%** |
| Projects with at least one failing claim | 1 |
| Projects left with nothing to show | 1 |

**The finding that matters is the shape of the four withheld claims, not the count.** One is actually wrong — 18% claimed against 11.2% measured. The other three are unchecked or stale: a student's afternoon of work, not a character problem. **Proof of Work is a workflow product, not an integrity product**, and the roadmap follows from that: make attaching a check the path of least resistance, and most of the gap closes on its own.

The example numbers are illustrative inputs chosen to exercise each state. They are not measurements of any real Newton cohort, and the prototype makes no claim about one.

## 5. Success metrics

**North star: substantiation rate** — verified claims ÷ claims written, across the cohort.

It is deliberately claim-weighted, not an average of per-project rates, so a student with one verified claim cannot count the same as one with ten. A test asserts this, because it is the kind of definition that quietly drifts.

| Metric | Why |
|---|---|
| Substantiation rate | The one number the product moves |
| Share of projects with ≥1 verified claim | Catches students left with nothing to show |
| Median time from project submission to first verified claim | Measures whether the workflow is actually frictionless |
| Recruiter click-through on verified vs unverified profiles | Tests the premise that verification changes recruiter behaviour |
| Stale rate at 30 days | Whether evidence keeps up with code, or the system rots |

**The counter-metric: claims written per project.** If students respond by writing fewer, more cautious claims, the substantiation rate rises while the product gets worse. That has to be watched from day one.

## 6. Scope

**In, for v1:** manifest format; the verifier and its four states; a per-project public profile; a cohort view for programme managers; CI integration that writes evidence on every push.

**Out, for v1:** verifying that the evidence file itself is honest — a student can write any numbers into it. v1 assumes the CI run produces it, which makes tampering visible in the commit history rather than impossible. Signed evidence is the v2 answer, and it is not worth building before anyone uses v1. Also out: grading, plagiarism detection, and anything that touches assessment, which would turn a student tool into a surveillance tool and kill adoption.

## 7. Risks

- **Students experience it as another hoop.** The mitigation is that the output is theirs and portable — a profile they keep after they graduate. If it only serves the institution, it will be gamed.
- **Checks become theatre.** A student can attach a check that asserts something trivially true. Partly addressed by showing the check, not just its verdict; properly addressed by review, which does not scale and is an open question.
- **It makes the gap visible before it makes it smaller.** The first cohort report will show a low substantiation rate. That is the product working, and it will not feel like it. Anyone rolling this out needs to have agreed in advance that the number is a baseline, not an indictment.

## 8. What I would need from Newton to take this further

1. What a recruiter currently does with a student's project link, and where they drop off. The entire premise rests on verification changing recruiter behaviour, and I have assumed it rather than measured it.
2. Whether projects already run in CI, which decides whether this is a week of work or a term of work.
3. The real distribution of claims students write — the three examples here are mine, not a sample.
4. Whether the placement team would use the cohort view, or whether it duplicates something internal.

---

*Built for a Newton School Product Intern application. Prototype, tests and example projects are in this repository.*
