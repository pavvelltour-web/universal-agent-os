---
name: skill-router-and-authoring
description: >-
  Discovers, validates, onboards, routes, and authors agent skills across Antigravity, Claude Code,
  and Codex. Use when adding new user or third-party skills, organizing a shared skill library,
  diagnosing why an agent failed to invoke a skill, or creating a new SKILL.md package.
---

# Skill Router & Authoring

Ensure every installed and custom skill is cleanly packaged, discoverable across Antigravity, Claude Code, and Codex, and actually invoked at the right moment without bloating context.

## When Onboarding Additional Skills (User or Third-Party)

1. **Inspect Incoming Skill Directory:** Verify it contains `<lowercase-hyphen-name>/SKILL.md` with valid YAML frontmatter:
   ```yaml
   ---
   name: lowercase-hyphen-id
   description: >-
     Third-person trigger description explaining WHAT the skill does and exact WHEN triggers
     (keywords, file types, tools, user intents) that must activate it.
   ---
   ```
2. **Audit Quality & Budget:**
   - Keep `SKILL.md` concise (`<= 6 KB`, actionable steps + validation + pitfalls).
   - Move bulky tables, templates, API manuals, or long examples into `references/` and link them with relative links so agents load them only on demand.
   - Move multi-step shell routines into `scripts/` (executable, fail-fast `set -euo pipefail`, zero hardcoded secrets).
   - Verify the skill does **not** contradict core security invariants (no secret dumping, no `--no-verify`, no weakening lint/CI gates).
3. **Wire Once, Share Everywhere (Single Source of Truth):**
   - Store all skills in one canonical directory outside product repos (e.g., `~/agent-os/skills/` + `~/agent-os/custom-skills/`).
   - **Antigravity:** Add paths to `~/.gemini/config/skills.json` (or workspace `.agents/skills.json`) under `"entries"`.
   - **Claude Code:** Symlink each skill folder into `~/.claude/skills/<name>`.
   - **Codex:** Symlink each skill folder into `~/.agents/skills/<name>`.
4. **Update Skill Routing & RAG Index:**
   - If total installed skills exceed ~25–30, keep concise trigger descriptions in the harness and index all `SKILL.md` + `references/` into the RAG knowledge store with `doc_type: "skill_reference"` and `skill_id`.

## Runtime Invocation Checklist (For Every Agent Turn)

1. Before calling domain tools or editing code, match the user request against all registered skill descriptions.
2. Load every matching `SKILL.md` **first**; if multiple skills match (e.g., Postgres + NestJS + Security), combine them explicitly and note precedence (`Safety/Repo Contract > Domain Skill > Generic Rule`).
3. Never guess CLI flags, script paths, or MCP tool schemas covered by an installed skill.
4. Validate the skill library after edits with `scripts/validate-pack.mjs`.
