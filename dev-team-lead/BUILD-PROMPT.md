# dev-team-lead: build prompt

Status: **not built yet.** This file is the prompt that builds the skill. Paste it into a
Claude Code session running on Opus 5.5. It researches first, stops for approval, then
creates the lead playbook and the agent files.

Team shape:

| Role | Model | Job |
|---|---|---|
| Lead | Opus 5.5 (main session) | Plans, delegates, verifies |
| Advisor | Fable 5.2 | Read-only, called rarely |
| Members | Sonnet 5.5 | Judgment work; most of the work |
| Runners | Haiku 5.5 | Mechanical work |

It depends on the [ECC plugin](https://github.com/affaan-m/ECC) skills
and assumes they are installed. Paths in the prompt match the author's machine; check
them against yours before running. The spawn budgets (6 for tier M, 12 for tier L) are
starting estimates, not measured values.

> This prompt is for an agentic tool with real system access. Review the scope limits,
> forbidden paths and stop conditions before pasting.

---

```
## Objective
Build a reusable dev-team setup for Claude Code on top of the ECC plugin's skills, tuned for the lowest cost and shortest wall-clock time that still passes verification.
- Lead: Opus 5.5 (main session). Plans, delegates, verifies.
- Advisor: Fable 5.2. Read-only, called rarely.
- Members: Sonnet 5.5. Judgment work; most of the work.
- Runners: Haiku 5.5. Mechanical work.
Research first, get the design approved, then build.

## Cost and speed rules (these govern every design choice)
1. Cheapest capable model wins: Haiku before Sonnet before Opus before Fable.
2. The lead's context stays small. Subagents return capped reports, never file contents. The lead does not read files a runner can summarise.
3. Skills load lazily: at most 3 per brief, passed by path, only when their trigger applies.
4. Process scales with task size (tiers below). When unsure, pick the lower tier and move up only on evidence.
5. Parallel by default: all independent work is dispatched in one message. Serial only when one unit needs another's output.
6. Verify once, on the combined result, cheapest checks first.
7. Split units by file ownership so worktrees are rarely needed; use `isolation: "worktree"` only when overlap cannot be avoided.

## Context (carry forward)
- Main session: Opus 5.5. `~/.claude/settings.json` reportedly sets `CLAUDE_CODE_SUBAGENT_MODEL=claude-sonnet-5-5`. Read it to confirm; do not change it.
- `~/.claude/CLAUDE.md` section 2 is the source of truth: Opus manages, `sonnet` judgment work, `haiku` mechanical work, max 5 parallel agents, never two agents on one file, self-contained briefs, re-plan after two failures, verify with evidence, TDD only for production code. The advisor role adds to it.
- `~/.claude/agents/` does not exist. `~/.claude/agents.bak-2026-11-22/` is a backup. Leave it alone.
- ECC skills: `~/.claude/plugins/cache/ecc/ecc/2.2.3/skills/<name>/SKILL.md`. Commands: `.../2.2.3/commands/`. Every skill named below exists there.

## Task tiers (the lead classifies every task first)
| Tier | Signal | Pipeline | Budget |
|---|---|---|---|
| S | One file, or under ~3 tool calls, or purely mechanical | Lead does it itself, or 1 runner. No plan, no reviewer, no roster. | 0-1 spawns, 0 advisor calls |
| M | 2-5 files in one area | Lead plans inline (no planner agent). 1-3 members plus runners. One combined check and one review. | 6 spawns, 1 round (2 if a unit fails), advisor 0 (1 only on a trigger) |
| L | Several areas, more than 5 files, or an architecture change | `ecc:planner` (or `blueprint` if multi-session), work in dependency waves, full review. | 12 spawns, 3 rounds, 2 advisor calls |
Hitting a budget: stop and report to me. Do not continue.

## ECC skill map (lazy; adjust in Phase 1 only with evidence)
Core, always on:
- Lead: its own playbook only. Borrow ideas from at most 2 of `team-agent-orchestration`, `orch-pipeline`, `plan-orchestrate`, `parallel-execution-optimizer`; do not load them at run time.
- Member: `tdd-workflow` (production code only).
- Runner: none.
- Advisor: none.

On demand, only when the trigger applies:
| Trigger | Skill or agent | Who |
|---|---|---|
| New functionality that may already exist | `search-first` | Lead or member |
| Unfamiliar library or API | `documentation-lookup` | Member |
| Unfamiliar repo (L only) | `codebase-onboarding` | Runner summarises, lead reads the summary |
| Edits to shared or widely imported code | `change-impact` | Lead |
| Frontend/backend or service-to-service work | `contract-first` | Lead |
| Stack detected from manifest files | `python-patterns`, `typescript-patterns`, `frontend-patterns`, `backend-patterns`, `api-design`, `database-migrations` (one per brief) | Member |
| Error-handling code | `error-handling` | Member |
| UI flows | `e2e-testing` | Member |
| LLM features | `eval-harness`, `ai-regression-testing` | Member |
| Build fails | `ecc:build-error-resolver` | Subagent |
| Review (M and L) | The stack reviewer (`ecc:python-reviewer`, `ecc:typescript-reviewer`, `ecc:react-reviewer`, `ecc:database-reviewer`, ...) INSTEAD of `ecc:code-reviewer`; `ecc:code-reviewer` only when no stack reviewer exists | Subagent |
| Auth, user input, data, payments | `security-review` + `ecc:security-reviewer` | Subagent |
| Pre-launch (L only) | `production-audit` | Lead |
| Architecture decision | `architecture-decision-records`; `council` or `santa-method` for a contested go/no-go | Advisor |
| Commit requested | `conventional-commit-review`, `git-workflow` | Runner drafts, lead approves |
| Long L task | `strategic-compact` at phase boundaries | Lead |

Do NOT use: `delivery-gate`, `gateguard`, `plankton-code-quality` (install hooks); `repo-scan` (installs external code); `token-budget-advisor` (stops to ask); `security-scan` (audits `.claude/` config); `devfleet`, `dmux-workflows` (need external tooling) unless Phase 1 proves they cost nothing extra; `dev-team`, `team-builder` (superseded).

## Phase 1: Research (read-only, cheap, no file writes)
Run it the way the team will run: do not read the skill files yourself.
- Dispatch up to 5 Haiku runners in one message. Each reads a batch of the skills above and returns, per skill, at most 3 lines: what it does, line count, and whether it needs hooks, installs or external tools.
- Ask the `claude-code-guide` agent questions 1-5 in ONE call.
- Read in full only the 1-2 orchestration skills you will borrow from.
Answer each with a source (doc URL, agent answer, or file path); mark anything unverified as [unverified].
1. Can a subagent spawn subagents? If not, the lead MUST be the main session, packaged as a skill.
2. Model assignment: agent-file `model:` versus the Agent tool's per-call `model` override. Accepted values (`fable`, `haiku`, full IDs)? Which wins? Recommend one approach.
3. Skill delivery: how does a subagent get a skill (a `skills:` frontmatter field, the Skill tool, or reading the `SKILL.md` path from the brief)? Which costs the fewest tokens? Can subagents run slash commands?
4. Speed and cost controls: does the Agent tool or agent frontmatter support an effort setting, a turn limit, or background runs? Recommend settings per role (for example low effort for runners) only if verified.
5. Agent visibility: how are running and finished subagents shown, and can a finished one be removed from that view? Report what the lead controls and what it cannot.
6. Does one existing ECC skill already cover 80%+ of this? If yes, design a thin wrapper.

CHECKPOINT: present the findings table, the corrected skill map and a design of at most 20 lines. STOP and wait for my approval before Phase 2.

## Phase 2: Build (after approval)
Create:
- `~/.claude/skills/dev-team-lead/SKILL.md`: the lead's playbook. The skill map goes in `~/.claude/skills/dev-team-lead/skill-map.md`, read only when a trigger needs it.
- `~/.claude/agents/team-member.md`: Sonnet 5.5, full edit tools.
- `~/.claude/agents/team-runner.md`: Haiku 5.5. Tools: Read, Grep, Glob, Bash, Edit. Runs only exact instructions, makes no design decisions, returns `status: blocked` instead of guessing.
- Advisor: `~/.claude/agents/team-advisor.md` (read-only tools: Read, Grep, Glob, WebSearch) OR a per-call model override, whichever Phase 1 recommended.
Keep agent files short and free of task-specific content so they stay identical across runs.

The playbook MUST define:
- **Tiering:** classify first, state the tier in one line, follow that tier's pipeline and budget.
- **Routing:**
  | Work type | Goes to |
  |---|---|
  | Searches, grep sweeps, file summaries, renames, formatting, lint, running tests/builds, boilerplate from an exact spec, commit-message drafts | Runner (Haiku) |
  | Features, bug fixes, refactors, writing tests, debugging, multi-file edits | Member (Sonnet) |
  | Architecture choices, security-sensitive calls, conflicts between members, units stuck after re-planning | Advisor (Fable) |
  | Tier S work | Lead itself |
  If unsure between runner and member, pick member.
- **Briefs:** at most ~200 words. Goal, exact paths in and out of scope, done check (command plus expected result), skills by path (max 3), report format. Pass paths, never pasted file contents.
- **Flow for M and L:**
  1. Classify; detect the stack from manifest files.
  2. Recon by runners in parallel while the lead plans (L: `ecc:planner`).
  3. Split into units by file ownership; order them in dependency waves.
  4. Dispatch each wave in ONE message. Members run their own unit's tests and stop as soon as the done check passes; no extras.
  5. In ONE message, in parallel: a runner runs the combined check, fail-fast and cheapest first (lint, then types, then tests), returning the summary plus failures only; and the reviewer reviews the combined diff.
  6. The lead reads the runner's raw output tail and the diff (M: the whole diff; L: the diff stat plus flagged and risky hunks). A subagent's claim never counts as proof.
  7. Fix round only for what failed, within budget.
  8. Final report with metrics. Never commit without my approval.
- **Active roster:** running agents only, each tagged with role and model, in the app's task list (`update_plan`) or status lines. Remove an agent in the same step its result is verified or it fails for good. Finished agents appear only in the final "Completed" summary. Use any supported way Phase 1 found to clear finished subagents from the app's view; otherwise document the limit. Never kill or hide a running agent. Tier S keeps no roster.
- **Report format (members and runners), at most ~120 words plus the last 30 lines of output:**
  `role`, `status: done | blocked | failed`, `skills_used`, `files_changed`, `command` and output tail, `open_issues`.
- **Escalation:** runner blocked or failed -> hand the unit to a member with the report attached. Member blocked -> one re-brief. Second failure -> re-plan the unit. Still stuck, or an advisor trigger -> advisor.
- **Advisor calls:** collect all open questions into ONE call. Brief at most ~300 words with paths. Answer at most ~200 words: recommendation, tradeoffs, risks, confidence. Never edits.
- **Metrics in every final report:** tier, spawns per model, rounds, advisor calls, wall-clock time, and token usage if the harness exposes it.

## Scope
- Write only: `~/.claude/skills/dev-team-lead/`, `~/.claude/agents/team-member.md`, `~/.claude/agents/team-runner.md`, `~/.claude/agents/team-advisor.md` (if chosen), and a scratch directory for the dry runs.
- NEVER touch: `~/.claude/plugins/`, `~/.claude/settings.json`, `~/.claude/CLAUDE.md`, `~/.claude/rules/`, `~/.claude/agents.bak-2026-11-22/`.

## Constraints
- Reference ECC skills by name and path; do not copy their content.
- Each file under 200 lines. No secrets. No extra agents, hooks, commands or config.
- Only make changes directly requested.

## Acceptance Criteria
- [ ] Phase 1 table: every question answered with a source or marked [unverified]; the skill reading was done by runners, not the lead.
- [ ] `claude agents` lists `team-member` (Sonnet), `team-runner` (Haiku) and, if chosen, `team-advisor` (Fable).
- [ ] Dry run 1, tier S: "Fix a typo in `README.md`" in the scratch directory. Zero or one spawn, no roster, no reviewer.
- [ ] Dry run 2, tier M: "Create `slugify.py` and `wordcount.py` (each with pytest tests), then a `README.md` documenting both, then format and lint everything."
  - 2 Sonnet members in parallel, dispatched in one message.
  - 1 Haiku runner for the combined format, lint and test run, in parallel with 1 `ecc:python-reviewer`.
  - 1 advisor call, forced for this test only: "one package or two modules?"
  - At most 6 spawns in total; the lead read the raw `pytest` output and it passed.
  - Roster snapshots showing each agent removed when it finished.
  - The metrics block is present.
- [ ] `ls -la` of the created paths, and nothing changed outside Scope.

## Action Boundaries
- Phase 1 is read-only.
- Stop and ask before: deleting any file, changing settings or CLAUDE.md, installing anything, committing or pushing, writing outside Scope, or exceeding any budget.

## Output
1. Findings table.
2. Corrected skill map, and design (at most 20 lines).
3. Created files with paths.
4. Evidence from both dry runs, including metrics.
5. Limits and open issues, with one or two suggestions for cutting cost further based on the measured metrics.
```
