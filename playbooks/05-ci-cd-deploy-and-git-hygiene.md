# Playbook 05. CI/CD Pipelines, Atomic Deployments, Rollbacks & Ideal Git State

Production reliability starts in CI and ends with reproducible, zero-downtime, automatically reversible deployments.

---

## 1. Hardened CI Pipeline Architecture (GitHub Actions)

Every repository's CI must be deterministic, supply-chain safe, and impossible to silently bypass:

1. **Pin All Actions to 40-Character Commit SHAs:** Never use mutable tags like `@v4` or `@main` — pin `actions/checkout@<40-char-sha>` with a version comment.
2. **Minimal `GITHUB_TOKEN` Permissions:** Declare top-level `permissions: { contents: read }` and elevate per-job only when strictly required.
3. **Zero Script Injection:** Never interpolate untrusted `${{ github.event.pull_request.title }}` or branch names directly inside `run:` shell commands — pass via `env:` variables.
4. **Lint Your Own Pipeline:** Run `actionlint` on `.github/workflows/*.yml` and `bash -n` on every shell script (`scripts/**/*.sh`, `infra/bin/*.sh`) inside CI.
5. **Reproducible Dependency Installs:** Always run `npm ci --ignore-scripts --no-audit --no-fund` (or frozen lockfile equivalents `uv sync --frozen`, `cargo --locked`) so rogue postinstall scripts cannot execute in CI.
6. **Real Ephemeral Service Verification:** Run database migrations **twice** from an empty PostgreSQL/PostGIS container under a non-superuser role, execute DB security/RLS checks, run live smoke/integration tests, and verify contracts + `gitleaks` + `semgrep` + `audit:ci`.
7. **Zero Unreviewed Artifact Leakage:** Do not upload `.env`, DB dumps, or sensitive logs as workflow artifacts.

---

## 2. Atomic Zero-Downtime CD & Rollback Blueprint

Never deploy by running `git pull` inside a live production directory! Use immutable timestamped releases with atomic symlink swaps and automatic rollback:

1. **Strict Ref Verification (Fail-Closed):**
   - Deploy ONLY `main` (`origin/main^{commit}`) or a verified **annotated Git tag** (`git cat-file -t refs/tags/<ref> == tag` — reject lightweight tags and arbitrary branches).
   - Export clean code via `git archive <exact-40-char-sha>` into `/opt/<app>/releases/<stamp>-<sha>/` (zero risk of dirty working trees!).
2. **Least-Privilege Secret & Process Isolation:**
   - Separate `0600` env files per process: `api.env` (`app_api` + `app_auth`), `worker.env` (`app_worker`), `realtime.env` (`app_realtime`), `migrate.env` (`root:root`, `app_migrate` — **never** readable by runtime systemd units!).
   - Pass Git/deploy tokens via `--token-stdin` / ephemeral `GIT_ASKPASS`, never in `argv` or `.git/config`.
3. **Build & Forward-Only Migration Phase:**
   - Build cleanly (`npm ci --include=dev --ignore-scripts && npm run build && npm prune --omit=dev --ignore-scripts`).
   - Run forward-only migrations via `migrate.env` BEFORE flipping traffic (ensure every migration is backward-compatible with the currently running release during the brief switch window).
4. **Atomic Cutover + Health Gate + Automatic Rollback:**
   - Flip symlinks atomically (`ln -sfn <new-release> /opt/<app>/current.tmp && mv -Tf current.tmp current`).
   - Reload/restart `systemd` units (`api`, `worker`, `realtime`) and verify `/v1/health`, TLS handshake, and `systemctl is-active`.
   - On **any** failure inside a `trap`, automatically restore previous symlinks, restart previous services, and exit non-zero!
5. **Release Manifest & Retention:**
   - Atomically write `/opt/<app>/config/last-deploy.json` (`deployedAt`, `ref`, exact 40-char SHAs of all deployed repos).
   - Keep the last `5` releases on disk for instant manual rollback.

---

## 3. Backups, TLS Perimeter & Observability

- **Automated Verified Backups:** Daily `pg_dump --format=custom` using a dedicated read-only `backup` role (`BYPASSRLS` + `pg_read_all_data`, `NOSUPERUSER`, `.pgpass` `0600`, preserving owners & ACLs) + `pg_dumpall --globals-only --no-role-passwords`, verified immediately with `pg_restore --list` + `.sha256` checksums. Run monthly DR restore drills into a temporary database verifying `0` `PUBLIC` function grants and valid `SECURITY DEFINER` owners.
- **HTTPS / Reverse Proxy Hygiene:** Reject unknown `Host` (`444` / `ssl_reject_handshake on`), enforce `TLSv1.2+`, `HSTS`, real `Host`/`Origin`/`X-Forwarded-Proto`/`X-Real-IP` forwarding without spoofing, and block plain HTTP access to `/staff` or admin paths at both Nginx and application guard layers.
- **Sanitized Structured Observability:** Emit structured JSON error logs to `stderr` (`journald` -> OpenTelemetry Collector / Monium / Grafana Loki) with `request_id`, `status`, `code`, `cause_code` — zero PII, zero tokens, zero query strings.

---

## 4. Bringing Any Git Repository to "Ideal State"

Run this exact cleanup & audit sequence at the end of every milestone:

```bash
# 1. Sync main & dev cleanly and prune dead remote branches
git fetch origin --prune --tags
git checkout dev && git pull --ff-only origin dev

# 2. Delete merged local task branches (never delete main or dev)
git branch --merged dev | grep -vE '^\*|^\s*(main|dev)$' | xargs -r git branch -d

# 3. Verify clean working tree & zero open stale PRs
git status --short
git branch -vv
gh pr list --state open

# 4. Verify exact commit parity & untouched frozen/release refs
git rev-parse HEAD dev origin/dev main origin/main

# 5. Verify zero diff against frozen paths (example)
# git diff <frozen-tag>..dev -- schema/target/ api/openapi.json

# 6. Verify 0 secrets across full commit history
gitleaks git --redact --no-banner

# 7. Verify post-merge CI is 100% green on current dev HEAD
gh run list --branch dev --commit "$(git rev-parse HEAD)" --limit 5
```

**Promoting `dev` -> `main` (ONLY when user approves release):**
```bash
git checkout main && git pull --ff-only origin main
git cherry-pick -x <verified-dev-sha>
git push origin main
git tag -a v1.x.y -m "Release v1.x.y"
git push origin v1.x.y
```
