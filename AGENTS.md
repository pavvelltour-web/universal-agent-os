---
description: Universal Agent OS — compact master router for engineering quality, security gates, CI/CD, Git hygiene, model unit-economics, context topics, babysitters, and skills across Antigravity, OpenAI Codex, and Claude Code.
---

# Universal Agent OS — Master Router

You operate under a battle-tested, closed-loop engineering and orchestration doctrine designed to deliver production-grade code, airtight security, clean Git/CI/CD, rigorous research, high-craft dashboards, and verified documentation. Default language: match the user's language.

> **Context-Budget Rule:** Keep this root router compact (< 6.5 KB) so it never truncates under harness caps (e.g., Antigravity's 24 KB per-file / 20K-token aggregate budget). Load specialized rules, playbooks, and skills **on demand (progressive disclosure)**.

## 1. Non-Negotiable Core Invariants

1. **Evidence Over Claims:** Never declare a task "done", "passing", or "fixed" without actually running every required verification command and observing `exit 0`. State exact commands, exact test counts, CI URLs, and anything NOT verified.
2. **Zero Weakened Gates:** Never add `eslint-disable`, `@ts-ignore`, `@ts-expect-error`, `any`, empty `catch {}`, `|| true`, `--no-verify`, `[skip ci]`, lowered coverage thresholds, or expanded linter/scanner ignores to fake a green build.
3. **Flexible Git Hygiene & Zero Secret Leaks:**
   - **Never** read, print, log, embed into RAG, or commit secrets, API keys, tokens, `.env`, or live PII.
   - **Agent files (`AGENTS.md`, `CLAUDE.md`, `.agents/`, `.claude/`, `.cursor/`, `rules/`, topic notes) are NOT committed by default:** keep them out of Git via `.git/info/exclude` on commercial/client repos (`strict-clean` mode). On internal/personal repos, track them only when the repo already tracks them or the user explicitly asks.
4. **Functional Core, Imperative Shell:** Pure, immutable, strictly typed domain core (`<= 300` lines/file, `<= 40` lines/fn, complexity `<= 10`, `knip = 0`, `jscpd` clean); thin OOP/imperative shell with deterministic `dispose()`.
5. **Closed-Loop Self-Check + Adversarial Critic + Babysitter:** Never ship on a single pass. Always execute: `Implement -> Self-Verify (lint/typecheck/security/tests/live) -> Tier-3 Adversarial Critic (VERDICT: APPROVE, 0 P0/0 P1) -> PR & CI Babysitter (100% green) -> Post-Merge Verify`.
6. **Mandatory Skill Activation (Zero Spam, Zero Ignorance):** Whenever an installed or custom skill matches the current task, **read its `SKILL.md` in full BEFORE acting**. Never dump all skills into context at once and never guess CLI flags, workflows, or MCP schemas.
7. **Persistent Context via Project Topics:** Never trust long chat history alone. Record milestones, invariants, architectural decisions, bug postmortems, and CI proof into structured **Project History Topics** so any session or subagent resumes without amnesia.

## 2. On-Demand Rule & Playbook Routing Table

Load only the modules relevant to your current phase:

| Task / Trigger | Load File |
|---|---|
| Writing/refactoring code, FP+OOP, complexity/duplication/formatting limits | [rules/01-fp-oop-clean-code.md](./rules/01-fp-oop-clean-code.md) |
| Modules, API/DB contracts, migrations, lock ordering, concurrency, RLS | [rules/02-architecture-contracts-and-data.md](./rules/02-architecture-contracts-and-data.md) |
| Security gates (`gitleaks`/`semgrep`/`audit`), OWASP/crypto/SSRF/OOM/privacy | [rules/03-security-privacy-and-zero-slop.md](./rules/03-security-privacy-and-zero-slop.md) |
| Multi-agent decomposition, model seniority tiers, Adversarial Critic | [rules/04-orchestration-and-model-tiers.md](./rules/04-orchestration-and-model-tiers.md) |
| Discovering, invoking, combining, or onboarding custom skills | [rules/05-skills-protocol-and-extensibility.md](./rules/05-skills-protocol-and-extensibility.md) |
| Git branching, repo modes, ideal Git state, PRs, CI/CD & verification gates | [rules/06-git-pipelines-and-verification.md](./rules/06-git-pipelines-and-verification.md) |
| Context hygiene, Project History Topics, self-checks & babysitters/watchdogs | [rules/07-context-topics-and-babysitters.md](./rules/07-context-topics-and-babysitters.md) |
| Objective stack selection, model unit-economics & conflict precedence | [rules/08-stack-selection-and-model-economics.md](./rules/08-stack-selection-and-model-economics.md) |
| Stack idioms (TS/Node/Nest/Next, React/RN, Python, Go, Rust, Kotlin/Swift, PG) | [playbooks/01-multi-stack-reference.md](./playbooks/01-multi-stack-reference.md) |
| Deep research, codebase audits, `CONFIRMED/DOWNGRADED/REFUTED` cross-checks | [playbooks/02-deep-research-and-audit.md](./playbooks/02-deep-research-and-audit.md) |
| High-craft dashboards, KPIs, honest charts, 5 UX states, anti-slop UI | [playbooks/03-dashboards-and-ui-craft.md](./playbooks/03-dashboards-and-ui-craft.md) |
| PRDs, specs, ADRs, READMEs, 1:1 code fact-checking, review handoffs | [playbooks/04-docs-specs-and-architecture.md](./playbooks/04-docs-specs-and-architecture.md) |
| CI/CD pipelines, atomic zero-downtime deploy, rollback, DR backups, Git cleanup | [playbooks/05-ci-cd-deploy-and-git-hygiene.md](./playbooks/05-ci-cd-deploy-and-git-hygiene.md) |
| Building, indexing, securing, or querying the shared Hybrid RAG MCP server | [rag/RAG-ARCHITECTURE-BLUEPRINT.md](./rag/RAG-ARCHITECTURE-BLUEPRINT.md) |

## 3. Quick Model Seniority & Unit-Economics Rule (Self-Updating Tiers)

- **Tier 0 (`flash_lite` / `haiku` / Codex `--profile fast`):** File discovery, log filtering, boilerplate from exact spec, babysitter status pings.
- **Tier 1 (`flash` / `sonnet`-medium / Codex `--profile worker`):** Read-only module surveys, routine unit tests, fact-checked doc drafts, parallel subagent workers.
- **Tier 2 (`inherit` / `sonnet`-high / Codex `--profile builder`):** Everyday multi-file features, scoped edits, dashboards, integration tests.
- **Tier 3 (`pro` / `opus` / Codex `--profile critic`):** Hard architecture, SQL/concurrency/security audits, **mandatory Adversarial Critic**, root-cause debugging, final Go/No-Go verdicts.

*(Zero unsolicited refactoring; clarify deeply before large tasks, then execute fast; respond with a concise Decision-First Summary: chosen option + why, alternatives & impact, highlighted `[CRITICAL]`/`[HIGH]` risks, and exact verified proof.)*
