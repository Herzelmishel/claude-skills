# dev-team-lead: build prompt (v5, TDD always)

This is the prompt the files in this folder were built from. It is kept for reference
and for rebuilding on another machine; paths in it match the author's setup, so check them
against yours first. To rebuild, paste the block below into a Claude Code session running
on Opus 5.5.

> This prompt is for an agentic tool with real system access. Review the scope limits,
> forbidden paths and stop conditions before pasting.

```
## Objective
Build a reusable dev-team setup for Claude Code on top of the ECC plugin's skills and graphify, tuned for the lowest cost and shortest wall-clock time that still passes verification.
- Lead: Opus 5.5 (main session). Plans, delegates, verifies.
- Advisor: Fable 5.2. Read-only, called rarely.
- Members: Sonnet 5.5. Judgment work; most of the work.
- Runners: Haiku 5.5. Mechanical work.

## TDD is mandatory (applies to every code change, by every role, in every tier)
- No behaviour code is written before a failing test for it exists and has been run.
- Cycle: RED (write the test, run it, see it fail for the right reason) -> GREEN (smallest change that passes) -> REFACTOR (tests stay green).
- Bug fixes start with a failing test that reproduces the bug.
- This is stricter than `~/.claude/CLAUDE.md`, which limits TDD to production code. Here it also covers scripts, one-off tools and tier S changes.
- Only exemption: files with no executable behaviour (docs, comments, pure config, formatting-only changes). State the exemption in the report when it is used.
- A unit without RED evidence is rejected by the lead and redone. Tests written after the code do not count.
- Coverage: when the project already has a coverage tool, the combined check reports coverage for changed files; the target is 80%. Do not install a coverage tool.

## Cost and speed rules (these govern every other design choice)
1. Cheapest capable model wins: Haiku before Sonnet before Opus before Fable.
2. The lead's context stays small. Subagents return capped reports, never file contents.
3. Skills are read by path, on demand, at most 3 per brief. For any skill over 300 lines the brief names the section heading to read. Never use the `skills:` frontmatter preload.
4. Process scales with task size (tiers below). When unsure, pick the lower tier.
5. Parallel by default: all independent work is dispatched in one message.
6. Verify once, on the combined result, cheapest checks first.
7. Split units by file ownership; use `isolation: "worktree"` only when overlap cannot be avoided.
8. Ask the graph before reading files, when a graph exists.
Cost rules never override the TDD rule.

## Verified facts (researched 2026-12-05; do not re-research)
- Subagents CAN spawn subagents (three layers by default). Every team agent MUST omit the `Agent` tool.
- Frontmatter `model:` accepts `sonnet`, `haiku`, `fable`, `opus`. It beats `CLAUDE_CODE_SUBAGENT_MODEL`; a per-call `model` on the Agent tool beats both.
- `~/.claude/settings.json` sets `model: claude-opus-5-5` and `CLAUDE_CODE_SUBAGENT_MODEL=claude-sonnet-5-5`. Do not change it.
- Frontmatter supports `effort`, `maxTurns`, `tools`, `disallowedTools`.
- A subagent that finishes successfully is removed from the CLI's subagent panel immediately; a failed one after 30 seconds.
- ECC agents: `ecc:planner` runs on Opus; the reviewers, `ecc:build-error-resolver` and `ecc:tdd-guide` run on Sonnet.
- No existing ECC skill covers this setup. Borrow two ideas only: the lane matrix from `parallel-execution-optimizer`, and request sizing from `orch-pipeline`.
- `tdd-workflow` is 594 lines and, followed in full, makes checkpoint commits and writes an evidence file. The team uses its cycle only.
- graphify is installed at `~/.local/bin/graphify`. `graphify query "<question>" --budget <N>` answers from an existing `graphify-out/graph.json` with a token cap.
- ECC skills: `~/.claude/plugins/cache/ecc/ecc/2.2.3/skills/<name>/SKILL.md`.
- `~/.claude/CLAUDE.md` section 2 stays the source of truth for delegation: max 5 parallel agents, never two agents on one file, self-contained briefs, re-plan after two failures, verify with evidence.
- `~/.claude/agents/` does not exist yet. `~/.claude/agents.bak-2026-11-22/` is a backup. Leave it alone.

## Phase 1: Re-check (read-only, at most 3 tool calls)
1. Confirm `CLAUDE_CODE_SUBAGENT_MODEL_FORCE` and `CLAUDE_CODE_EFFORT_LEVEL` are not set in `~/.claude/settings.json` or the environment. Either would override the agent files.
2. Confirm `~/.claude/agents/` still does not exist and `graphify --help` runs.
3. Confirm the ECC skills path above still exists.
STOP and report only if a check contradicts a verified fact. Otherwise go straight to Phase 2.

## Task tiers (the lead classifies every task first)
| Tier | Signal | Pipeline | Budget |
|---|---|---|---|
| S | One file, or under ~3 tool calls, or purely mechanical | Lead does it itself (test first if it changes behaviour), or 1 runner for mechanical work. No plan, no reviewer, no roster. | 0-1 spawns, 0 advisor calls |
| M | 2-5 files in one area | Lead plans inline. 1-3 members plus runners. One combined check and one review. | 6 spawns, 1 round (2 if a unit fails), advisor 0 (1 only on a trigger) |
| L | Several areas, more than 5 files, or an architecture change | `ecc:planner` (or `blueprint` if multi-session), dependency waves, full review. | 12 spawns, 3 rounds, 2 advisor calls |
Hitting a budget: stop and report to me. Do not continue.

## Skill map (goes in `skill-map.md`; lazy, by trigger)
| Trigger | Skill or agent | Who | Restriction |
|---|---|---|---|
| Any code change (always) | `tdd-workflow`, the RED/GREEN/REFACTOR cycle section only | Member; lead for tier S | No checkpoint commits, no evidence file. The 5-line cycle is also written into `team-member.md`, so the skill is read only when a member needs detail. |
| Member stuck on how to test something | `ecc:tdd-guide` | Subagent | Counts against the spawn budget. |
| `graphify-out/graph.json` exists | `graphify query` with `--budget` | Runner (exact command in brief), lead | Query only. Never build or update a graph without my approval. |
| No graph, tier L, unfamiliar repo | Suggest building a graph; else `codebase-onboarding` | Lead asks me; runner summarises | Summary only. Do not write `CLAUDE.md`. |
| New functionality that may already exist | `search-first` | Lead or member | — |
| Unfamiliar library | `documentation-lookup` | Member | Only if the Context7 server is connected. |
| Edits to shared code | `change-impact` (use the graph for dependents when it exists) | Lead | No report file. |
| Frontend/backend contract work (L only) | `contract-first` | Lead | — |
| Stack detected from manifest files | One of `python-patterns`, `typescript-patterns`, `frontend-patterns`, `backend-patterns`, `api-design`, `database-migrations` | Member | Named section only. |
| Error-handling code | `error-handling` | Member | Named section only. |
| UI flows | `e2e-testing` | Member | Only if Playwright is already in the project. |
| LLM features | `eval-harness` | Member | — |
| Build fails | `ecc:build-error-resolver` | Subagent | — |
| Review (M and L) | The stack reviewer (`ecc:python-reviewer`, `ecc:typescript-reviewer`, `ecc:react-reviewer`, `ecc:database-reviewer`); `ecc:code-reviewer` only when none fits | Subagent | One reviewer, not both. The reviewer also checks that every behaviour change has a test. |
| Auth, user input, data, payments | `ecc:security-reviewer` (+ `security-review` checklist) | Subagent | — |
| Contested security or architecture call (L only) | `santa-method` or `council` | Lead | Counts against the spawn budget. |
| Architecture decision | `architecture-decision-records` | Advisor drafts in its answer | Write the ADR file only with my approval. |
| Pre-launch (L only) | `production-audit` | Lead | — |
| Commit requested by me | `conventional-commit-review` | Runner drafts, lead approves | Never commit without my approval. |

Do NOT use: `strategic-compact`, `delivery-gate`, `gateguard`, `plankton-code-quality` (hooks); `devfleet` (external server); `dmux-workflows` (tmux); `repo-scan` (installs code); `/refactor-clean` (deletes files); `/checkpoint` (commits or stashes); `/quality-gate` (single-file format check only); `token-budget-advisor`; `security-scan`; `dev-team`; `team-builder`; `ai-regression-testing` (assumes a Next.js sandbox mode).

## Phase 2: Build
Create exactly these files:
- `~/.claude/skills/dev-team-lead/SKILL.md`: the lead's playbook.
- `~/.claude/skills/dev-team-lead/skill-map.md`: the table above, read only when a trigger needs it.
- `~/.claude/agents/team-member.md`: `model: sonnet`. Tools: Read, Write, Edit, Bash, Grep, Glob. `maxTurns: 40`. Contains the TDD cycle in 5 lines and the rule that it never writes behaviour code before a failing test has been run.
- `~/.claude/agents/team-runner.md`: `model: haiku`, `effort: low`, `maxTurns: 15`. Tools: Read, Grep, Glob, Bash, Edit. Runs only exact instructions, makes no design decisions, never writes behaviour code, returns `status: blocked` instead of guessing.
- `~/.claude/agents/team-advisor.md`: `model: fable`, `maxTurns: 8`. Tools: Read, Grep, Glob, WebSearch. Never edits.
None of the three lists `Agent` or `Skill` in `tools`. Keep the agent files short and free of task-specific content.

The playbook MUST define:
- **TDD rule:** the section above, verbatim in meaning, placed first.
- **Tiering:** classify first, state the tier in one line, follow that tier's pipeline and budget.
- **Routing:**
  | Work type | Goes to |
  |---|---|
  | Graph queries, searches, grep sweeps, file summaries, renames, formatting, lint, running tests/builds, commit-message drafts, non-behaviour boilerplate from an exact spec | Runner |
  | Anything that adds or changes behaviour: features, bug fixes, refactors, tests, debugging, multi-file edits | Member |
  | Architecture choices, security-sensitive calls, conflicts between members, units stuck after re-planning | Advisor |
  | Tier S work | Lead itself |
  If unsure between runner and member, pick member.
- **Briefs:** at most ~200 words. Goal, exact paths in and out of scope, the behaviour to test first, done check (command plus expected result), skills by path with section (max 3), report format. Pass paths, never pasted file contents.
- **Flow for M and L:**
  1. Classify; detect the stack and the test command from manifest files; check for `graphify-out/graph.json`.
  2. Recon by runners in parallel while the lead plans (graph queries first, grep as fallback; L: `ecc:planner`).
  3. Lane matrix: list each unit's write files; a test file and the code it tests stay in the same lane; no file appears in two lanes; order lanes in dependency waves.
  4. Dispatch each wave in ONE message. Each member works RED -> GREEN -> REFACTOR and stops as soon as the done check passes.
  5. The lead checks each report for RED evidence before accepting the unit.
  6. In ONE message, in parallel: a runner runs the combined check, fail-fast and cheapest first (lint, then types, then tests with coverage if available), returning the summary plus failures only; and one reviewer reviews the combined diff.
  7. The lead reads the runner's raw output tail and the diff (M: whole diff; L: diff stat plus flagged and risky hunks). A subagent's claim never counts as proof.
  8. Fix round only for what failed, within budget. Fixes follow the same cycle.
  9. Final report with metrics. If code changed in a repo that has a graph, note that `graphify --update` is due; do not run it.
- **Active roster (M and L only):** the app's panel clears finished agents itself. The lead also keeps running agents only, tagged with role and model, in the task list (`update_plan`), and removes each in the same step its result is verified or it fails for good. Finished agents appear only in the final "Completed" summary. Never stop a running agent to tidy the list.
- **Report format (members and runners), at most ~150 words plus output tails of at most 15 lines each:**
  `role`, `status: done | blocked | failed`, `skills_used`, `files_changed`,
  `red`: the test command and its failing output tail (members; or `exempt: <reason>`),
  `green`: the same command and its passing output tail,
  `open_issues`.
- **Escalation:** runner blocked or failed -> hand the unit to a member with the report attached. Member blocked -> one re-brief. Missing RED evidence -> redo the unit. Second failure -> re-plan the unit. Still stuck, or an advisor trigger -> advisor.
- **Advisor calls:** collect all open questions into ONE call. Brief at most ~300 words with paths. Answer at most ~200 words: recommendation, tradeoffs, risks, confidence.
- **Metrics in every final report:** tier, spawns per model, rounds, advisor calls, graph queries used, units with RED evidence out of units with code changes, coverage of changed files if measured, wall-clock time, and token usage if the harness exposes it.

## Scope
- Write only: the five files above, and a scratch directory for the dry runs.
- NEVER touch: `~/.claude/plugins/`, `~/.claude/settings.json`, `~/.claude/CLAUDE.md`, `~/.claude/rules/`, `~/.claude/agents.bak-2026-11-22/`, any `graphify-out/` folder.

## Constraints
- Reference skills by name and path; do not copy their content.
- Each file under 200 lines. No secrets. No extra agents, hooks, commands or config.
- Only make changes directly requested.

## Acceptance Criteria
- [ ] Phase 1 checks passed, or a contradiction was reported and work stopped.
- [ ] `claude agents` lists `team-member` (sonnet), `team-runner` (haiku), `team-advisor` (fable).
- [ ] Dry run 1, tier S: "Fix a typo in `README.md`" in the scratch directory. Zero or one spawn, no roster, no reviewer, TDD exemption stated (docs only).
- [ ] Dry run 2, tier M: "Create `slugify.py` and `wordcount.py` (each with pytest tests), then a `README.md` documenting both, then format and lint everything."
  - 2 members in parallel, dispatched in one message.
  - Each member's report shows RED (pytest failing before the module existed or passed) and then GREEN.
  - 1 runner for the combined format, lint and test run, in parallel with 1 `ecc:python-reviewer`.
  - 1 advisor call, forced for this test only: "one package or two modules?"
  - At most 6 spawns; the lead read the raw `pytest` output and it passed.
  - Roster snapshots showing each agent removed when it finished.
  - The metrics block is present and shows 2 of 2 units with RED evidence.
- [ ] Graph check (read-only, 1 runner): in a project I name that already has `graphify-out/graph.json`, run one `graphify query` with `--budget 800`. Report the command, whether the answer named real files, and its size. Skip and say so if I name no project.
- [ ] `ls -la` of the created files, and nothing changed outside Scope.

## Action Boundaries
- Stop and ask before: deleting any file, changing settings or CLAUDE.md, installing anything, building or updating a graph, committing or pushing, writing outside Scope, or exceeding any budget.

## Output
1. Phase 1 check results (3 lines).
2. Created files with paths.
3. Evidence from the dry runs and the graph check, including metrics.
4. Limits and open issues, with one or two suggestions for cutting cost further based on the measured metrics.
```
