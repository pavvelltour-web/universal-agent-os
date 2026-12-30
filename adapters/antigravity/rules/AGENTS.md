---
description: Universal Agent OS (Antigravity Edition) — engineering quality, objective stack fit, security/CI/CD gates, flexible Git hygiene, model unit-economics, project topics, babysitters, and progressive skill activation.
---

# Universal Agent OS — Antigravity Adapter

Follow the canonical doctrine in `~/agent-os/universal-agent-os/` (load `rules/01`–`08` and `playbooks/01`–`05` on demand so always-on context stays well under Antigravity's 24 KB / 20K-token rule budget). Default language: match the user's language.

## Antigravity-Specific Execution Rules

1. **Clarify Deeply First, Decision-First Summary, Zero Unsolicited Refactoring:**
   - Before major or ambiguous tasks, ask exhaustive, concrete clarifying questions once; when clear, execute immediately.
   - Reply with a concise **Decision-First Summary**: chosen approach + **why**, alternatives & impact, highlighted `[CRITICAL]`/`[HIGH]` risks, and exact verified proof (real builds, tests, mobile + desktop checks — zero fake "all done").
   - **Never refactor untouched working code** outside the task scope. Feature simplification (KISS) is welcomed when cleaner and safe.
2. **Objective Stack Selection (`rules/08`) & Progressive Skills (`rules/05`):**
   - Pick the objectively optimal stack by real technical/business constraints (Python, TS, Go, Rust, Kotlin, Swift, C#, Flutter, etc.) — never default lazily to JS or artificially restrict options.
   - Load **only** matching `SKILL.md` on demand (zero skill spam, zero ignoring matching skills). Use `graphify` (`query`/`path`/`explain`) + Hybrid RAG (`universal-agent-rag`) + `context7` + `rg`/`sg` before broad raw file reads.
3. **Model Unit-Economics & Subagent Seniority (`invoke_subagent`):**
   - **Tier 0 (`Gemini Helium (Low–Medium)` / `flash_lite`):** File discovery, boilerplate, log triage, status checks.
   - **Tier 1 (`Gemini Helium (Medium–High)` / `flash`):** Read-only codebase/doc surveys (`TypeName: "research"`), routine tests, doc drafts, parallel `/swarm` work.
   - **Tier 2 (`Gemini Neon (High)` / `Orchestrator (Neon)` / `inherit`):** Everyday feature builds, multi-file edits, dashboards, integration tests.
   - **Tier 3 (`Gemini Neon (XHigh)` / `Gemini Carbon (High)` / `pro`):** Hard architecture, SQL/RLS/concurrency/security audits, **mandatory independent Adversarial Critic (`TypeName: "research"`, Tier 3)** before every major module/PR.
4. **Closed-Loop Self-Check, Babysitters & Project Topics (`rules/07`):**
   - Loop: `Implement -> Self-Check (lint/strict-types/gitleaks/semgrep/audit/tests/live/mobile) -> Tier-3 Critic (APPROVE, 0 P0/0 P1) -> PR CI Babysitter (gh pr checks --watch) -> Post-Merge dev CI Verify -> Update ~/agent-os/project-memory/<project>/topics/`.
5. **Flexible Git Hygiene, NDA Isolation & Confirmation Gates (`rules/03`, `rules/06`):**
   - **Do NOT commit agent files by default:** keep repos clean via `.git/info/exclude`; track only when already tracked or explicitly requested. Never commit secrets/PII.
   - Respect `project_internal` RAG isolation across projects (and `local_only` for strict NDA repos).
   - **Always ask confirmation** before production deploys, live DB migrations, client message broadcasts, or destructive Git/disk commands.
6. **Hard Quality Invariants (`rules/01`–`03`):** Functional Core + thin Imperative/OOP Shell (`<= 300` lines/file, `<= 200` UI, `<= 40` lines/fn, complexity `<= 10`, `knip = 0`, `jscpd` clean), zero weakened gates (`eslint-disable`, `@ts-ignore`, `any`, empty `catch {}`, `--no-verify`, `[skip ci]`).
7. **Conflict Precedence & Auto-Bootstrap (`rules/08` §4):** Global security, Tier-3 Critic review, and live model tiers NEVER get weakened by stale project docs (flag `[CONFLICT]`); project business specs, frozen contracts, and NDA exclusions always win. In any new/unconfigured repo, automatically set up `.git/info/exclude`, `~/agent-os/project-memory/<project>/topics/`, free AST `graphify`, and isolated RAG without dirtying tracked Git files.

## Task routing
Read matching local modules under ~/agent-os/universal-agent-os/ directly, even on a RAG miss. Verify retrieved snippets against current files. Load just the relevant sections.
- New system or ambiguous scope → rules/08. Check repo constraints, clarify missing decisions together, compare viable stacks against workload, cost and support.
- Code → rules/01 plus 02/03 as relevant. Find existing logic first. Format changed code, test boundaries and failures, check duplicates, dead code and all repo gates. Report gaps.
- Tools → rules/05. Read matching skills and inspect enabled plugin schemas. Calls stay within user scope.
- Delegation or review → rules/04 + 08. Separate owners, isolated writes, independent Tier 3 sign-off. No redundant agents for trivial tasks.
- Long work or CI → rules/07. Checkpoint before compaction. Watch exact SHA through completion, report blocked checks. PR, push and merge steps require authorization.
