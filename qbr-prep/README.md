# qbr-prep

Drafts an internal quarterly business review from HubSpot CRM data, open tickets, and product usage trends — risk-ranked, evidence-grounded, and **read-only**. The output is a local draft the operator reviews and circulates; the skill never sends, posts, or schedules anything.

> Model-facing instructions live in [`SKILL.md`](./SKILL.md). This README is for humans.

## What it does

- Computes per-account health flags with a script (`scripts/compute_flags.py`) — never by judgment — so flags are identical across runs and defensible in an exec room.
- Ranks the book: `at_risk` → `watch` → `healthy`, with `unknown` for accounts missing usage data.
- Surfaces expansion candidates (usage rising) and data-quality gaps (usage rows that match no CRM account, accounts with no usage).
- Writes a structured `qbr-<quarter>.md` draft, depth proportional to risk: flagged accounts get deep-dives; healthy accounts get one table row.

## Example prompts

These trigger the skill (they're the repo's eval cases):

```
Put together the Q2 2026 QBR for Thursday's exec review.
```
```
Which accounts should I be worried about this quarter?
```
```
Draft the quarterly review but only for accounts owned by jordan.
```

## Sample output

A local `qbr-Q2-2026.md`:

```markdown
> DRAFT — review before circulating

# Quarterly Business Review — Q2 2026

## Executive summary
(What changed this quarter, the 2-3 decisions this review should prompt,
total book health in one paragraph.)

## Portfolio snapshot
(Flag counts; accounts by flag with owner, ARR, renewal date. At-risk first.)

## At-risk accounts
(Per account: the flag's evidence — verbatim from flags.json — then the
story from notes, open tickets, renewal exposure, one suggested next step.)

## Expansion signals
## Watch list
## Insufficient data
## Ticket themes
## Usage overview
## Appendix: methodology
(The exact thresholds used, the quarter boundaries, and the data sources
for this run.)
```

## Try it with no CRM (bundled fixtures)

`assets/fixtures/` ships a fictional 25-account dataset so you can run the skill end-to-end with no HubSpot or BigQuery connection. Compute the flags directly:

```bash
python scripts/compute_flags.py \
  --accounts assets/fixtures/hubspot_accounts.json \
  --tickets  assets/fixtures/hubspot_tickets.csv \
  --usage    assets/fixtures/usage.csv \
  --quarter-end 2026-06-30 --out flags.json
```

Expected: 2 at_risk, 5 watch, 16 healthy, 1 unknown, 2 expansion candidates; `beacon-analytics` flagged insufficient-data (no usage rows); `quill-legal` surfaced as a usage row with no matching CRM account.

Then ask Claude: *"Put together the Q2 2026 QBR — the data is in `assets/fixtures/`."*

## Install

**Claude Code:**
```bash
cp -r qbr-prep ~/.claude/skills/qbr-prep
# or for a single project:
cp -r qbr-prep .claude/skills/qbr-prep
```
Start a new session. Claude loads the `name` + `description` at startup and the rest on demand.

**claude.ai:** upload the `qbr-prep/` folder via **Settings → Capabilities → Skills**.

## Data it expects

Four normalized files (the skill only consumes these):

| File | Shape |
|---|---|
| `accounts.json` | `[{account_id, name, owner, arr, renewal_date, last_activity_date, open_expansion_deal}]` |
| `tickets.csv` | `account_id, created_date, priority, status, subject` |
| `usage.csv` | `account_id, account_name, week_start, active_users, key_events` |
| `notes.json` | `[{account_id, timestamp, author, body}]` |

Get them three ways: local files (fixtures/prior export), HubSpot live (see [`references/hubspot-recipes.md`](./references/hubspot-recipes.md)), or usage live via BigQuery/CSV ([`references/usage-sources.md`](./references/usage-sources.md)). The join key is a manifest-authored slug written to both the HubSpot `demo_account_id` property and the usage `account_id` column.

## Config

`scripts/compute_flags.py` carries these defaults — pass CLI overrides or edit both the script and your invocation to keep them in sync.

| Threshold | Default | Meaning |
|---|---|---|
| `usage_drop_pct` | 20 | QoQ avg weekly-active-user decline → "usage down" |
| `usage_rise_pct` | 20 | QoQ rise → expansion candidate |
| `ticket_rise_pct` | 50 | QoQ ticket-volume increase → spike |
| `ticket_spike_min` | 2 | Min tickets this quarter to count a spike |
| `crm_silence_days` | 30 | Days without a CRM touch → silence |

## Guardrails

These are commitments the skill makes — breaking them silently is worse than failing loudly:

- **Read-only.** Never creates, updates, or deletes CRM records; BigQuery access is SELECT-only.
- **Never auto-sent.** Output is local files — no email, Slack, post, or schedule, even when those tools are available.
- **No secrets.** Never reads or echoes `.env`, tokens, or credentials.
- **Placeholder discipline.** Examples and docs use fictional data only.

## Requirements

Python 3 (stdlib only — `compute_flags.py` has no third-party dependencies). A HubSpot connection is optional (only for live CRM pulls); the bundled fixtures need nothing.

## License

MIT — see the repo [`LICENSE`](../LICENSE).