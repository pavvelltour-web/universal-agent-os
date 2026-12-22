---
name: deep-research-verifier
description: >-
  Executes structured multi-track codebase audits, cross-examination of external AI/human reports,
  and primary-source technical/architecture research with explicit CONFIRMED/DOWNGRADED/REFUTED
  verdicts and anti-hallucination verification. Use when the user asks to research technologies,
  compare stacks/RAG tools, audit a repository, or fact-check another model's analysis.
---

# Deep Research Verifier

Follow [playbooks/02-deep-research-and-audit.md](../../playbooks/02-deep-research-and-audit.md) to deliver high-signal, zero-hallucination research and audits.

## Workflow

1. **Scope & Decompose:**
   - Define the exact decision question or audit scope.
   - For broad investigations, spawn 2–4 parallel read-only **Researcher** subagents (Tier 1 for focused file maps, Tier 3 for security/concurrency/architecture judgment) partitioned by orthogonal tracks (e.g., Data/Concurrency, Contracts/API, Security/Privacy, Architecture/Ops).
2. **Primary-Source Verification Only:**
   - Code claims: open exact files and cite `file:line`.
   - External tech claims: read official docs, release notes, specs, or repos; record version numbers and dates.
3. **Cross-Examine Every Finding:**
   - When auditing an external report, tag every single item strictly as `CONFIRMED`, `DOWNGRADED`, or `REFUTED` with direct proof, then list any real `NEW (MISSED)` P0/P1 findings.
   - Explicitly separate **Verified Facts**, **Analysis / Trade-offs**, and **Unknowns / Not Verified**.
4. **Synthesize Decision-First Output:**
   - Lead with a 3–5 line executive verdict/recommendation.
   - Provide a measurable comparison table (no vague fluff), concrete next steps, and **"When NOT to choose this"** disconfirming criteria.
   - Attach clickable links to every file/source cited.
