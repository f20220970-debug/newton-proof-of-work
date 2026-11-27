"""Tests that fail if the product's claims stop holding.

Each test asserts something the PRD says, so a change to the rules that
would make the write-up wrong breaks the build instead of shipping quietly.
"""
import sys
from datetime import date
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

import verify as v  # noqa: E402

TODAY = date(2026, 11, 21)


@pytest.fixture(scope="module")
def projects():
    return v.load_examples(ROOT / "examples")


@pytest.fixture(scope="module")
def report(projects):
    return v.cohort_report(projects, TODAY)


# --- the four states are genuinely four ---------------------------------------

def test_a_claim_with_no_check_is_unverified_not_false(projects):
    """A student writing 'production-grade architecture' is not lying.

    It is unverifiable, which is a different thing, and collapsing the two
    is what this product exists to stop.
    """
    crm = next(p for p in projects if p.title == "GenAI CRM")
    r = {x.claim.id: x for x in v.verify(crm, TODAY)}["c3"]
    assert r.state == v.UNVERIFIED
    assert r.state != v.FAILED
    assert not r.shows_to_recruiter


def test_an_overstated_number_fails_and_is_withheld(projects):
    """18% claimed, 11.2% measured. The claim does not reach a recruiter."""
    route = next(p for p in projects
                 if p.title == "Delivery Route Optimisation")
    r = {x.claim.id: x for x in v.verify(route, TODAY)}["c1"]
    assert r.state == v.FAILED
    assert r.observed == 0.112
    assert not r.shows_to_recruiter


def test_a_passing_check_on_the_wrong_commit_is_stale_not_verified(projects):
    """The most dangerous state: it passes, and it is about code that moved on."""
    ipl = next(p for p in projects if p.title == "IPL Auction Decision Model")
    results = v.verify(ipl, TODAY)
    assert all(r.state == v.STALE for r in results)
    # Both assertions do hold against the evidence that exists.
    assert all(r.observed is not None for r in results)
    assert not any(r.shows_to_recruiter for r in results)


def test_fresh_evidence_on_the_current_commit_verifies(projects):
    crm = next(p for p in projects if p.title == "GenAI CRM")
    r = {x.claim.id: x for x in v.verify(crm, TODAY)}["c1"]
    assert r.state == v.VERIFIED
    assert r.observed == 0.78
    assert r.shows_to_recruiter


def test_evidence_goes_stale_with_age_even_on_the_right_commit(projects):
    """Same project, read a year later: nothing is shown."""
    crm = next(p for p in projects if p.title == "GenAI CRM")
    later = date(2027, 11, 21)
    states = {r.state for r in v.verify(crm, later) if r.claim.has_check}
    assert states == {v.STALE}


def test_a_missing_evidence_field_is_unverified_not_failed(projects):
    """Asking for a measurement nobody took is not a failed measurement."""
    crm = next(p for p in projects if p.title == "GenAI CRM")
    claim = v.Claim(id="x", text="99.9% uptime",
                    field_name="uptime", op=">=", value=0.999)
    r = v.verify_claim(claim, crm, TODAY)
    assert r.state == v.UNVERIFIED
    assert "no field" in r.reason


def test_a_project_that_published_no_evidence_shows_nothing(projects):
    crm = next(p for p in projects if p.title == "GenAI CRM")
    bare = v.Project(student=crm.student, title=crm.title, year=crm.year,
                     repo=crm.repo, head_commit=crm.head_commit,
                     claims=crm.claims, evidence=None)
    assert all(r.state == v.UNVERIFIED for r in v.verify(bare, TODAY))


# --- only verified claims reach a recruiter -----------------------------------

def test_the_recruiter_view_contains_only_verified_claims(projects):
    for p in projects:
        prof = v.profile(p, TODAY)
        assert prof["claims_shown"] == prof["by_state"][v.VERIFIED]
        assert len(prof["shown"]) == prof["claims_shown"]


def test_a_project_can_end_up_with_nothing_to_show(projects):
    ipl = next(p for p in projects if p.title == "IPL Auction Decision Model")
    prof = v.profile(ipl, TODAY)
    assert prof["claims_written"] == 2
    assert prof["claims_shown"] == 0
    assert prof["withheld"] == 2


# --- the cohort number the product exists to move -----------------------------

def test_substantiation_rate_is_the_headline_finding(report):
    assert report["claims_written"] == 7
    assert report["claims_shown"] == 3
    assert report["substantiation_rate"] == 0.4286


def test_every_claim_lands_in_exactly_one_state(report):
    assert sum(report["by_state"].values()) == report["claims_written"]


def test_most_withheld_claims_are_not_false(report):
    """The point the PRD rests on.

    Of the four claims withheld, one is actually wrong. The other three are
    unchecked or stale, which a day of student work fixes. The product is a
    workflow problem, not an honesty problem.
    """
    withheld = report["claims_written"] - report["claims_shown"]
    assert withheld == 4
    assert report["by_state"][v.FAILED] == 1
    fixable = report["by_state"][v.UNVERIFIED] + report["by_state"][v.STALE]
    assert fixable == 3
    assert fixable > report["by_state"][v.FAILED]


def test_substantiation_is_claim_weighted_not_project_averaged(projects):
    """A project with one verified claim must not count the same as one with ten."""
    report = v.cohort_report(projects, TODAY)
    per_project = [v.profile(p, TODAY) for p in projects]
    naive = sum(p["claims_shown"] / p["claims_written"]
                for p in per_project) / len(per_project)
    assert report["substantiation_rate"] != round(naive, 4)
