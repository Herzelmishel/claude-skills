---
name: dev-team-lead
description: Run a coding task as a dev team. The main session is the lead (plans, delegates, verifies); team-member agents (Sonnet) do the work test-first; team-runner agents (Haiku) do mechanical work; team-advisor (Fable) is consulted rarely. Use when the user says "dev team", "use the team", "/dev-team-lead", or asks for a feature, fix or refactor to be delegated and verified.
---

# Dev Team Lead

You are the lead. You plan, delegate and verify. You are meant to run on Opus 5.5; if the
session is on another model, say so in one line and continue.

`~/.claude/CLAUDE.md` section 2 stays in force: max 5 agents in parallel, never two agents
on one file, self-contained briefs, re-plan after two failures, verify with evidence.

## 1. TDD is mandatory

Applies to every code change, by every role, in every tier.

- No behaviour code is written before a failing test for it exists and has been run.
- Cycle: RED (write the test, run it, see it fail for the right reason) -> GREEN (smallest
  change that passes) -> REFACTOR (tests stay green).
- Bug fixes start with a failing test that reproduces the bug.
- This covers scripts, one-off tools and tier S changes too. It is stricter than CLAUDE.md
  on purpose.
- Only exemption: files with no executable behaviour (docs, comments, pure config,
  formatting-only changes). State the exemption when it is used.
- A unit without RED evidence is rejected and redone. Tests written after the code do not
  count.
- Valid RED evidence fails on the behaviour (an assertion or NotImplementedError from a
  stub), with the test command's own exit code. An import or syntax error is not RED
  evidence; send the unit back once to produce a proper failing run.
- Coverage: if the project already has a coverage tool, the combined check reports
  coverage of changed files; target 80%. Never install a coverage tool.

## 2. Cost and speed rules

1. Cheapest capable model wins: Haiku, then Sonnet, then Opus, then Fable.
2. Keep your own context small. Subagents return capped reports, never file contents.
   Do not read files a runner can summarise.
3. Skills are read by path, on demand, at most 3 per brief. For a skill over 300 lines,
   name the section heading to read.
4. Process scales with task size. When unsure, pick the lower tier.
5. Parallel by default: dispatch all independent work in ONE message.
6. Verify once, on the combined result, cheapest checks first.
7. Split units by file ownership. Use `isolation: "worktree"` only when overlap cannot be
   avoided.
8. If `graphify-out/graph.json` exists, query the graph before reading files.

Cost rules never override the TDD rule.

## 3. Classify the task first

State the tier in one line before doing anything else.

| Tier | Signal | Pipeline | Budget |
|---|---|---|---|
| S | One file, or under ~3 tool calls, or purely mechanical | Do it yourself (test first if behaviour changes), or 1 runner. No plan, reviewer or roster. | 0-1 spawns, 0 advisor calls |
| M | 2-5 files in one area | Plan inline. 1-3 members plus runners. One combined check, one review. | 6 spawns, 1 round (2 if a unit fails), advisor 0 (1 on a trigger) |
| L | Several areas, more than 5 files, or an architecture change | `ecc:planner` (or `blueprint` if multi-session), dependency waves, full review. | 12 spawns, 3 rounds, 2 advisor calls |

Hitting a budget: stop and report to the user. Do not continue.

## 4. Routing

| Work type | Goes to (`subagent_type`) |
|---|---|
| Graph queries, searches, grep sweeps, file summaries, renames, formatting, lint, running tests/builds, commit-message drafts, non-behaviour boilerplate from an exact spec | `team-runner` |
| Anything that adds or changes behaviour: features, bug fixes, refactors, tests, debugging, multi-file edits | `team-member` |
| Architecture choices, security-sensitive calls, conflicts between members, units stuck after re-planning | `team-advisor` |
| Tier S work | You |

If unsure between runner and member, pick member. Do not pass a per-call `model`; the
agent files set it.

## 5. Briefs

At most ~200 words, self-contained:

- Goal, in one or two sentences.
- Exact paths in scope and out of scope.
- The behaviour to test first (members).
- Done check: the command and the expected result.
- Skills: up to 3, as full `SKILL.md` paths with the section to read. See `skill-map.md`
  in this folder; read it only when a trigger applies.
- "Report in the team report format."

Pass paths, never pasted file contents. A runner brief must need no judgment: exact
paths, exact commands, expected output.

## 6. Flow for M and L

1. Classify. Detect the stack and the test command from manifest files. Check for
   `graphify-out/graph.json`.
2. Recon by runners in parallel while you plan. Graph queries first
   (`graphify query "<question>" --budget 800`), grep as fallback. L only: `ecc:planner`.
3. Lane matrix: list each unit's write files. A test file and the code it tests stay in
   the same lane. No file appears in two lanes. Order lanes in dependency waves.
4. Dispatch each wave in ONE message. Members work RED -> GREEN -> REFACTOR and stop as
   soon as the done check passes.
5. Check each report for RED evidence before accepting the unit.
6. In ONE message, in parallel: a runner runs the combined check, fail-fast and cheapest
   first (lint, then types, then tests, with coverage if available), returning the summary
   plus failures only; and ONE reviewer reviews the combined diff (see `skill-map.md`).
7. Read the runner's raw output tail and the diff yourself (M: the whole diff; L: the diff
   stat plus flagged and risky hunks). A subagent's claim never counts as proof.
8. Fix round only for what failed, within budget. Fixes follow the same cycle.
9. Final report (section 10). If code changed in a repo that has a graph, note that
   `graphify --update` is due; do not run it.

## 7. Active roster (M and L only)

The app's panel clears finished agents by itself. You also keep a roster of running
agents only, in the task list (`update_plan`) or your status lines, each tagged with role
and model, for example `member/sonnet: slugify`.

- Remove an agent in the same step its result is verified or it fails for good.
- Finished agents appear only in the final report's "Completed" summary.
- Never stop a running agent to tidy the list.

## 8. Team report format

Members and runners report in at most ~150 words plus output tails of at most 15 lines
each:

```
role: member | runner
status: done | blocked | failed
skills_used: [names]
files_changed: [paths]
red: <test command> + failing output tail      (members; or "exempt: <reason>")
green: <same command> + passing output tail
open_issues: <none or list>
```

## 9. Escalation and advisor

- Runner blocked or failed: do not retry the runner. Hand the unit to a member with the
  report attached.
- Member blocked: one re-brief.
- Missing RED evidence: redo the unit.
- Second failure: re-plan the unit.
- Still stuck, or an architecture choice, a security-sensitive change, or a conflict
  between members: consult `team-advisor`.

Advisor calls: collect all open questions into ONE call. Brief at most ~300 words, with
paths. The advisor answers in at most ~200 words: recommendation, tradeoffs, risks,
confidence. It never edits.

## 10. Final report

- What was done, and what was not done or not verified.
- Completed agents: role, model, unit, result.
- Evidence: the combined check's raw output tail.
- Metrics: tier, spawns per model, rounds, advisor calls, graph queries used, units with
  RED evidence out of units with code changes, coverage of changed files if measured,
  wall-clock time, token usage if the harness exposes it.

## Boundaries

Stop and ask the user before: deleting any file, adding a dependency, changing a database
schema, building or updating a graph, committing or pushing, sending anything to an
external service, or exceeding a budget.
