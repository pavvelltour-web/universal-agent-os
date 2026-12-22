---
name: docs-fact-checker
description: >-
  Writes and audits READMEs, architecture docs, PRDs, ADRs, changelogs, ops guides, and review
  handoffs with mandatory 1:1 factual verification against the live codebase (routes, counts,
  migrations, roles, env vars, commands). Use when creating, updating, or reviewing technical
  documentation or preparing a milestone handoff message.
---

# Docs Fact-Checker

Follow [playbooks/04-docs-specs-and-architecture.md](../../playbooks/04-docs-specs-and-architecture.md) so every documented claim is 100% verified against real source code.

## Mandatory Pre-Write Verification Commands

Never write counts, route names, migration filenames, roles, or env vars from memory. Run direct checks first:
1. **Routes:** Grep controller/router decorators and count exact paths + HTTP methods.
2. **Migrations:** List `schema/migrations/` (or migration folder) and copy exact filenames verbatim.
3. **DB Security / Ownership:** Verify `OWNER TO`, `SECURITY DEFINER` vs `SECURITY INVOKER`, and `GRANT EXECUTE` directly in SQL files.
4. **Env Vars:** Compare `.env.example` and docs against the actual config loader (`config.ts` / `settings.py`).
5. **CLI Commands:** Verify every documented command exists in `package.json` / `Makefile` / `scripts/`.

## Authoring & Quality Checklist

- Lead with the high-level summary/architecture, followed by exact verified details.
- Quote all Mermaid node labels containing special characters (`id["Label (Detail)"]`); use only standard diagram types (`flowchart`, `sequenceDiagram`, `stateDiagram-v2`, `classDiagram`, `erDiagram`).
- Use clickable relative or `file://` links for all referenced files.
- Keep prose crisp, plain, and free of AI filler.
- In milestone handoffs, always include: repo URL, branch, exact 40-char commit SHA, green CI run URLs, untouched invariants (`main`/tags/staging), and explicit out-of-scope boundaries.
