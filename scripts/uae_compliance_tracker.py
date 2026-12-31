#!/usr/bin/env python3
"""
UAE & MENA Web3 Regulatory Deadline Tracker CLI

Zero-dependency Python 3 operator utility for tracking statutory compliance
milestones across UAE virtual asset regulators (MoF CARF, Federal CMA, VARA,
DFSA, ADGM FSRA, and CBUAE).

Examples:
    python3 scripts/uae_compliance_tracker.py
    python3 scripts/uae_compliance_tracker.py --jurisdiction carf --format markdown
    python3 scripts/uae_compliance_tracker.py --as-of 2027-01-01 --window-days 60
    python3 scripts/uae_compliance_tracker.py --format json
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import sys
from typing import Any, Dict, List


MILESTONES: List[Dict[str, Any]] = [
    {
        "id": "UAE-CBUAE-2026-09",
        "date": "2026-09-16",
        "jurisdiction": "CBUAE",
        "instrument": "Federal Decree-Law No. 6 of 2025",
        "title": "Central Bank transitional compliance window closed",
        "scope": "Licensed banks and payment token/value-preservation providers outside DIFC/ADGM",
        "action": "Confirm payment-vs-investment token classification and CBUAE licensing perimeter",
        "penalty_note": "Subject to CBUAE administrative and licensing enforcement",
        "source": "https://www.icon.partners/post/uae-cma-crypto-framework-what-the-1-january-2027-regularisation-date-means",
    },
    {
        "id": "UAE-CARF-2026-12",
        "date": "2026-12-31",
        "jurisdiction": "CARF",
        "instrument": "UAE Ministry of Finance CARF Readiness Circular (Oct 2026)",
        "title": "RCASP readiness & scope self-assessment deadline",
        "scope": "Exchanges, brokers, OTC desks, and crypto ATM operators active in the UAE",
        "action": "Confirm RCASP status, audit KYC/tax-residency capture flows, and review record-keeping",
        "penalty_note": "CRS-aligned sanctions expected (AED 50,000 late report; AED 250,000 intentional breach)",
        "source": "https://www.simmons-simmons.com/en/publications/cmvquoyaw001iukzgvtx6jyf3/uae-crypto-asset-reporting-framework-readiness-circular",
    },
    {
        "id": "UAE-CARF-2027-01",
        "date": "2027-01-01",
        "jurisdiction": "CARF",
        "instrument": "OECD CARF / Federal Decree No. 60 of 2026",
        "title": "UAE CARF go-live: tax self-certification required for new users",
        "scope": "All UAE Reporting Crypto-Asset Service Providers (RCASPs)",
        "action": "Collect and validate tax residency self-certifications at onboarding for all new accounts; log swaps and unhosted wallet transfers",
        "penalty_note": "Expected AED 50,000 to AED 250,000 penalties plus potential license suspension",
        "source": "https://primexbt.com/news/uae-targets-jan-1-2027-start-for-crypto-tax-reporting-by-exchanges/",
    },
    {
        "id": "UAE-CMA-2027-01",
        "date": "2027-01-01",
        "jurisdiction": "CMA",
        "instrument": "Federal Decree-Law No. 33 of 2025 (Articles 83 & 85)",
        "title": "Federal CMA virtual asset regularisation deadline",
        "scope": "Mainland UAE and non-financial free zone virtual asset entities (excludes DIFC/ADGM)",
        "action": "Complete status regularisation, remove prohibited privacy/algorithmic tokens, verify CMA token admission, and confirm UAE-resident key functions",
        "penalty_note": "Criminal penalties up to AED 250M for unlicensed virtual asset activity",
        "source": "https://amlzone.com/blog/cma-vasp-requirements",
    },
    {
        "id": "UAE-CMA-2027-02",
        "date": "2027-02-13",
        "jurisdiction": "CMA",
        "instrument": "CMA Decision No. 4/R.M/2026",
        "title": "Business Regulation & Alternative Trading System (ATS) module compliance",
        "scope": "Full CMA license holders operating virtual asset dealing, custody, or ATS venues",
        "action": "Align cybersecurity risk management, 6-year record-keeping, suitability checks, and 10%/30%/50% change-of-control NOC controls",
        "penalty_note": "CMA intervention, restructuring, or enforcement sanctions",
        "source": "https://www.dentons.com/en/insights/alerts/2026/june/25/a-new-crypto-rulebook-for-the-uae",
    },
    {
        "id": "UAE-CARF-2027-12",
        "date": "2027-12-31",
        "jurisdiction": "CARF",
        "instrument": "UAE Ministry of Finance CARF Circular",
        "title": "Pre-existing user tax self-certification remediation deadline",
        "scope": "All UAE RCASPs holding accounts opened prior to 2027-01-01",
        "action": "Obtain and verify tax residency declarations for 100% of pre-existing reportable customers within 12 months of go-live",
        "penalty_note": "Account restriction and CRS-aligned non-compliance fines",
        "source": "https://www.simmons-simmons.com/en/publications/cmvquoyaw001iukzgvtx6jyf3/uae-crypto-asset-reporting-framework-readiness-circular",
    },
    {
        "id": "UAE-CARF-2028-06",
        "date": "2028-06-30",
        "jurisdiction": "CARF",
        "instrument": "UAE Ministry of Finance CARF Circular",
        "title": "First annual CARF report (or nil return) due for 2027 reporting period",
        "scope": "All registered UAE RCASPs (including zero-activity filers)",
        "action": "Submit 2027 XML/schema report or nil return through the UAE MoF reporting portal",
        "penalty_note": "Expected AED 50,000 fine for late or missing filing",
        "source": "https://primexbt.com/news/uae-targets-jan-1-2027-start-for-crypto-tax-reporting-by-exchanges/",
    },
    {
        "id": "UAE-CARF-2028-09",
        "date": "2028-09-01",
        "jurisdiction": "CARF",
        "instrument": "OECD CARF Multilateral Competent Authority Agreement (MCAA)",
        "title": "First automatic cross-border CARF information exchange by UAE",
        "scope": "UAE tax authority exchanging 2027 records with participating CARF jurisdictions",
        "action": "Ensure dispute, data-correction, and audit-trail records match filed 2027 submissions",
        "penalty_note": "Cross-border audit scrutiny for inconsistent filings",
        "source": "https://www.simmons-simmons.com/en/publications/cmvquoyaw001iukzgvtx6jyf3/uae-crypto-asset-reporting-framework-readiness-circular",
    },
]

PERIMETER_NOTES: Dict[str, str] = {
    "CMA": "Federal mainland UAE & ordinary free zones (replaces legacy SCA virtual asset perimeter).",
    "VARA": "Dubai (excluding DIFC); remains competent Dubai regulator alongside federal CMA coordination.",
    "DFSA": "DIFC financial free zone (excluded from Federal Decree-Law No. 33 perimeter).",
    "FSRA": "ADGM financial free zone (excluded from Federal Decree-Law No. 33 perimeter).",
    "CBUAE": "Payment tokens, stored-value / payment instruments, and licensed banking rails.",
    "CARF": "Tax reporting overlay administered via UAE Ministry of Finance across covered RCASPs.",
}


def classify_status(days_left: int) -> str:
    if days_left < 0:
        return "PAST"
    if days_left == 0:
        return "DUE_TODAY"
    if days_left <= 45:
        return "IMMINENT"
    return "UPCOMING"


def evaluate_milestones(
    as_of: dt.date,
    jurisdiction: str = "all",
    window_days: int | None = None,
    include_past: bool = False,
) -> List[Dict[str, Any]]:
    results: List[Dict[str, Any]] = []
    target_jur = jurisdiction.upper()

    for item in MILESTONES:
        if target_jur != "ALL" and item["jurisdiction"].upper() != target_jur:
            continue
        due = dt.date.fromisoformat(item["date"])
        days_left = (due - as_of).days
        status = classify_status(days_left)

        if not include_past and days_left < 0:
            continue
        if window_days is not None and days_left > window_days:
            continue

        enriched = dict(item)
        enriched["days_left"] = days_left
        enriched["status"] = status
        results.append(enriched)

    results.sort(key=lambda r: (r["date"], r["id"]))
    return results


def render_table(rows: List[Dict[str, Any]], as_of: dt.date) -> str:
    lines = [
        f"UAE Web3 Regulatory Deadline Tracker (as of {as_of.isoformat()})",
        "=" * 92,
        f"{'DATE':<12} {'DAYS':>6}  {'STATUS':<10} {'JUR':<6} {'MILESTONE'}",
        "-" * 92,
    ]
    if not rows:
        lines.append("No matching milestones for the selected filter.")
        return "\n".join(lines)

    for r in rows:
        days_str = f"{r['days_left']:+d}d"
        lines.append(
            f"{r['date']:<12} {days_str:>6}  {r['status']:<10} {r['jurisdiction']:<6} {r['title']}"
        )
        lines.append(f"{'':<32} Action: {r['action']}")
    lines.append("-" * 92)
    lines.append("Note: Always verify statutory extensions directly against official regulator notices.")
    return "\n".join(lines)


def render_markdown(rows: List[Dict[str, Any]], as_of: dt.date) -> str:
    lines = [
        f"### UAE Web3 Regulatory Deadlines (as of `{as_of.isoformat()}`)",
        "",
        "| Date | Days | Status | Regime | Milestone | Required Action |",
        "| :--- | ---: | :--- | :--- | :--- | :--- |",
    ]
    for r in rows:
        lines.append(
            f"| {r['date']} | {r['days_left']:+d}d | `{r['status']}` | {r['jurisdiction']} | "
            f"[{r['title']}]({r['source']}) | {r['action']} |"
        )
    return "\n".join(lines)


def parse_args(argv: List[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Track statutory UAE & MENA Web3 regulatory deadlines (CARF, CMA, CBUAE)."
    )
    parser.add_argument(
        "--as-of",
        default=dt.date.today().isoformat(),
        help="Reference date in YYYY-MM-DD format (default: today).",
    )
    parser.add_argument(
        "--jurisdiction",
        default="all",
        choices=["all", "carf", "cma", "cbuae"],
        help="Filter milestones by regime (default: all).",
    )
    parser.add_argument(
        "--window-days",
        type=int,
        default=None,
        help="Only show milestones due within the next N days.",
    )
    parser.add_argument(
        "--include-past",
        action="store_true",
        help="Include past milestones in output.",
    )
    parser.add_argument(
        "--perimeter",
        action="store_true",
        help="Print UAE 5-regulator + CARF perimeter summary.",
    )
    parser.add_argument(
        "--format",
        default="table",
        choices=["table", "markdown", "json"],
        help="Output format (default: table).",
    )
    return parser.parse_args(argv)


def main(argv: List[str] | None = None) -> int:
    args = parse_args(argv or sys.argv[1:])
    try:
        as_of = dt.date.fromisoformat(args.as_of)
    except ValueError:
        print(f"Error: invalid --as-of date '{args.as_of}'. Expected YYYY-MM-DD.", file=sys.stderr)
        return 2

    rows = evaluate_milestones(
        as_of=as_of,
        jurisdiction=args.jurisdiction,
        window_days=args.window_days,
        include_past=args.include_past,
    )

    if args.format == "json":
        payload: Dict[str, Any] = {"as_of": as_of.isoformat(), "count": len(rows), "milestones": rows}
        if args.perimeter:
            payload["perimeter"] = PERIMETER_NOTES
        print(json.dumps(payload, indent=2))
    elif args.format == "markdown":
        print(render_markdown(rows, as_of))
    else:
        print(render_table(rows, as_of))
        if args.perimeter:
            print("\nUAE Regulatory Perimeter Reference:")
            for k, v in PERIMETER_NOTES.items():
                print(f"  - {k:<6}: {v}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
