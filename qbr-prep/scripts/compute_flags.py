#!/usr/bin/env python3
"""
compute_flags.py — deterministic health-flag computation for qbr-prep.

Why this script exists: risk flags must be consistent quarter-over-quarter and
defensible in an exec room. The model narrates around these flags; it never
assigns them. Same inputs always produce same flags.

Inputs are the NORMALIZED files (see SKILL.md "Normalized data layer"):
  accounts.json  [{account_id, name, owner, arr, renewal_date,
                   last_activity_date, open_expansion_deal}]
  tickets.csv    account_id, created_date, priority, status, subject
  usage.csv      account_id, account_name, week_start, active_users, key_events

Usage:
  python compute_flags.py --accounts accounts.json --tickets tickets.csv \
      --usage usage.csv --quarter-end 2026-06-30 [--out flags.json]

Output (stdout or --out): JSON with per-account flag, evidence, metrics,
plus data-quality findings (accounts missing usage, usage rows missing accounts).
"""

import argparse
import csv
import json
import sys
from datetime import date, timedelta

# ── Config: thresholds ──────────────────────────────────────────────
# These MUST mirror the config block at the top of SKILL.md. If you tune
# them there, tune them here (or pass CLI overrides).
USAGE_DROP_PCT = 20      # QoQ avg active_users decline that counts as "usage down"
USAGE_RISE_PCT = 20      # QoQ rise that marks an expansion candidate
TICKET_RISE_PCT = 50     # QoQ ticket-volume increase that counts as a spike
TICKET_SPIKE_MIN = 2     # min tickets this quarter for a spike (avoids 0->1 noise)
CRM_SILENCE_DAYS = 30    # days without CRM activity that counts as silence
HIGH_PRIORITIES = {"HIGH", "P1"}  # ticket priorities treated as high


def parse_date(s):
    return date.fromisoformat(str(s).strip()[:10])


def quarter_bounds(quarter_end):
    """Return ((q_prev_start, q_prev_end), (q_cur_start, q_cur_end))."""
    qe = quarter_end
    q_cur_start = date(qe.year, qe.month - 2, 1)
    q_prev_end = q_cur_start - timedelta(days=1)
    q_prev_start = date(q_prev_end.year, q_prev_end.month - 2, 1)
    return (q_prev_start, q_prev_end), (q_cur_start, qe)


