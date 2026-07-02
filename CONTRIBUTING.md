# Contributing a Skill

Thanks for adding a skill! Each skill lives in its own folder at the repo root and follows the [Anthropic Agent Skills best practices](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices).

## Folder layout

```
your-skill/
├── SKILL.md        ← for Claude: YAML frontmatter + workflow (model-optimized)
├── README.md       ← for humans: what it does, install, 2-3 example prompts
├── scripts/        ← executable helpers (optional)
├── references/     ← detail docs Claude loads on demand (optional)
├── assets/         ← sample data, fixtures (optional)
└── evals/          ← expected-behavior cases (optional but encouraged)
```

`SKILL.md` and `README.md` are both required and **must not be merged**. `SKILL.md` is loaded into the model's context when the skill triggers — keep it lean. `README.md` is for a human browsing GitHub — examples, screenshots, install steps. Stuffing a README into `SKILL.md` wastes Claude's context; a `SKILL.md` doubling as docs reads poorly to humans.

## SKILL.md rules (from the Anthropic spec)

YAML frontmatter — two required fields:

- **`name`**: ≤64 chars, lowercase letters / numbers / hyphens only, no XML tags, no reserved words (`anthropic`, `claude`). Gerund form preferred (`processing-pdfs`); noun phrases acceptable (`pdf-processing`). Avoid vague names (`helper`, `utils`).
- **`description`**: ≤1024 chars, non-empty, no XML tags. **Third person** ("Drafts a QBR…", never "I draft…" / "You can use this…"). Say **what** it does **and when** to use it, with specific trigger terms — Claude uses this alone to pick the skill from 100+ candidates.

Body:

- Keep under **500 lines**. Move detail into `references/` and link to it (one level deep — don't nest references that reference other references).
- Use **forward slashes** in all paths (`scripts/foo.py`, never `scripts\foo.py`).
- Point to scripts as "run X" (execute) vs "see X" (read as reference) explicitly.
- Prefer a specific script over asking Claude to generate code for fragile/deterministic steps.

## README.md rules

Example-driven beats description-heavy: **2–3 real prompts that trigger the skill** outweigh paragraphs of prose. Include:

- One-line "what it does" (keep this consistent with `SKILL.md`'s `description` — see drift note below).
- Install (Claude Code copy path + claude.ai upload).
- 2–3 example prompts + a short sample of the output.
- Config / data sources / guardrails, if relevant.
- License pointer (MIT, repo root).

## The drift rule

**Don't let `README.md` and `SKILL.md` descriptions drift apart.** When you change what the skill does or when it triggers, update the `description` in `SKILL.md` *and* the one-liner in `README.md` in the same commit. This is the most common maintenance slip in skill repos.

## Before you submit

- [ ] `SKILL.md` frontmatter `name` + `description` follow the rules above
- [ ] `SKILL.md` body <500 lines, forward-slash paths, references one level deep
- [ ] `README.md` present, example-driven, install steps included
- [ ] Descriptions in `SKILL.md` and `README.md` agree
- [ ] No secrets, real customer data, or internal IDs in `assets/` or examples — fictional only
- [ ] At least 3 `evals/` cases if the skill does non-trivial work
- [ ] Add your skill to the index table in the root [`README.md`](./README.md)

## License

By contributing you agree your work is licensed MIT (see [`LICENSE`](../LICENSE)).