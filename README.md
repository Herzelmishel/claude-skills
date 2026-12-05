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

### `dev-team-lead` (build prompt only, not built yet)
A cost-tuned dev team for Claude Code on top of the ECC plugin's skills: Opus 5.5 leads,
Sonnet 5.5 members do most of the work, Haiku 5.5 runners do mechanical work, and
Fable 5.2 is a rarely-called read-only advisor.

- `BUILD-PROMPT.md` — the prompt that researches, then builds the skill and agent files

## Install

Copy or symlink a skill into your Claude Code skills directory:

```bash
git clone https://github.com/Herzelmishel/claude-skills.git
ln -s "$PWD/claude-skills/shopline-operator" ~/.claude/skills/shopline-operator
```

## License

MIT — see [LICENSE](LICENSE).
