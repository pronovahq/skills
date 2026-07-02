# PromptMetrics Skills

> A skill is a plain markdown file that tells Claude how to do a real task.

Don't take our word for it. Install one and watch it run. There's no demo. There's just the code.

## What's in here

Reference skills — free, MIT-licensed, and **unmaintained**. Use them, fork them, learn from them.

| Skill | What it does |
| --- | --- |
| [`qbr-prep.md`](./qbr-prep.md) | Draft a quarterly business review from CRM notes and usage data. |
| [`handoff-notes.md`](./handoff-notes.md) | Turn a closed deal into a clean sales-to-CS handoff: context, commitments, and the risks worth watching. |
| [`churn-signal.md`](./churn-signal.md) | Read account notes and surface at-risk accounts with the evidence, so a human decides what to do next. |

More coming. Contributions welcome — see [Contributing](#contributing).

## The human gate

Every skill in here keeps a human in the loop. The QBR skill ends with **"Never send."** The churn skill surfaces risk so *a human* decides what to do next. Skills draft, surface, and organize. They don't act on their own.

## Reference, or maintained

These skills are **reference, unmaintained**. A half-maintained skill that breaks is how reputations get damaged, and we won't do that to you or to us.

Want a skill maintained, supported, and customised to your stack? That lives in a paid engagement, or behind the [Operator Stack](https://www.promptmetrics.dev/operator-stack) paid tier.

A free skill that does most of a job isn't a lost sale. It's the proof. What a markdown file can't do — connect into your stack, govern who approves what, document the data flow, manage the change inside your team, build the human fluency to keep it running — is the part we sell.

## Using a skill

Each skill is a markdown file with YAML frontmatter (`name`, `description`, and a license line). To use one with Claude Code:

1. Copy the `.md` file into your skills directory (e.g. `~/.claude/skills/<skill-name>/SKILL.md`).
2. Invoke it from a Claude Code session: `/skill-name` (or let Claude pick it up from the description).

That's it. Read the file first — it's plain markdown, you can see exactly what it tells Claude to do.

## Contributing

These are reference skills, not a maintained product. Forks, fixes, and new skills are welcome — open an issue or a pull request. If you're proposing a new skill, keep the human gate: it should draft, surface, or organize, not act unsupervised.

## License

MIT. See [LICENSE](./LICENSE).