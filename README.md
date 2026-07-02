# PromptMetrics Skills

A monorepo of [Claude Agent Skills](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/overview), each in its own folder with a model-facing `SKILL.md` and a human-facing `README.md`. MIT-licensed — use, fork, and ship.

## Skills

| Skill | What it does | Folder |
|---|---|---|
| **qbr-prep** | Drafts an internal QBR from HubSpot CRM data, open tickets, and product usage — risk-ranked, evidence-grounded, read-only. | [`./qbr-prep/`](./qbr-prep/) |

> Adding a skill? See [`CONTRIBUTING.md`](./CONTRIBUTING.md).

## Install a skill (Claude Code)

Each skill folder is self-contained. To install one:

```bash
# Clone
git clone https://github.com/promptmetrics/skills.git

# Copy (or symlink) the skill into your Claude skills directory
cp -r skills/qbr-prep ~/.claude/skills/qbr-prep
# or, for a single project:
cp -r skills/qbr-prep .claude/skills/qbr-prep
```

Restart Claude Code (or start a new session). The skill loads automatically — Claude reads only the `name` + `description` from `SKILL.md` at startup and pulls the rest on demand, so installed skills cost almost no context until you trigger them.

## Install on claude.ai

Upload the skill folder via **Settings → Capabilities → Skills** on claude.ai. See the [Agent Skills guide](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/quickstart).

## Repo layout

```
skills/
├── README.md            ← you are here (index)
├── LICENSE              ← MIT
├── CONTRIBUTING.md      ← how to add a skill
└── qbr-prep/
    ├── SKILL.md         ← for Claude (frontmatter + workflow)
    ├── README.md        ← for humans (what it does, install, examples)
    ├── scripts/         ← executable helpers (run, not read, into context)
    ├── references/      ← loaded by Claude only when needed
    ├── assets/fixtures/ ← sample data so you can try it with no CRM
    └── evals/           ← expected-behavior cases
```

The `SKILL.md` / `README.md` split is deliberate: `SKILL.md` is optimized for the model (trigger description, workflow, guardrails); `README.md` is optimized for a human browsing GitHub (examples, install, before/after). GitHub renders each folder's `README.md` automatically, so every skill gets its own landing page.

## License

MIT — see [`LICENSE`](./LICENSE). Each skill folder inherits the repo license unless it declares otherwise.