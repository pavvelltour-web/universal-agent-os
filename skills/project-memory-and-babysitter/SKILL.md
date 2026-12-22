---
name: project-memory-and-babysitter
description: >-
  Maintains persistent Project History Topics across long multi-wave sessions and executes the
  closed-loop Self-Check -> Tier-3 Critic -> CI Babysitter -> Post-Merge Verification workflow.
  Use on multi-wave engineering projects, long-running tasks, before context compaction, or when
  monitoring PRs, CI runs, deployments, and parallel subagent swarms.
---

# Project Memory Topics & Babysitter Protocol

Follow [rules/07-context-topics-and-babysitters.md](../../rules/07-context-topics-and-babysitters.md) so complex projects keep clean institutional memory and never ship half-verified work.

## 1. Initializing or Updating Project History Topics

Choose storage location based on the repo's policy mode (`rules/06`):
- **Commercial / `strict-clean` repo:** `~/agent-os/project-memory/<project-slug>/topics/` (outside Git — zero repo pollution!).
- **Internal / personal repo (when user explicitly opts in):** `docs/agent-topics/` on `dev`.

Maintain these 6 concise Markdown topics (zero secrets or live PII ever):
1. `00-INDEX.md` — current stage, active branch, latest green `dev`/`main`/tag SHAs, frozen files, open blockers.
2. `01-architecture-and-invariants.md` — boundaries, DB roles, lock order, RLS/security invariants.
3. `02-decisions-log.md` — dated ADRs (Decision, Rationale, Rejected Options).
4. `03-bugs-and-postmortems.md` — real P0/P1 bugs caught (Symptom, Root Cause `file:line`, Fix, Regression Test) — feeds RAG directly.
5. `04-verification-and-ci-log.md` — PR #, commit SHA, test counts, Critic verdict, green CI URLs.
6. `05-open-questions-and-handoffs.md` — unresolved questions + exact stakeholder handoff messages.

Update `00-INDEX.md` and relevant topics **immediately after every merged PR** and **before compacting context**.

## 2. Executing the Closed-Loop Babysitter Sequence

For every wave / PR:
1. **Self-Check:** Run `git status --short`, `git diff --stat`, ALL static/lint/typecheck/security (`gitleaks`, `semgrep`, `audit`) + unit + live runtime tests, and 1:1 doc fact-checking.
2. **Tier-3 Critic Gate:** Invoke an independent read-only senior critic (`skills/adversarial-code-review/SKILL.md`). Close every P0/P1 finding and re-verify locally until `VERDICT: APPROVE`.
3. **PR CI Babysitter:** Open PR (`gh pr create --base dev`) and watch all checks reactively (`gh pr checks <n> --watch --interval 15`). On any failure: read `gh run view <id> --log-failed`, fix root cause cleanly, re-verify, push, and re-watch until 100% green.
4. **Merge & Post-Merge Babysitter:** Squash-merge (`gh pr merge <n> --squash --delete-branch`), sync `dev` (`git pull --ff-only`), verify all Git invariants (`main`, tags, frozen diff = 0, clean `git status`), and watch post-merge `dev` push CI (`gh run watch <id> --exit-status`) until green.
5. **Record History:** Append wave summary + green CI URLs to `00-INDEX.md` and `04-verification-and-ci-log.md`.
