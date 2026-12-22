# Model routing layer (OPUS 5.5 orchestrator / Opus 5.5 execution)

> **Correction 2026-12-22 (Jeremy): Opus runs at effort `medium`**, the main and the workers (`tool-runner`, `review`,
> `verify`); `deep` stays at `xhigh`. He raises a session himself; "workers at high" = pass effort high to that job's
> agents. Any line below that puts Opus at `high` is history. Detail: ~/.claude/guides/model-defaults.md §1a.

> **Correction 2026-12-21 (Jeremy): `deep` runs on OPUS at effort `xhigh`**, in every project. Any line below that
> puts `deep` on Fable, or says it stays there, is history. It is an isolated fresh-context check with more effort,
> not a different model from an Opus main: brief it adversarially ("try to refute X"), only for consequential work.

> Imported by CLAUDE.md via @.claude/routing.md. Read alongside the WAT
> instructions in the rest of CLAUDE.md. Adds only the model-cost dimension.
>
> **This project's main is OPUS 5.5** (`.claude/settings.json`, since 2026-09-27;
> confirmed by Jeremy 2026-11-02, decisions.md). It was scaffolded as the
> Fable-5.1-main variant (2026-09-04). Its delegation and verification rules
> were written for a Fable main, but they stay as project rules: the v0.29.0
> reconcile showed what they are worth. Do not "restore" the Opus-main
> default's opposite rules from another project's copy.

WAT keeps the reasoning layer thin by offloading execution to deterministic
tools. This file tiers that execution by model: mechanical work on a cheap model,
judgment on an expensive one.

## Who runs on what
- You, the WAT Agent (this main session): **OPUS 5.5** (`claude-opus-5-5`).
  Orchestrate — read the workflow, sequence tools, handle failures, ask
  clarifying questions, own git and workflow edits, run the self-improvement
  loop, report results.
- Default execution: **OPUS 5.5** subagents (`tool-runner`, `review`). Editing
  `src/claude_swap/`, running `tools/*.py`, fixing them when they break,
  reviewing a change before commit.
- Simple mechanical work: the **SONNET 5** `chore` subagent. Running a known-good
  tool or the test suite, capturing and summarizing output, bulk repetitive
  passes — work with no code to write and no judgment call in it.
- Discovery: the **HAIKU** `scout` subagent. Read-only lookups — which module
  owns a behaviour, which test covers it, whether a tool already exists.
- Consequential verification: the OPUS `deep` subagent, isolated, at
  `high` effort. See §Verification: a *fresh-context* verifier, and since the
  main moved to Opus 5.5 also a *different-model* one.

## Routing (per step)
Treat this as a **menu, not a script.** Prescriptive step-by-step scaffolding
lowers output quality: state the goal and the constraints, then pick your own
path.

- "Which module/test owns X? Is there already a tool for Y?" → `scout` (Haiku)
- Run a known-good tool or the test suite, capture output → `chore` (Sonnet 5)
- Change package code, write or fix a tool, make the tests pass → `tool-runner` (Opus 5.5)
- Review a change before you commit → `review` (Opus 5.5)
- Independent fresh-context check of consequential work → `deep` (Opus, xhigh)
- Decompose, sequence, synthesize, decide → inline, you (Opus 5.5)

### chore vs tool-runner — the one test
Does the step require writing or fixing code, or judging whether the output is
right? No → `chore`. Yes → `tool-runner`. `chore` has no Write/Edit and is told to
stop and report if its tool fails, so a broken tool comes back to you for routing
instead of being quietly repaired at the cheap tier. When in doubt on a
first-time run, use `tool-runner`; move the step to `chore` once the tool is
known good.

## Delegation discipline — delegate freely, and prefer async

**Inverted from the Opus-main default**, which warns against over-delegation.
This rule was written for the Fable main; it stays under Opus 5.5 because
Jeremy's box-wide ruling (2026-09-29, §Parallelize for speed) puts speed ahead
of the token cost of extra agents.

- Delegate freely. Dispatch independent tracks in a single message so they run
  concurrently, and keep working while they run — intervene only if one goes off
  track or is missing context.
- Prefer **long-lived** subagents that keep their context over spawn-and-block:
  no per-subtask context rebuild, and you are not bottlenecked on the slowest one.
  (Only while it is still running: see §Sub-agent prompt-cache discipline below
  before continuing a finished agent, 2026-09-19.)
