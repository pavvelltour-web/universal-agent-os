# 03. Security, Vulnerability Scanning, Privacy, Crypto & Zero AI-Slop

Treat every external input, network boundary, database query, CI workflow, dependency, log line, and LLM output as adversarial until verified.

## 1. Mandatory Automated Security Scanners (Run Before Every PR)

Run every applicable security scanner and require **zero errors / zero leaks**:

| Security Gate | Exact Command (Canonical) | What It Catches |
|---|---|---|
| **Full-History Secret Scan** | `gitleaks git --redact --no-banner` | API keys, JWTs, DB URLs, private keys across the **entire Git commit history** (not just working tree!). |
| **Static Code-Hole Scan (SAST)** | `semgrep scan --config p/ci --metrics off --disable-version-check --error` | SQLi, XSS, SSRF, command injection, unsafe regex/eval, broken crypto, path traversal. |
| **Supply-Chain Audit** | `npm audit --omit=dev --audit-level=high && npm audit --audit-level=critical` *(or `pip-audit`, `govulncheck`, `cargo audit`)* | Known CVEs in runtime (`0 high`) and dev (`0 critical`) dependencies. |
| **CI Workflow Security** | `actionlint` + pinned 40-char Action SHAs | Script injection `${{ github.event... }}`, unpinned third-party actions, broken workflow syntax. |
| **Shell Script Safety** | `bash -n scripts/**/*.sh infra/bin/*.sh` | Syntax bugs, unquoted expansions, broken fail-fast guards. |

> **Never silence scanners:** If `gitleaks` flags a dummy test string (e.g., `'vk-key-123'`), replace it with a zero-entropy generator (`'k'.repeat(24)`) and amend the unmerged feature branch — never add blanket ignore rules!

## 2. Manual Adversarial Vulnerability Checklist (OWASP + API + DB)

Automated scanners miss business-logic and concurrency holes. Explicitly audit every PR against these 10 attack classes:
1. **Broken Object-Level Auth (IDOR) & UUID Oracles:** Can User B read/mutate User A's resource by guessing a UUID? Does an endpoint leak resource existence via `403` vs `404` or `422` before auth?
2. **Privilege Escalation & Role Confusion:** Can a standard user invoke staff/worker/admin SQL functions or routes? Is `FORCE RLS` active and verified under non-superuser roles?
3. **Injection & Deserialization:** Any raw string interpolation in SQL, shell commands, HTML, or RegExp? Are unknown JSON fields and unknown query params rejected (`422`)?
4. **Race Conditions, TOCTOU & Double-Spend:** Can parallel requests double-consume credits/grants, bypass capacity caps, or deadlock (`40P01`)?
5. **Cryptographic Flaws:** Constant-time comparison on canonical bytes? Fresh 96-bit IVs + context AAD? Domain-separated keys (`HKDF`)?
6. **SSRF & Outbound DoS:** HTTPS-only, `redirect: 'error'`, full IPv4 + IPv6 private/reserved blocklist, streaming response byte cap, timeouts linked to client disconnect?
7. **Input/Memory DoS:** Path-scoped JSON body limits (`4 KiB` default, `16 KiB` allowlisted routes), bounded LRU rate limiters, hard SQL `LIMIT` & `statement_timeout`?
8. **CSRF / CORS / Host / Proxy Spoofing:** Validated `Host`, `Origin`, `Sec-Fetch-Site`, session-bound `X-CSRF-Token`, loopback-only trust for `X-Real-IP` / `X-Forwarded-Proto`?
9. **Privacy & Data Minimization:** Zero PII/tokens/query strings in logs (`log_parameter_max_length = 0`), explicit allowlist projections (no `SELECT *` dumps), anti-triangulation for coarsened locations?
10. **Upload / Attachment Safety:** Ownership, AV `clean` state, non-expired `retention_until`, server-checked `size_bytes` and detected MIME allowlist (never trust client `Content-Type`).

## 3. Cryptographic & Network Hardening Details

- **HKDF Key Separation:** Derive independent 256-bit subkeys from master secret (`>= 32` bytes) + key version for OTP HMAC, lookup hashes, PII AES-256-GCM, MFA seeds, CSRF, signed tokens/cursors, and geo coarsening. Support seamless `current` + `previous` key rotation.
- **Zero Base64url Trailing-Bit Malleability:** A 43-char base64url SHA-256 HMAC has 2 unused padding bits in its final char — decoding to raw bytes before `timingSafeEqual` accepts 3 forged signatures! Always compare **canonical `'utf8'` ASCII strings** of identical length in `timingSafeEqual`.
- **Password Anti-Oracle:** Hash passwords in app memory (`bcrypt`/`argon2id`) with concurrency caps; execute dummy comparisons for unknown accounts to eliminate timing oracles.
- **Anti-SSRF Full IPv4 + IPv6 Expansion:** Strip brackets and trailing dots (`localhost.`, `svc.local.`), reject zone IDs (`%eth0`), block all private/special IPv4 (`0/8`, `10/8`, `100.64/10`, `127/8`, `169.254/16`, `172.16/12`, `192.0.0/24`, `192.0.2/24`, `192.168/16`, `198.18/15`, `198.51.100/24`, `203.0.113/24`, `224/4+`), and expand IPv6 into 8 numeric hextets blocking `::/96`, IPv4-mapped private, RFC 2765 IPv4-translated (`::ffff:0:0:0/96`), NAT64 (`64:ff9b::/96`, `64:ff9b:1::/48`), discard (`0100::/64`), 6to4 (`2002::/16`), doc (`2001:db8::/32`), ULA (`fc00::/7`), link-local (`fe80::/10`), and multicast (`ff00::/8`).
- **Outbound Streaming Cap:** Enforce both `Content-Length` pre-check and streaming `reader.read()` byte cap (e.g., `256 KiB`), calling `reader.cancel()` on overflow or non-2xx.
- **Anti-Triangulation Geo Privacy:** Derive coarsened public coordinates deterministically from a keyed HMAC over a **stable spatial grid cell + actor/territory** — never mix per-request fields (`deadline_at`, `request_id`) into the seed! Shift boundary fallbacks inward from `±179.99°` / `±89.99°`.

## 4. Secrets Hygiene & Zero AI-Slop

- Never store real credentials, keys, `.env`, `BuildConfig`, `local.properties`, or live user PII in repos, tests, snapshots, logs, or RAG stores.
- Zero commented-out dead code, stray `console.log`, unlinked `TODO`s, mock fallbacks in production code, or technical jargon/raw error codes in user-facing UI copy.
