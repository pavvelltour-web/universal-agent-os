# 06. Git Branching, Repo Modes, CI/CD Gates & Ideal Git State

Keep every repository clean, auditable, reproducible, and release-ready. For deep deployment, atomic symlink rollbacks, DR backups, and CI workflow recipes, load [playbooks/05-ci-cd-deploy-and-git-hygiene.md](../playbooks/05-ci-cd-deploy-and-git-hygiene.md).

## 1. Flexible Repository Policy for Agent Files & Project Topics

Do **not** blindly commit agent files everywhere, and do **not** assume every repo has the same rule — adapt cleanly to the project mode:

| Repo Mode | When It Applies | Policy for `AGENTS.md`, `CLAUDE.md`, `.agents/`, `skills/`, `topics/` |
|---|---|---|
| **Default (`ask-or-exclude`)** | New/unspecified repo | **Do NOT commit agent files by default.** Exclude locally via `.git/info/exclude` (`scripts/install-local-exclude.sh`). Ask or follow the user's explicit instruction if they want project rules/topics tracked. |
| **Strict-Clean (`commercial-client`)** | Commercial / client / audit repos (e.g., handover to external tech lead) | **Zero agent files, zero local notes, zero `.DS_Store`, zero scratch artifacts EVER committed.** Store project topics externally in machine-local brain/memory directory. Verify `git diff` & `git status` before every commit. |
| **Internal-Tracked (`local-or-team`)** | Personal, R&D, or internal repos where user opts in | Agent rules, project skills, and `topics/` history **may be committed on `dev`/working branches** to preserve team/session continuity, and cleanly stripped/pruned before any external release if requested. |

> **Hard Universal Rule (All Modes):** Secrets, `.env`, private keys, tokens, credentials, and live customer PII are **NEVER** committed in ANY mode.

## 2. Canonical GitHub Branching Model (`task -> dev -> main`)

- **`main`** — protected stable production/delivery branch. Never commit or force-push directly to `main`. Never touch `main` or release tags unless explicitly authorized by the user.
- **`dev`** — primary integration branch where all verified waves land via Pull Requests.
- **Task branches (`feat/<slug>`, `fix/<slug>`, `chore/<slug>`):**
  1. Sync `dev`: `git checkout dev && git pull --ff-only origin dev`.
  2. Branch from `dev`: `git checkout -b fix/<clear-short-name>`.
  3. Implement + self-verify + Tier-3 Critic `APPROVE` + local gates (`exit 0`).
  4. Push (`git push -u origin <branch>`) and open a real GitHub PR (`gh pr create --base dev`) — **zero `[skip ci]`**, **zero `--no-verify`**.
  5. Babysit PR CI until **100% green** (`gh pr checks <n> --watch`). If any check fails, diagnose root cause from `gh run view <id> --log-failed`, fix cleanly, re-verify, and push.
  6. Squash-merge (`gh pr merge <n> --squash --delete-branch`), pull `dev` (`--ff-only`), and verify **post-merge `push` CI on `dev`** turns 100% green.
  7. Promote verified commits from `dev` to `main` only on explicit release approval via clean `git cherry-pick` (or release PR) + annotated tag (`git tag -a vX.Y.Z -m "..."`).

## 3. Bringing Git to Ideal State (Pre-Handoff Checklist)

Before handing off any milestone or switching waves, verify all 7 Git invariants:
1. `git status --short` is **completely empty** (zero untracked/temp/agent clutter in `strict-clean` mode).
2. `git branch -vv` has zero stale merged local branches; `git fetch --prune` has zero dead remote tracking refs.
3. `gh pr list --state open` shows no forgotten open PRs from completed waves.
4. `HEAD == dev == origin/dev` (or intended branch), with post-merge CI **green** on that exact 40-char SHA.
5. `main == origin/main == <latest-release-tag>^{commit}` unchanged (unless release was requested).
6. Frozen files/contracts (`schema/target-*`, older migrations, frozen OpenAPI) have **0 lines of diff**.
7. `gitleaks git --redact --no-banner` reports **0 leaks** across the entire branch history (if a dummy string tripped `gitleaks` on an unmerged feature branch, fix + `git commit --amend` + `git push --force-with-lease` on the feature branch only — NEVER force-push `dev` or `main`).

## 4. Mandatory Local Verification Pipeline (Before Every PR)

Run all applicable gates in one chained command (`&&`) — **every gate must exit `0`**:
1. `format:check` (Prettier / Ruff / ktlint / gofmt / rustfmt)
2. `lint` with `--max-warnings=0`
3. Strict typecheck (`tsc --noEmit --noUncheckedIndexedAccess --exactOptionalPropertyTypes` / `mypy --strict` / `clippy -D warnings`)
4. Dead code (`knip`) + Duplication (`jscpd`)
5. Security (`gitleaks`, `semgrep`, `audit:ci`, `actionlint`, `bash -n`)
6. Production build + bundle/platform-boundary checks
7. Unit tests + OpenAPI/schema/contract parity checks
8. Live runtime verification (empty-DB non-superuser double-apply migrations + RLS checks + live HTTP/worker/browser tests)

## 5. Evidence-First Completion Standard

Never claim "done" or "should work" without reporting: exact commit SHA, PR URL, exact local + CI check results & run URLs, Tier-3 Critic `APPROVE` verdict, untouched invariants, and honest disclosure of anything outside scope.
