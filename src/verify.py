"""Claim verification for curriculum projects.

A student's project makes claims. A claim is only shown to a recruiter if a
check backs it and that check currently passes. Everything else is either
withheld or labelled, never quietly displayed.

Four states, because "not verified" and "verified false" are different things
and collapsing them is how an unaudited placement number happens:

    VERIFIED    a check exists, evidence exists, the assertion holds
    FAILED      a check exists, evidence exists, the assertion does not hold
    UNVERIFIED  no check attached, or the evidence has no such field
    STALE       the assertion holds, but the evidence predates the code

STALE is separate from VERIFIED because a green badge computed against a
commit that is no longer HEAD is the most misleading state of the four: it
looks checked and isn't.
"""
from __future__ import annotations

import json
from dataclasses import dataclass, field
from datetime import date, datetime
from pathlib import Path
from typing import Any

VERIFIED = "verified"
FAILED = "failed"
UNVERIFIED = "unverified"
STALE = "stale"

#: Evidence older than this many days is not trusted, even if it passes.
STALENESS_DAYS = 30

OPS = {
    ">=": lambda a, b: a >= b,
    ">": lambda a, b: a > b,
    "<=": lambda a, b: a <= b,
    "<": lambda a, b: a < b,
    "==": lambda a, b: a == b,
}


@dataclass(frozen=True)
class Claim:
    """One assertion a student makes about their project."""

    id: str
    text: str
    #: None means the student wrote a claim with nothing behind it.
    field_name: str | None = None
    op: str | None = None
    value: float | None = None

    @property
    def has_check(self) -> bool:
        return self.field_name is not None


@dataclass(frozen=True)
class Evidence:
    """What the project's own CI run actually measured."""

    commit: str
    measured_on: date
    values: dict[str, float]


@dataclass(frozen=True)
class Result:
    claim: Claim
    state: str
    observed: float | None
    reason: str

    @property
    def shows_to_recruiter(self) -> bool:
        """Only a currently-passing check reaches the public profile."""
        return self.state == VERIFIED


@dataclass(frozen=True)
class Project:
    student: str
    title: str
    year: int
    repo: str
    head_commit: str
    claims: tuple[Claim, ...]
    evidence: Evidence | None = None


def verify_claim(claim: Claim, project: Project, today: date) -> Result:
    """Resolve one claim against the project's evidence."""
    if not claim.has_check:
        return Result(claim, UNVERIFIED, None, "no check attached to this claim")

    ev = project.evidence
    if ev is None:
        return Result(claim, UNVERIFIED, None, "project published no evidence")

    if claim.field_name not in ev.values:
        return Result(claim, UNVERIFIED, None,
                      f"evidence has no field '{claim.field_name}'")

    observed = ev.values[claim.field_name]
    if not OPS[claim.op](observed, claim.value):
        return Result(claim, FAILED, observed,
                      f"observed {observed}, claim asserts {claim.op} {claim.value}")

    # The assertion holds. Is the evidence still about this code?
    if ev.commit != project.head_commit:
        return Result(claim, STALE, observed,
                      f"evidence measured at {ev.commit}, HEAD is {project.head_commit}")

    age = (today - ev.measured_on).days
    if age > STALENESS_DAYS:
        return Result(claim, STALE, observed,
                      f"evidence is {age} days old (limit {STALENESS_DAYS})")

    return Result(claim, VERIFIED, observed, "check passes against current HEAD")


def verify(project: Project, today: date) -> list[Result]:
    return [verify_claim(c, project, today) for c in project.claims]


def profile(project: Project, today: date) -> dict[str, Any]:
    """The recruiter-facing view of one project.

    `shown` is what a recruiter sees. `withheld` is the count of claims the
    student wrote that did not earn a place, which the student sees and the
    recruiter does not.
    """
    results = verify(project, today)
    shown = [r for r in results if r.shows_to_recruiter]
    by_state = {s: sum(1 for r in results if r.state == s)
                for s in (VERIFIED, FAILED, UNVERIFIED, STALE)}
    return {
        "student": project.student,
        "title": project.title,
        "year": project.year,
        "repo": project.repo,
        "claims_written": len(results),
        "claims_shown": len(shown),
        "withheld": len(results) - len(shown),
        "by_state": by_state,
        "shown": [{"text": r.claim.text, "observed": r.observed} for r in shown],
        "results": results,
    }


def cohort_report(projects: list[Project], today: date) -> dict[str, Any]:
    """What a programme manager needs: where the cohort's claims actually stand.

    `substantiation_rate` is the metric this product exists to move. It is
    deliberately not an average of per-project rates, which would let a
    student with one verified claim outweigh one with ten.
    """
    profiles = [profile(p, today) for p in projects]
    written = sum(p["claims_written"] for p in profiles)
    shown = sum(p["claims_shown"] for p in profiles)
    states = {s: sum(p["by_state"][s] for p in profiles)
              for s in (VERIFIED, FAILED, UNVERIFIED, STALE)}
    return {
        "projects": len(profiles),
        "claims_written": written,
        "claims_shown": shown,
        "substantiation_rate": round(shown / written, 4) if written else 0.0,
        "by_state": states,
        "projects_with_a_failing_claim":
            sum(1 for p in profiles if p["by_state"][FAILED] > 0),
        "projects_with_nothing_to_show":
            sum(1 for p in profiles if p["claims_shown"] == 0),
    }


# --- loading -----------------------------------------------------------------

def _claim_from_dict(d: dict) -> Claim:
    check = d.get("check")
    if not check:
        return Claim(id=d["id"], text=d["text"])
    return Claim(id=d["id"], text=d["text"], field_name=check["field"],
                 op=check["op"], value=check["value"])


def load_project(path: Path) -> Project:
    """Read one example project directory: manifest.json (+ optional evidence.json)."""
    manifest = json.loads((path / "manifest.json").read_text())
    ev_path = path / "evidence.json"
    evidence = None
    if ev_path.exists():
        raw = json.loads(ev_path.read_text())
        evidence = Evidence(
            commit=raw["commit"],
            measured_on=datetime.strptime(raw["measured_on"], "%Y-%m-%d").date(),
            values=raw["values"],
        )
    return Project(
        student=manifest["student"],
        title=manifest["title"],
        year=manifest["year"],
        repo=manifest["repo"],
        head_commit=manifest["head_commit"],
        claims=tuple(_claim_from_dict(c) for c in manifest["claims"]),
        evidence=evidence,
    )


def load_examples(root: Path) -> list[Project]:
    dirs = sorted(d for d in root.iterdir() if d.is_dir())
    return [load_project(d) for d in dirs]