def pct_change(prev, cur):
    if prev == 0:
        return None  # undefined; handled by callers
    return (cur - prev) / prev * 100.0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--accounts", required=True)
    ap.add_argument("--tickets", required=True)
    ap.add_argument("--usage", required=True)
    ap.add_argument("--quarter-end", required=True)
    ap.add_argument("--out")
    ap.add_argument("--usage-drop-pct", type=float, default=USAGE_DROP_PCT)
    ap.add_argument("--usage-rise-pct", type=float, default=USAGE_RISE_PCT)
    ap.add_argument("--ticket-rise-pct", type=float, default=TICKET_RISE_PCT)
    ap.add_argument("--crm-silence-days", type=int, default=CRM_SILENCE_DAYS)
    args = ap.parse_args()

    qe = parse_date(args.quarter_end)
    (p_start, p_end), (c_start, c_end) = quarter_bounds(qe)

    with open(args.accounts) as f:
        accounts = json.load(f)
    acct_ids = {a["account_id"] for a in accounts}

    # Tickets per account per quarter
    tickets = {}
    with open(args.tickets, newline="") as f:
        for row in csv.DictReader(f):
            tickets.setdefault(row["account_id"], []).append(row)

    # Usage per account per quarter (mean weekly active_users)
    usage_prev, usage_cur, usage_accounts = {}, {}, set()
    with open(args.usage, newline="") as f:
        for row in csv.DictReader(f):
            aid = row["account_id"]
            usage_accounts.add(aid)
            ws = parse_date(row["week_start"])
            au = float(row["active_users"])
            if p_start <= ws <= p_end:
                usage_prev.setdefault(aid, []).append(au)
            elif c_start <= ws <= c_end:
                usage_cur.setdefault(aid, []).append(au)

    results, no_usage, usage_only = {}, [], sorted(usage_accounts - acct_ids)

    for a in accounts:
        aid = a["account_id"]
        evidence, metrics = [], {}

        # ── Usage QoQ ──
        prev_rows, cur_rows = usage_prev.get(aid), usage_cur.get(aid)
        usage_down = usage_up = False
        if not prev_rows or not cur_rows:
            no_usage.append(aid)
            metrics["usage_qoq_pct"] = None
            evidence.append("No usage data available — treat as unknown, not healthy")
        else:
            prev_avg = sum(prev_rows) / len(prev_rows)
            cur_avg = sum(cur_rows) / len(cur_rows)
            delta = pct_change(prev_avg, cur_avg)
            metrics["usage_qoq_pct"] = round(delta, 1)
            metrics["avg_weekly_active_users"] = {
                "prev_quarter": round(prev_avg, 1), "this_quarter": round(cur_avg, 1)}
            if delta <= -args.usage_drop_pct:
                usage_down = True
                evidence.append(
                    f"Avg weekly active users down {abs(round(delta,1))}% QoQ "
                    f"({round(prev_avg,1)} → {round(cur_avg,1)})")
            elif delta >= args.usage_rise_pct:
                usage_up = True
                evidence.append(
                    f"Avg weekly active users up {round(delta,1)}% QoQ "
                    f"({round(prev_avg,1)} → {round(cur_avg,1)})")

        # ── Tickets QoQ ──
        rows = tickets.get(aid, [])
        prev_t = [t for t in rows if p_start <= parse_date(t["created_date"]) <= p_end]
        cur_t = [t for t in rows if c_start <= parse_date(t["created_date"]) <= c_end]
        open_high = [t for t in cur_t + prev_t
                     if t["status"].strip().lower() == "open"
                     and t["priority"].strip().upper() in HIGH_PRIORITIES]
        metrics["tickets"] = {"prev_quarter": len(prev_t), "this_quarter": len(cur_t),
                              "open_high_priority": len(open_high)}
        ticket_spike = False
        if len(cur_t) >= TICKET_SPIKE_MIN:
            if len(prev_t) == 0 or pct_change(len(prev_t), len(cur_t)) >= args.ticket_rise_pct:
                ticket_spike = True
                evidence.append(
                    f"Ticket volume up: {len(prev_t)} last quarter → {len(cur_t)} this quarter")
        if open_high:
            evidence.append(
                f"{len(open_high)} open high-priority ticket(s): "
                + "; ".join(t["subject"] for t in open_high))

        # ── CRM silence ──
        silence_days = (qe - parse_date(a["last_activity_date"])).days
        metrics["days_since_last_crm_activity"] = silence_days
        crm_silent = silence_days >= args.crm_silence_days
        if crm_silent:
            evidence.append(
                f"No CRM activity in {silence_days} days "
                f"(last touch {a['last_activity_date']})")

        # ── Flag rules (mirror SKILL.md config block) ──
        usage_missing = not prev_rows or not cur_rows
        if usage_down and (open_high or ticket_spike):
            flag = "at_risk"
        elif usage_down or crm_silent or ticket_spike:
            flag = "watch"
        elif usage_missing:
            # Absence of data is not health. Without usage we cannot clear
            # this account — report it as unknown, never as healthy.
            flag = "unknown"
        else:
            flag = "healthy"

        # Expansion candidacy is quantitative here; the model confirms context
        # (open expansion deal, or expansion language in notes) before reporting
        # it as a signal — see SKILL.md.
        expansion_candidate = usage_up
        if usage_up and a.get("open_expansion_deal"):
            evidence.append("Open expansion deal in CRM")

        results[aid] = {
            "name": a["name"], "owner": a.get("owner"), "arr": a.get("arr"),
            "renewal_date": a.get("renewal_date"), "flag": flag,
            "expansion_candidate": expansion_candidate,
            "evidence": evidence, "metrics": metrics,
        }

    out = {
        "quarter_end": str(qe),
        "quarters": {"previous": [str(p_start), str(p_end)],
                     "current": [str(c_start), str(c_end)]},
        "thresholds": {"usage_drop_pct": args.usage_drop_pct,
                       "usage_rise_pct": args.usage_rise_pct,
                       "ticket_rise_pct": args.ticket_rise_pct,
                       "ticket_spike_min": TICKET_SPIKE_MIN,
                       "crm_silence_days": args.crm_silence_days},
        "accounts": results,
        "data_quality": {"accounts_missing_usage": sorted(set(no_usage)),
                         "usage_rows_without_account": usage_only},
        "summary": {f: sum(1 for r in results.values() if r["flag"] == f)
                    for f in ("at_risk", "watch", "healthy", "unknown")},
    }
    out["summary"]["expansion_candidates"] = sum(
        1 for r in results.values() if r["expansion_candidate"])

    text = json.dumps(out, indent=2)
    if args.out:
        with open(args.out, "w") as f:
            f.write(text)
    else:
        sys.stdout.write(text + "\n")


if __name__ == "__main__":
    main()
