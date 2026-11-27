"""Rebuild docs/index.html from the verifier.  python src/build_docs.py"""
from __future__ import annotations

import sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
import verify as v  # noqa: E402

OUT = ROOT / "docs" / "index.html"
REPO = "https://github.com/f20220970-debug/newton-proof-of-work"
TODAY = date(2026, 11, 21)

STATE_LABEL = {
    v.VERIFIED: ("Verified", "ok"),
    v.FAILED: ("Failed", "bad"),
    v.UNVERIFIED: ("Unverified", "warn"),
    v.STALE: ("Stale", "warn"),
}


def main() -> int:
    projects = v.load_examples(ROOT / "examples")
    report = v.cohort_report(projects, TODAY)
    profiles = [v.profile(p, TODAY) for p in projects]

    cards = ""
    for prof in profiles:
        rows = "".join(
            f"<tr><td>{r.claim.text}</td>"
            f"<td><span class='chip {STATE_LABEL[r.state][1]}'>"
            f"{STATE_LABEL[r.state][0]}</span></td>"
            f"<td class='why'>{r.reason}</td></tr>"
            for r in prof["results"])
        cards += (
            f"<div class='panel'><div class='phead'>"
            f"<strong>{prof['title']}</strong>"
            f"<span class='muted'>Year {prof['year']} &middot; "
            f"{prof['claims_shown']} of {prof['claims_written']} claims shown"
            f"</span></div>"
            f"<table><tbody>{rows}</tbody></table></div>")

    fixable = report["by_state"][v.UNVERIFIED] + report["by_state"][v.STALE]
    withheld = report["claims_written"] - report["claims_shown"]

    html = f"""<!doctype html>
<html lang="en"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Proof of Work</title>
<style>
:root{{--bg:#fbfaf9;--panel:#fff;--ink:#17171a;--muted:#6a6a72;--line:#e7e4e0;
  --accent:#1f6f4a;--ok:#1f6f4a;--bad:#b4411f;--warn:#9a6b1f}}
@media (prefers-color-scheme:dark){{:root:not([data-theme="light"]){{
  --bg:#131318;--panel:#1c1c23;--ink:#eceaf0;--muted:#9b99a3;--line:#2b2b35;
  --accent:#6fcf97;--ok:#6fcf97;--bad:#e87f52;--warn:#e0b25e}}}}
:root[data-theme="dark"]{{--bg:#131318;--panel:#1c1c23;--ink:#eceaf0;--muted:#9b99a3;
  --line:#2b2b35;--accent:#6fcf97;--ok:#6fcf97;--bad:#e87f52;--warn:#e0b25e}}
*{{box-sizing:border-box}}
body{{margin:0;background:var(--bg);color:var(--ink);
  font:16px/1.65 ui-sans-serif,-apple-system,"Segoe UI",Inter,system-ui,sans-serif}}
.wrap{{max-width:880px;margin:0 auto;padding:48px 16px 80px}}
h1{{font-size:clamp(1.7rem,4.5vw,2.4rem);line-height:1.15;margin:0 0 8px;letter-spacing:-.025em}}
h2{{font-size:1.15rem;margin:46px 0 6px;letter-spacing:-.01em}}
.sub{{color:var(--muted);margin:0 0 6px}}
.lede{{color:var(--muted);max-width:64ch;margin:0 0 26px}}
.panel{{background:var(--panel);border:1px solid var(--line);border-radius:12px;
  padding:16px 18px;margin:12px 0;overflow-x:auto}}
.phead{{display:flex;flex-wrap:wrap;gap:8px;justify-content:space-between;
  align-items:baseline;margin-bottom:8px}}
.kpis{{display:grid;gap:12px;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));margin:24px 0}}
.kpi{{background:var(--panel);border:1px solid var(--line);border-radius:12px;padding:14px 16px}}
.kpi .n{{font-size:1.6rem;font-weight:650;letter-spacing:-.02em;font-variant-numeric:tabular-nums}}
.kpi .l{{color:var(--muted);font-size:.82rem;margin-top:2px}}
table{{width:100%;border-collapse:collapse;font-size:.9rem}}
th,td{{text-align:left;padding:8px 10px;border-bottom:1px solid var(--line);vertical-align:top}}
th{{color:var(--muted);font-weight:600;font-size:.76rem;text-transform:uppercase;letter-spacing:.05em}}
tbody tr:last-child td{{border-bottom:none}}
td.why{{color:var(--muted);font-size:.84rem}}
.chip{{display:inline-block;padding:1px 9px;border-radius:999px;font-size:.74rem;
  font-weight:650;letter-spacing:.02em;white-space:nowrap;border:1px solid currentColor}}
.chip.ok{{color:var(--ok)}} .chip.bad{{color:var(--bad)}} .chip.warn{{color:var(--warn)}}
.note{{font-size:.88rem;color:var(--muted);max-width:66ch}}
.muted{{color:var(--muted);font-size:.85rem}}
a{{color:var(--accent)}}
</style></head><body><div class="wrap">

<h1>Proof of Work</h1>
<p class="sub">Turning curriculum projects into evidence a recruiter can check</p>
<p class="lede">A project-first degree produces four years of real building. What reaches
a recruiter is a sentence they have no way to tell apart from the same sentence typed by
someone who did not build anything &mdash; so they discount all of it.</p>

<div class="kpis">
  <div class="kpi"><div class="n">{report['claims_written']}</div><div class="l">claims written across 3 projects</div></div>
  <div class="kpi"><div class="n">{report['claims_shown']}</div><div class="l">survive a check</div></div>
  <div class="kpi"><div class="n">{report['substantiation_rate'] * 100:.1f}%</div><div class="l">substantiation rate</div></div>
  <div class="kpi"><div class="n">{report['by_state'][v.FAILED]} of {withheld}</div><div class="l">withheld claims that are actually wrong</div></div>
</div>

<h2>Four states, because three would lie</h2>
<div class="panel">
<table><thead><tr><th>State</th><th>Meaning</th><th>Shown to a recruiter</th></tr></thead>
<tbody>
<tr><td><span class="chip ok">Verified</span></td><td>A check exists, evidence exists, the assertion holds at current HEAD</td><td><strong>Yes</strong></td></tr>
<tr><td><span class="chip bad">Failed</span></td><td>A check exists and the assertion does not hold</td><td>No</td></tr>
<tr><td><span class="chip warn">Unverified</span></td><td>No check attached, or the evidence has no such field</td><td>No</td></tr>
<tr><td><span class="chip warn">Stale</span></td><td>The assertion holds, but against a commit or a date that has moved on</td><td>No</td></tr>
</tbody></table>
</div>
<p class="note"><strong>Stale is separate on purpose.</strong> A green badge computed against a
commit that is no longer HEAD is the most misleading of the four, because it looks checked and
isn't. <strong>Unverified is separate too:</strong> a student writing &ldquo;production-grade
architecture&rdquo; is not lying, the claim is unfalsifiable &mdash; a different failure with a
different fix.</p>

<h2>Three projects from Newton's own curriculum</h2>
{cards}
<p class="note">Illustrative inputs chosen to exercise each state, not measurements of any real
cohort.</p>

<h2>The shape of what gets withheld is the finding</h2>
<div class="panel">
<table><thead><tr><th>Withheld claim</th><th>What it costs to fix</th></tr></thead><tbody>
<tr><td><span class="chip bad">Failed</span> &times; {report['by_state'][v.FAILED]} &mdash; 18% claimed, 11.2% measured</td><td>The claim was wrong. It goes.</td></tr>
<tr><td><span class="chip warn">Unverified</span> &times; {report['by_state'][v.UNVERIFIED]} &mdash; nothing attached</td><td>An afternoon</td></tr>
<tr><td><span class="chip warn">Stale</span> &times; {report['by_state'][v.STALE]} &mdash; evidence behind HEAD</td><td>One CI run</td></tr>
</tbody></table>
</div>
<p class="note">Of the {withheld} claims withheld, <strong>{report['by_state'][v.FAILED]} is
actually wrong</strong> and <strong>{fixable} are unchecked or stale</strong>. That makes this a
workflow product, not an integrity product &mdash; make attaching a check the path of least
resistance and most of the gap closes on its own. The roadmap follows from which of those two
it is.</p>

<h2>The metric, and the one that guards it</h2>
<p class="note"><strong>Substantiation rate</strong> is verified claims &divide; claims written,
claim-weighted rather than averaged per project, so a student with one verified claim cannot
count the same as one with ten. A test asserts that, because it is the kind of definition that
drifts quietly.</p>
<p class="note"><strong>The counter-metric is claims written per project.</strong> If students
respond by writing fewer, safer claims, the substantiation rate rises while the product gets
worse.</p>

<h2>Newton already buys this, one level up</h2>
<p class="note">The 2026 internship report is attributed to Sorab S. Engineer &amp; Co. and the
2025 report to B2K Analytics. An institution that pays for third-party assurance on its own
placement numbers has already conceded the principle: an outcome claim is worth what its
verification is worth. Nothing does this at the level of the individual project, which is where
a project-first curriculum actually competes.</p>

<p class="note" style="margin-top:40px">
Built for a Newton School Product Intern application by Pavitra Seth. &middot;
<a href="{REPO}/blob/main/reports/prd.md">PRD</a> &middot;
<a href="{REPO}/blob/main/src/verify.py">Verifier</a> &middot;
<a href="{REPO}/blob/main/tests/test_verify.py">13 tests</a> &middot;
<a href="{REPO}">Repository</a>
</p>
</div></body></html>"""

    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(html)
    print("wrote", OUT)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
