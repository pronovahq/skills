# HubSpot fetch recipes

The skill core never talks to HubSpot directly — it consumes the normalized
files defined in SKILL.md. This file documents how to produce them. Two
paths; pick based on environment.

## Path A (default, Claude Code): hubspot-claude CLI

Requires the [hubspot-claude](https://github.com/iiizzzyyy/hubspot-claude)
plugin installed with portal auth configured. All calls below are **reads**:
they return JSON directly and never create a pending write — do not call
`approve` for any reason in this skill.

Discover exact tool names with `"${CLAUDE_PLUGIN_ROOT}/bin/hubspot" tools list`
(the registry is the source of truth). The objects you need:

| Normalized field | HubSpot object / property |
|---|---|
| `account_id` | company property `demo_account_id` (or the property named in the SKILL.md config `id_mapping`) |
| `name`, `owner`, `arr` | company `name`, `hubspot_owner_id` (resolve to owner name), renewal deal `amount` |
| `renewal_date` | renewal deal `closedate` |
| `last_activity_date` | company `notes_last_updated` / latest engagement timestamp |
| `open_expansion_deal` | any open deal on the company that is not the renewal |
| tickets | ticket `subject`, `hs_ticket_priority`, `createdate`, pipeline stage → `status` (open/closed) |
| notes | engagement notes: `hs_note_body`, `hs_timestamp`, associated company |

Paginate company lists (portals >100 companies) and fetch engagements
per-company. Write the results into the four normalized files, then return
to SKILL.md step 3.

## Path B (Cowork / claude.ai): HubSpot MCP connector

hubspot-claude is local-execution (SessionStart hook provisions a venv) and
does not run in Cowork. Use the official HubSpot MCP connector instead: the
same objects — companies, deals, tickets, engagements — via MCP tool calls,
mapped to the same normalized fields per the table above. Read-only: use
only list/get/search tools, never create/update ones.

## Both paths

- If the `id_mapping` property is missing on companies, fall back to company
  domain as the join key and record that in the report's methodology
  appendix — the exec should know how accounts were matched.
- Companies with no tickets or no notes are normal; emit them with empty
  entries, don't skip them.
