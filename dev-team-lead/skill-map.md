# Skill map

Read this only when a trigger applies. ECC skills live at
`~/.claude/plugins/cache/ecc/ecc/2.2.3/skills/<name>/SKILL.md`; put that full path in the
brief, with the section to read. At most 3 skills per brief.

| Trigger | Skill or agent | Who | Restriction |
|---|---|---|---|
| Any code change (always) | `tdd-workflow`, sections "Step 3: Run Tests (They Should Fail)" to "Step 6: Refactor" | Member; lead for tier S | No git checkpoints, no evidence file. The cycle is already in `team-member.md`; name the skill only when a member needs detail. |
| Member stuck on how to test something | `ecc:tdd-guide` agent | Subagent | Counts against the spawn budget. |
| `graphify-out/graph.json` exists | `graphify query "<question>" --budget 800` | Runner (exact command in brief), lead | Query only. Never build or update a graph without the user's approval. |
| No graph, tier L, unfamiliar repo | Suggest building a graph; else `codebase-onboarding` | Lead asks the user; runner summarises | Summary only. Do not write `CLAUDE.md`. |
| New functionality that may already exist | `search-first` | Lead or member | — |
| Unfamiliar library | `documentation-lookup` | Member | Only if the Context7 server is connected. |
| Edits to shared or widely imported code | `change-impact` (use the graph for dependents when it exists) | Lead | No report file. |
| Frontend/backend contract work (L only) | `contract-first` | Lead | — |
| Python project | `python-patterns` | Member | Named section only (751 lines). |
| TypeScript/JavaScript project | `typescript-patterns` | Member | Named section only (592 lines). |
| React/Next.js UI | `frontend-patterns` | Member | Named section only (657 lines). |
| Node backend | `backend-patterns` | Member | Named section only (562 lines). |
| REST API design | `api-design` | Member | Named section only (524 lines). |
| Schema or data migration | `database-migrations` | Member | Named section only. Schema changes need the user's approval. |
| Error-handling code | `error-handling` | Member | Named section only (377 lines). |
| UI flows | `e2e-testing` | Member | Only if Playwright is already in the project. |
| LLM features | `eval-harness` | Member | — |
| Build fails | `ecc:build-error-resolver` agent | Subagent | — |
| Review (M and L) | Stack reviewer: `ecc:python-reviewer`, `ecc:typescript-reviewer`, `ecc:react-reviewer`, `ecc:database-reviewer`. `ecc:code-reviewer` only when none fits. | Subagent | One reviewer, not both. Ask it to also check that every behaviour change has a test. |
| Auth, user input, data, payments | `ecc:security-reviewer` agent (+ `security-review` checklist) | Subagent | — |
| Contested security or architecture call (L only) | `santa-method` or `council` | Lead | Counts against the spawn budget. |
| Architecture decision | `architecture-decision-records` | Advisor drafts in its answer | Write the ADR file only with the user's approval. |
| Pre-launch (L only) | `production-audit` | Lead | — |
| Commit requested by the user | `conventional-commit-review` | Runner drafts, lead approves | Never commit without the user's approval. |
| Planning (L only) | `ecc:planner` agent (runs on Opus), or `blueprint` for multi-session work | Lead | — |

## Do not use

| Item | Why |
|---|---|
| `strategic-compact`, `delivery-gate`, `gateguard`, `plankton-code-quality` | Install or need hooks |
| `devfleet` | Needs an external server |
| `dmux-workflows` | Needs tmux and manual pane handling |
| `repo-scan` | Installs external code |
| `/refactor-clean` | Deletes files |
| `/checkpoint` | Creates commits or stashes |
| `/quality-gate` | Single-file format check only, not a verification step |
| `token-budget-advisor` | Stops to ask questions |
| `security-scan` | Audits `.claude/` config, not project code |
| `ai-regression-testing` | Assumes a Next.js sandbox mode |
| `dev-team`, `team-builder` | Superseded by this skill |

## Borrowed ideas (already built into the playbook; do not load these)

- Lane matrix: `parallel-execution-optimizer`.
- Request sizing: `orch-pipeline`.