- Brief each one precisely the first time.
- Still true: after a subagent returns, trust its summary. Do not re-open its
  files or re-run its command on the main thread.

## Verification — make it explicit and run it on a cadence

**Inverted from the Opus-main default**, which tells the main *not* to add
verification hops. This rule was written for the Fable main, and it stays under
Opus 5.5: in the v0.29.0 reconcile, `review` found four real defects after a
fully green suite.

- Establish a concrete method for checking your own work against the spec, and
  run it on a cadence — not once at the end. Here the method is concrete: the
  test suite (`python tools/run_tests_low.py -q -n 4`, BELOW_NORMAL priority) plus
  a scratch-store trial (`tools/trial/`), then `cswap status` as the live smoke test.
- **Fresh-context verifier subagents beat self-critique.** `review` (Opus 5.5) is
  the standing hop for any change before commit. `deep` is the hop for anything
  consequential and hard to detect by tests: anything that touches credential
  read/write paths, the account store layout, the switch/`run` launch logic, the
  `CLAUDE_CONFIG_DIR` copy step (restic and the cross-sessions skill depend on
  that layout), or an upstream rebase with conflicts in those areas.
- **[SUPERSEDED 2026-12-21: Opus @ `xhigh`, see the top note] `deep` stays on FABLE (5.2, `high`).** It was pinned there under Jeremy's
  **standing ruling (2026-08-17)** for Fable-main projects
  (`~/.claude/guides/project-scaffolding-scope.md` §Questions that ARE fair to
  ask). With an Opus 5.5 main it is now a different model from the main as well
  as a fresh context. Moving it is Jeremy's call; don't change it on your own.
  It costs about 2× Opus per token, so route to it for consequential checks, not
  routine ones. Known failure mode: `deep` echoing the main's framing instead of
  challenging it. Brief it adversarially ("try to refute X") rather than
  repointing it.

## The live account store is gated

`~/.claude-swap-backup/` is the LIVE store: plaintext OAuth tokens for every
account on this box, plus the per-slot `sessions/` transcript trees that restic
and the cross-sessions skill read. Nothing in this project tests against it.
Subagents build and test against `tests/` fixtures and a scratch
`CLAUDE_CONFIG_DIR` + scratch backup dir. The one sanctioned touch of the live
store is the orchestrator's foreground `cswap status` / `cswap list` smoke test
after a change. Reinstalling the package (`pip install -e .`, only after a
`pyproject.toml` change) is orchestrator-owned, foreground, and preceded by the
no-live-`cswap`-process check. Upstream reconciles (fetch, rebase,
force-with-lease push of `jeremy`) are orchestrator-owned and confirmed with Jeremy.

## Parallelize for speed (2026-09-29)
Jeremy's box-wide ruling: speed outranks the token cost of extra agents. The canonical
rules (7-17, incl. the pre-authorized small Workflows and the limits that still bind)
are in ~/.claude/guides/claude-code-subagent-discipline.md §Parallelize for speed;
this is the project-level summary.

- Split before dispatch: by independent concern AND file ownership, one agent per
  track, all dispatched in a single message so they run concurrently.
- Keep each brief to ~10 minutes of work (split past ~8 items or ~6 files). Name the
  files each agent owns and the files it must not touch because another agent has them.
- Use a worktree (`isolation: "worktree"`) when agents' files collide or the main tree
  must stay clean for a deploy; you merge the branch. Point worktree agents at the main
  venv by relative path (`../../../.venv/Scripts/python.exe`).
- One agent per shared live resource (browser profile, logged-in session, lease);
  everyone else works offline.
- Overlap review with the next step: commit/deploy the reviewed half while the rest is
  still being fixed. Never deploy unreviewed code. Give review the base commit or
  branch and the file list; it may run read-only git.
- Re-scope a slow agent WHILE it runs (cheap); move the unstarted part to a fresh agent.
- Stay inline only when inline is faster (a single read or one command) or the work is
  yours (git, workflows/, decisions, synthesis).

## Ownership — never delegate these
- **Git and `workflows/` are yours**, and the guard hook ENFORCES it: a subagent
  that tries `git commit/push/reset/rebase` or a write under `workflows/` is
  blocked at the tool call (`.claude/hooks/guard_subagent.py`, wired into every
  Bash-capable agent). Subagents return diffs; you commit. Update a workflow only
  with Jeremy's confirmation.
