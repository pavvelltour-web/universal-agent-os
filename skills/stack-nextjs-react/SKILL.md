---
name: stack-nextjs-react
description: >-
  Focused engineering checklist for Next.js (App Router), React 19, TypeScript,
  Tailwind/UI, and PostgreSQL/Supabase web apps. Load when building or
  refactoring frontend/fullstack TypeScript/JavaScript code.
---

# Stack Playbook: Next.js + React + TypeScript + Web UI

## Architecture & Correctness
- Default to Server Components; add `'use client'` only at interactive leaves.
- Keep secrets, service-role keys, and direct DB writes strictly server-side (Route Handlers / Server Actions / backend services).
- Validate external inputs with Zod (or existing repo validator) at API/action boundaries.
- Enforce auth & tenant isolation in backend/SQL (RLS or explicit `workspace_id`/`owner_id` predicates), never rely only on UI hiding.
- Avoid `any` and unsafe casts; fix root type mismatches rather than silencing them with `@ts-ignore`.

## UI / UX Craft
- For structured operational dashboards, admin panels, or visual overhauls, load the `dashboard-architect` skill (or your workspace UI workbench skill).
- Preserve existing design tokens, responsive breakpoints (mobile + desktop), and i18n/multilingual copy conventions of the repo.

## Live Docs & Navigation
- Use **Context7** MCP before relying on fast-changing Next.js / React / Supabase / Tailwind / Drizzle APIs.
- Query `graphify query "<topic>"` before modifying shared state, routing, or schema-coupled modules.

## Verification Gate (Run Before Reporting Done)
1. `npx tsc --noEmit` (or repo's `typecheck` script).
2. Targeted `eslint` / `vitest` / `playwright` check for touched flows.
3. For build-sensitive changes: run the repo's real production build (`pnpm build` / `npm run build`).
