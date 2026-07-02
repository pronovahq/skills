# Usage data sources

The skill needs the normalized usage table (weekly grain, two quarters of
history). Two shipped paths, one documented extension point.

## Default: BigQuery via MCP (SELECT-only)

Set `usage_source.bigquery_table` in the SKILL.md config to your
`project.dataset.table`. Run exactly this query shape — nothing else, no
DML/DDL, no temp tables. Adopters: adapt column names to your event schema,
keep the output shape identical.

```sql
SELECT
  account_id,
  account_name,
  week_start,
  active_users,
  key_events
FROM `{project.dataset.table}`
WHERE week_start >= DATE_SUB(DATE '{quarter_end}', INTERVAL 26 WEEK)
  AND week_start <= DATE '{quarter_end}'
ORDER BY account_id, week_start
```

If your table is event-level rather than pre-aggregated weekly, aggregate in
the query (GROUP BY account, DATE_TRUNC(week)) — but keep it a single
SELECT. The point of one templated query: an operator can read it once and
know exactly what touches the warehouse.

Save the result as `usage.csv` in the working folder, then return to
SKILL.md step 3.

## Fallback: CSV export

A file matching the normalized schema, dropped in the working folder:

```
account_id, account_name, week_start, active_users, key_events
```

Weekly grain (Monday `week_start`), ≥2 quarters of history. This is also
what the shipped fixtures use, so the whole skill is testable without a
warehouse.

## Extension point: other analytics sources

Amplitude, Pendo, Mixpanel, or another warehouse: produce the same
normalized CSV by whatever read-only means your connector offers, and note
the source in the report's methodology appendix. Nothing else in the skill
changes — that's the contract.

## Join key

`account_id` must match the CRM-side key (see SKILL.md config
`id_mapping`). Mismatches are surfaced in the report's "Insufficient data"
section — never silently dropped. ID mapping is the most common adaptation
adopters make; expect to touch it once during setup.
