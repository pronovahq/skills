# PromptMetrics Skills

[PromptMetrics](https://www.promptmetrics.dev) is a Berlin studio for governed AI workflows and human oversight — "the open prompt registry." This repo is the open half of that work: reference [Claude Agent Skills](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/overview) published as plain markdown, MIT-licensed, free to install and read.

> **There's no demo. There's just the code.** Read the code first. Talk to us when you're ready.

## Why we open-source this

A skill is a plain markdown file that tells Claude how to do a real task. We give the skill away because a free skill that does most of a job isn't a lost sale — **it's the proof.** Vendors have oversold AI; operators are burned, and that wariness is well-earned. So instead of a pitch, we publish the working file and let you run it yourself.

What a markdown file *can't* do is the part we sell — connect into your stack, govern who approves what, document the data flow, manage the change inside your team, and build the human fluency to keep it running. The line is deliberate: **a half-maintained skill that breaks is how reputations get damaged, and we won't do that to you or to us.** These reference skills are free and MIT-licensed. Want a skill maintained, supported, and customised to your stack? That lives in a paid engagement, or behind the Operator Stack paid tier.

## The one rule every skill follows

**The agent drafts; a human reviews and decides.** Every skill here is read-only and never auto-sends, auto-posts, or auto-schedules anything. Output is local files you read before circulating. The human is always the gate.

## Skills

| Skill | What it does | Folder |
|---|---|---|
| **qbr-prep** | Drafts an internal QBR from HubSpot CRM data, open tickets, and product usage — risk-ranked, evidence-grounded, read-only. | [`./qbr-prep/`](./qbr-prep/) |

> Adding a skill? See [`CONTRIBUTING.md`](./CONTRIBUTING.md). Each skill folder has its own `README.md` (for humans) alongside its `SKILL.md` (for Claude) — GitHub renders it as a landing page.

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

Restart Claude Code (or start a new session). Claude reads only the `name` + `description` from `SKILL.md` at startup and pulls the rest on demand, so installed skills cost almost no context until you trigger them.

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

The `SKILL.md` / `README.md` split is deliberate: `SKILL.md` is optimized for the model (trigger description, workflow, guardrails); `README.md` is optimized for a human browsing GitHub (examples, install, before/after).

## License

MIT — see [`LICENSE`](./LICENSE). Each skill folder inherits the repo license unless it declares otherwise.

---

Built by [Izzy Aly](https://github.com/iiizzzyyy) at [PromptMetrics](https://github.com/promptmetrics).
