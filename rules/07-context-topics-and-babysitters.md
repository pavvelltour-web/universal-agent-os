# 07. Context Management, Project History Topics & Babysitters

Long multi-wave engineering projects fail when agents suffer context drift, forget earlier decisions, drop half-finished CI runs, or skip self-checks under fatigue. Use **structured topic memory**, **context budgeting**, and **closed-loop babysitters** to sustain senior-engineer discipline across multi-day work.

## 1. Context Hygiene & Window Discipline

1. **Keep the Coordinator Lean:** Never read 25 giant files directly into the coordinator thread when a focused read-only Researcher subagent (Tier 1/3) can return a 40-line `file:line` map + invariants summary.
2. **Batch Parallel Operations:** Run independent file reads, greps, edits, and checks in parallel in one turn; chain dependent shell checks with `&&` so you don't burn 15 turns on tiny sequential calls.
3. **Checkpoint Between Waves:** At the end of every completed wave (before starting the next), flush verified facts (new commit SHAs, fixed bugs, updated invariants, open items) into the Project History Topics so compacting the chat (`/compact`) loses **zero** critical project knowledge.
4. **Never Trust Stale Memory Over Live Code:** After compaction or session resume, always re-verify `git rev-parse`, `git status`, and exact target files before editing.

## 2. Project History Topics ("Топики истории проекта")

Где хранить историю решений по проекту и что записывать после исправления ошибки. Record the decision and rationale, reproduction, regression test, verified revision, outstanding work and next action in the relevant topic below. Keep secrets and private data out. Before a handoff or compaction, check the actual remaining context when available. A requested window size may exceed the model limit. Save a checkpoint early. Restore from the project scope, then verify live files. Never pad context to fill the window.

Maintain a compact, structured set of **Topic Files** so every future session, subagent, or RAG index inherits the full institutional memory of the project:

- **Where to store Topics (respects Repo Mode in `rules/06`):**
  - **Commercial / `strict-clean` repos:** Store **outside the Git repo** in the agent's persistent local workspace/brain folder (e.g., `~/agent-os/project-memory/<project-slug>/topics/`). Zero files ever touch the client repo!
  - **Internal / personal repos (when user opts in):** Store in `docs/agent-topics/` on `dev` and optionally remove before external handover.

### Canonical 6-Topic Layout

| Topic File | Purpose & Update Cadence |
|---|---|
| `00-INDEX.md` | Single-glance control plane: current stage/wave, active branch, latest green `dev` & `main` SHAs, release tags, frozen files, active blockers, links to all topics. *(Update after every merged PR.)* |
| `01-architecture-and-invariants.md` | Non-negotiable system boundaries, DB role separation, canonical lock ordering, auth/RLS rules, frozen contract paths. *(Update when architecture evolves.)* |
| `02-decisions-log.md` | Short ADR entries (`Date \| Decision \| Why \| Rejected Alternatives`). Prevents re-litigating settled design choices. |
| `03-bugs-and-postmortems.md` | Every confirmed P0/P1 bug caught in audits/CI: symptom, root cause (`file:line`), exact fix, regression test added. *(Primary feed for RAG!)* |
| `04-verification-and-ci-log.md` | Chronological log of verified waves: PR #, commit SHA, local test counts, live PG/browser results, Critic verdict, green CI URLs. |
| `05-open-questions-and-handoffs.md` | Open client/reviewer questions, pending feedback items, and exact handoff snapshots sent to stakeholders. |

> **Rule for Topic Files:** Keep each topic crisp, factual, and scannable (bulleted tables with exact SHAs/dates/links). Never copy raw credentials, tokens, or live customer PII into any topic file!

## 3. Mandatory Self-Check & Closed-Loop Babysitter Protocol

Every non-trivial change runs through a **6-stage closed loop** with zero single-pass shortcuts:

```text
[1. Plan & Invariants] -> [2. Implement + Tests] -> [3. Author Self-Check]
         ^                                                    |
         | (fix root cause if REJECT or CI fail)              v
[6. Topic Update & Handoff] <- [5. CI & Merge Babysitter] <- [4. Tier-3 Adversarial Critic]
```

### Stage 3 — Author Self-Check (Before Calling the Critic)
Before asking a Critic to review, verify your own work ruthlessly:
1. Inspect full `git status --short` and `git diff --stat` (no stray files, no frozen-file edits, no unintended multi-replacements!).
2. Run ALL local gates (`format:check`, `lint`, `typecheck`, `knip`, `jscpd`, `audit`, `build`, unit + live runtime tests).
3. Grep every route/filename/count/owner mentioned in modified docs against actual source code.
4. Check for any dummy test strings that could trip `gitleaks` (`'k'.repeat(24)` instead of `'vk-key-123'`).

### Stage 4 — Tier-3 Adversarial Critic Gate
- Fresh read-only Tier-3 subagent (see rules/08 §2 for the live model and effort) checks all 8 audit dimensions.
- Close EVERY `P0` and `P1` (and quick `P2`s), add regression tests, and re-run local verification until `VERDICT: APPROVE`.

### Stage 5 — Active Babysitter / Watchdog Protocol
Apply the following Git actions only inside the authorized scope. Local-only work ends with local verification, review and topic updates. No automatic publishing, deploys or merges by inference.

Use a single watcher per repo + PR + head SHA or task ID. Track pending checks, owner, last progress and deadline. Prefer completion events or one finite native watch. Rebind on a new SHA, ignore superseded successes, and verify the exact merge SHA. On timeout, cancellation, missing permissions, or a repeated identical failure, stop blind retries and report evidence to the coordinator. A monitor reports only. The coordinator handles fixes and authorized writes. Release watchers at completion.

1. **PR CI Babysitter:** Immediately start watching all PR checks (`gh pr checks <n> --watch --interval 15`) as a background task (reactive wakeup — zero manual sleep polling!).
2. **Automatic Failure Recovery:** If any check fails, immediately run `gh run view <id> --log-failed`, diagnose the true root cause, fix cleanly (never skip/weaken!), verify locally, push, and resume watching until **100% of checks pass**.
3. **Post-Merge `dev` Babysitter:** After merging the PR into `dev`, pull `dev` (`--ff-only`), verify all ref invariants (`dev`, `main`, tags, frozen diff = 0), and watch the post-merge `push` CI runs on `dev` (`gh run watch <id> --exit-status`) until green before reporting completion.
4. **Multi-Agent Swarm / Long-Task Watchdog:** When running parallel workers or overnight `/goal` tasks, assign a dedicated lightweight monitor/babysitter check (e.g., on a schedule/timer or wave barrier) to detect stalled agents, lock conflicts, forgotten branches, or skipped verification gates and unblock them immediately.
