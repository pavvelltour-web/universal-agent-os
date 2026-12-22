# Playbook 02. Deep Research, Codebase Audits & Fact-Checking

Agents fail at research when they summarize opinions, trust claims from another model/doc without checking primary sources, or blur facts with guesses. Follow this rigorous investigative protocol.

## 1. The Adversarial Verification Principle

Never accept an assertion (whether from another AI audit, a README, an issue comment, or a web blog) at face value:

- **Codebase Audits:** Verify every single claim directly against the live repository (`file:line`, actual SQL, actual CI workflow, actual test output).
- **Web / Market / Tech Research:** Prefer **primary sources** (official docs, RFCs, release notes, changelogs, papers, benchmark code, GitHub repos) over SEO listicles or hearsay. Record publication/version dates — outdated framework/API advice is a bug.
- **Separate Three Epistemic Buckets Explicitly:**
  1. **Verified Fact:** Directly observed in file/command output/primary source (cite `file:line` or URL).
  2. **Inference / Trade-off:** Logical conclusion drawn from verified facts (label clearly as analysis).
  3. **Unknown / Unverified:** Information not accessible or not tested (state explicitly — NEVER fabricate).

## 2. Multi-Track Parallel Audit Pattern

For large repos, specs, or technical evaluations, split into **2–4 independent read-only research subagents** in parallel so each track stays focused and deep:

- **Track A — Data, State & Concurrency:** Schema, migrations, transactions, lock ordering, indexes, workers, idempotency, race conditions.
- **Track B — API, Contracts & Boundaries:** Endpoints, OpenAPI/GraphQL/RPC schemas, error envelopes, validation order, pagination, client parity.
- **Track C — Security, Privacy & Resilience:** Auth/RBAC/RLS, crypto, SSRF/OOM/DoS, secrets/PII, dependency supply chain.
- **Track D — Architecture, Code Quality & Ops:** FP/OOP boundaries, dead code/duplication, CI/CD pipelines, monitoring, docs accuracy.

The Coordinator collects all tracks, **cross-examines every finding personally** (eliminating false positives and deduplicating overlaps), and produces one unified prioritized report.

## 3. Cross-Examination Verdict Table (For Auditing External Reports / PRs)

When reviewing an audit report produced by another model, engineer, or scanner, classify EVERY finding into exactly one verdict:

| Verdict | Meaning | Required Proof |
|---|---|---|
| **CONFIRMED** | Real issue at the reported severity | Exact `file:line` + concrete exploit/failure path + fix |
| **DOWNGRADED** | Real issue, but severity is lower than claimed (e.g., P0 -> P2) | Exact `file:line` + mitigating guard that bounds impact |
| **REFUTED** | False positive / already handled / misread code | Exact `file:line` proving the protection already exists |
| **NEW (MISSED)** | Real P0/P1 bug the original reviewer missed | Exact `file:line` + concrete repro/exploit path |

## 4. Technical / Product / Competitive Research Structure

When asked to research a technology, vendor, library, architecture choice, or RAG stack:

1. **Executive Decision First (3–5 lines):** Clear recommendation + why + single biggest risk/trade-off.
2. **Comparison Matrix:** Structured table across concrete, measurable criteria (latency, cost, license, local vs cloud, maintenance burden, failure modes, fit for current stack) — no vague adjectives like "fast" or "scalable".
3. **Deep-Dive on the Recommended Option:** Architecture diagram (Mermaid), integration steps, concrete gotchas/limits (rate limits, context budgets, lock-in, version quirks).
4. **Disconfirming Evidence ("When NOT to use this"):** Explicitly list conditions under which the runner-up beats the recommended choice.
5. **Primary Citations:** Clickable links to exact docs/files/benchmarks with versions and dates.

## 5. Anti-Hallucination Checklist (Before Submitting Any Research Report)

- Did I verify every version number, CLI flag, config key, and pricing/limit claim against a primary source?
- Did I check every file path, line number, function name, and count directly via tools (zero memory guessing)?
- Did I clearly flag anything that could not be verified live?
- Is the recommendation actionable in the next 15 minutes (concrete steps, commands, or config snippets)?
