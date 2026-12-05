# claude-skills

Custom [Claude Code](https://claude.com/claude-code) skills by **Herzelmishel**.

A *skill* is a directory with a `SKILL.md` (YAML frontmatter + playbook) plus optional
`references/` docs and `scripts/`. Claude loads it automatically when the task matches
the skill's `description`, or you can invoke it as `/<skill-name>`.

## Skills

### `shopline-operator`
Operate a **SHOPLINE** store (shopline.com / myshopline.com) like a seasoned merchant:
add/bulk-import products, build collections, fix inventory, discounts, payments/shipping/
taxes/markets, themes, sales channels, and the Admin API / CLI.

- `SKILL.md` — entry playbook: first moves, hard limits, top traps, tool index
- `references/admin-capabilities.md` — every admin module with exact limits (cited)
- `references/api-cli-themes.md` — Admin/Storefront API, OAuth/scopes, CLI, themes, webhooks, rate limits
- `references/product-import.md` — the 50-column product CSV template + the traps that bite
- `references/playbooks.md` — connect, bulk-add catalog, build collections, fix stock, launch checklist, safety
- `scripts/build_products_csv.py` — products JSON → SHOPLINE import CSV
- `scripts/complete_products_csv.py` — fill blank product fields realistically
- `scripts/seed_products_api.py` — create products via the Admin REST API

### `dev-team-lead`
A cost-tuned, test-first dev team for Claude Code on top of the
[ECC plugin](https://github.com/affaan-m/ECC)'s skills. The main session is the lead
(meant for Opus 5.5): it plans, delegates and verifies. Sonnet 5.5 members do most of the
work with mandatory TDD, Haiku 5.5 runners do mechanical work, and Fable 5.2 is a
rarely-called read-only advisor. Tasks are sized S/M/L so small jobs spawn no agents.

- `SKILL.md` — the lead's playbook: TDD rule, cost rules, tiers and budgets, routing, flow, roster, report format
- `skill-map.md` — which ECC skill or agent to use on which trigger, and what not to use
- `agents/team-member.md` — Sonnet member, test-first
- `agents/team-runner.md` — Haiku runner, exact instructions only
- `agents/team-advisor.md` — Fable advisor, read-only
- `BUILD-PROMPT.md` — the prompt these files were built from

Requires the ECC plugin; `skill-map.md` points at ECC 2.2.3 paths, so adjust them to your
installed version. Optional: [graphify](https://pypi.org/project/graphifyy/) for graph
queries. The agents go in a different folder from the skill:

```bash
ln -s "$PWD/claude-skills/dev-team-lead" ~/.claude/skills/dev-team-lead
```

```bash
mkdir -p ~/.claude/agents && cp claude-skills/dev-team-lead/agents/team-*.md ~/.claude/agents/
```

Then start a new session and run `/dev-team-lead <task>`.

To use the team for every coding task instead of calling it by hand, add this line to
`~/.claude/CLAUDE.md` (it applies from the next session):

```text
- **dev-team-lead**: for ANY task that writes or changes code, tests or config (features, fixes, refactors, scripts), invoke it first (also `/dev-team-lead`). It classifies the task: tier S jobs are done directly with no extra agents, larger ones go to the team (`team-member`, `team-runner`, `team-advisor`). Not for non-code work (writing, research, outreach, docs-only edits).
```

## Install

Copy or symlink a skill into your Claude Code skills directory:

```bash
git clone https://github.com/Herzelmishel/claude-skills.git
ln -s "$PWD/claude-skills/shopline-operator" ~/.claude/skills/shopline-operator
```

## License

MIT — see [LICENSE](LICENSE).
