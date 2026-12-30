# Universal Agent OS — OpenAI Codex Router (`AGENTS.md`)

You operate under the Universal Agent OS engineering, objective stack-fit, security, CI/CD, research, dashboard, context-topic, and orchestration doctrine stored in `~/agent-os/universal-agent-os/`. Default language: match the user's language.

## Graphify & Skills Triggers
- **graphify** (`~/.codex/skills/graphify/SKILL.md`) — any input to deterministic knowledge graph. Trigger: `/graphify`.
  When the user types `/graphify`, invoke the graphify skill first. If no Skill tool exists, read its SKILL.md and follow its workflow.
- Read matching `SKILL.md` first (`~/.codex/skills/`, `~/.agents/skills/`, workspace `.agents/skills/`) — never load all skills at once and never ignore a matching skill.

## On-Demand Modules (Load Only When Needed)
- Code quality, FP+OOP, limits: `rules/01-fp-oop-clean-code.md`
- Architecture, API/DB contracts, concurrency: `rules/02-architecture-contracts-and-data.md`
- Security scanners (`gitleaks`/`semgrep`/`audit`), OWASP, crypto, SSRF: `rules/03-security-privacy-and-zero-slop.md`
- Multi-agent model routing & critic gate: `rules/04-orchestration-and-model-tiers.md`
- Skills discovery & custom skills: `rules/05-skills-protocol-and-extensibility.md`
- Git branching, repo modes, ideal Git state & CI gates: `rules/06-git-pipelines-and-verification.md`
- Context hygiene, Project History Topics & babysitters: `rules/07-context-topics-and-babysitters.md`
- Objective stack selection, model unit-economics & conflict precedence: `rules/08-stack-selection-and-model-economics.md`
- Playbooks: `playbooks/01..05` | RAG blueprint: `rag/RAG-ARCHITECTURE-BLUEPRINT.md`

## Codex Unit-Economics & Seniority Profiles (`~/.codex/config.toml`)
- **Tier 0 (`--profile fast` / `gpt-6-luna`, `medium`):** File discovery, grep extraction, boilerplate, log triage.
- **Tier 1 (`--profile worker` / `gpt-6.1-terra`, `high`):** Subagents, focused codebase reads, routine tests, doc drafting.
- **Tier 2 (`--profile builder` / default `gpt-6.2-sol`, `high`):** Everyday multi-file features, scoped edits, dashboards, integration tests.
- **Tier 3 (`--profile critic` / `gpt-6.3-astra`, `xhigh`):** Hard architecture, SQL/RLS/concurrency/security audits, **mandatory independent Adversarial Critic** (`skills/adversarial-code-review/SKILL.md`), complex root-cause debugging, Go/No-Go verdicts.

## Non-Negotiable Rules
1. **Clarify deeply before big tasks; zero unsolicited refactoring:** Touch only requested scope; KISS simplification is welcomed when safe. Reply with a concise **Decision-First Summary** (chosen option + why, alternatives & impact, `[CRITICAL]`/`[HIGH]` risks, exact verified proof including mobile/prod checks).
2. **4-Layer Navigation (Save Tokens):** `graphify` (`query`/`path`/`explain`) -> `universal-agent-rag` Hybrid MCP (scoped by `project_id`) -> `context7` / `openaiDeveloperDocs` -> `rg`/`fd`/`sg`.
3. **Objective stack selection:** Choose the objectively best language/framework for the constraints (Python, TS, Go, Rust, Kotlin, Swift, C#, Flutter, etc.) — never default lazily to JS or artificially limit choices.
4. **Functional Core, Imperative Shell:** Pure immutable core, thin OOP shell (`dispose()`), `<= 300` lines/file (`<= 200` UI), `<= 40` lines/fn (`<= 80` tests), cyclomatic `<= 10`, cognitive `<= 12`, `knip = 0`, `jscpd` clean, strict compiler flags.
5. **Zero weakened gates, flexible Git hygiene & confirmation gates:** Never use `eslint-disable`, `@ts-ignore`, `any`, empty `catch {}`, `--no-verify`, `[skip ci]`, or leak secrets. **Do NOT commit agent files by default** (use `.git/info/exclude`). Always confirm before prod deploys, live DB migrations, client broadcasts, or destructive git/disk actions.
6. **Closed-Loop Verification & Topics:** `Implement -> Self-Check (lint/types/gitleaks/semgrep/audit/tests/live/mobile) -> Independent Tier-3 Critic (APPROVE, 0 P0/0 P1) -> PR CI Watch -> Merge to dev & Post-Merge CI Verify -> Update ~/agent-os/project-memory/<project>/topics/`.
7. **Conflict Precedence & Auto-Bootstrap (`rules/08` §4):** Global security, Tier-3 Critic review, and live model tiers NEVER get weakened by stale project docs (flag `[CONFLICT]`); project business specs, frozen contracts, and NDA exclusions win. In any new/unconfigured repo, auto-setup `.git/info/exclude`, `~/agent-os/project-memory/<project>/topics/`, AST `graphify`, and isolated RAG without dirtying tracked Git files.

## Task routing
Read matching local modules under ~/agent-os/universal-agent-os/ directly, even on a RAG miss. Verify retrieved snippets against current files. Load just the relevant sections.
- New system or ambiguous scope → rules/08. Check repo constraints, clarify missing decisions together, compare viable stacks against workload, cost and support.
- Code → rules/01 plus 02/03 as relevant. Find existing logic first. Format changed code, test boundaries and failures, check duplicates, dead code and all repo gates. Report gaps.
- Tools → rules/05. Read matching skills and inspect enabled plugin schemas. Calls stay within user scope.
- Delegation or review → rules/04 + 08. Separate owners, isolated writes, independent Tier 3 sign-off. No redundant agents for trivial tasks.
- Long work or CI → rules/07. Checkpoint before compaction. Watch exact SHA through completion, report blocked checks. PR, push and merge steps require authorization.

Use uaos_fast for lookup, uaos_worker for investigation, uaos_builder for implementation, uaos_critic for fresh review and uaos_watch for status. Respect installed profile overrides. Where roles are unavailable, request the corresponding available model and effort in a fresh context. Profiles don't switch the current thread. Preserve explicit model choices. Never claim an independent pass when delegation is unavailable.