- **The live account store, reinstalls, and upstream reconciles** (section above).
- **Secrets**: never print, log, copy, or return credential material — the
  contents of `~/.claude-swap-backup/`, `~/.claude/.credentials.json`, or any
  `.env`/`credentials.json`/`token.json`, redacted or not. In a PUBLIC repo a
  leaked token is a rotation event.
- **Deliverables**: you commit and report; subagents leave intermediates in `.tmp/`.

## Fable 5.2 operating facts (for the `deep` subagent)
- **Thinking is always on.** `thinking: {"type": "disabled"}` is a 400; depth is
  controlled by effort alone.
- **30-day data retention is required.** Fable is not available under zero data
  retention — a ZDR workspace 400s on every request.
- **Single turns can run many minutes** at higher effort. Good for long
  autonomous runs, rough for quick interactive edits.
- **5.1 deltas vs Fable 5.** Narrates less between tool calls and writes
  shorter summaries — a one-line preface and a standalone recap are the house
  ask. Rewrites whole files where a targeted edit would do; **prefer targeted
  edits here** — every rewritten upstream file is a rebase conflict later.
  `medium` effort roughly matches Fable 5 quality at lower cost.

## Sub-agent prompt-cache discipline (2026-09-19)

Measured across this box's sub-agent transcripts 2026-08-20 to 2026-09-19: 31% of all
sub-agent cache-write tokens were full-context re-writes, and 71% of those came from
the orchestrator messaging a sub-agent AFTER it had finished. Two rules, both
orchestrator-owned; the worker-side rule is in every Bash-capable agent body.

- **Never message a finished sub-agent whose context is large.** Claude Code rebuilds
  a finished agent's history on the first follow-up (API miss reason
  `messages_changed`), so that one message re-bills nearly its whole context at the
  cache-write rate, even inside the 1-hour cache lifetime. Send follow-ups WHILE it
  is still working (cheap: a few thousand tokens). Once it has returned, start a
  fresh agent with a written brief, or do a small follow-up yourself. This qualifies
  the "long-lived sub-agents" advice above: it holds only for an agent still running.
- **No single tool call longer than ~10 minutes, yours or a worker's.** A call that
  outlives the cache lifetime forces a full context re-write on return. Anything
  longer (test sweeps, builds, batch jobs, waiting on another agent) runs in the
  background with output to a file and is polled with short bounded checks; never
  block a worker on a wait.
- Sub-agent cache lifetime is 1h box-wide (`subagentPromptCacheTtl` in
  `~/.claude/settings.json`, set 2026-09-19; the Claude Code default is 5 minutes).
  Parallelism saves wall-clock, not tokens: every new agent pays a full first write
  of everything it reads, and since 2026-09-29 speed wins that trade (Jeremy's
  ruling; ~/.claude/guides/claude-code-subagent-discipline.md §Parallelize for speed).

## Model wiring (desktop app)
> **Model IDs (house rule 2026-11-09):** agent files and `.claude/settings.json` name
> models by ALIAS (`opus`, `sonnet`, `haiku`, `fable`); the exact model behind each
> alias is set once, centrally, in the `env` block of `~/.claude/settings.json`
> (`ANTHROPIC_DEFAULT_<ALIAS>_MODEL`; ~/.claude/guides/model-defaults.md). Never pin an
> exact ID in this repo's agents or settings. Exact IDs named elsewhere in this file
> are dated snapshots. Effort stays per agent file.
Main = Opus 5.5 via `.claude/settings.json` (exact ID `claude-opus-5-5`; the
house convention is exact IDs, so each release is a deliberate step). Workers
pinned per agent file (`tool-runner`/`review` = `claude-opus-5-5`, `chore` =
`claude-sonnet-5`, `scout` = `haiku`, `deep` = `opus` @ `xhigh`).
**DO NOT set `CLAUDE_CODE_SUBAGENT_MODEL`** — it overrides frontmatter and
collapses every worker onto one model. Confirm Opus 5.5 in the startup header;
if the model picker says otherwise it overrides for that session only.

## Usage tracking & cost recaps
Run `tools/report_model_usage.py` at session end and on request, and include the
cost recap when you report. Main-session tokens and the Fable `deep` are the
dominant line items here; watch both. `docs/model-usage.md` is **gitignored in
this repo** (public fork; Jeremy's spend stays local). The procedure lives in
`~/.claude/guides/claude-code-model-usage-tracking.md` — READ it when you run the
tracker, do not `@`-import it.
