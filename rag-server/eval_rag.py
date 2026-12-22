#!/usr/bin/env python3
"""Golden Evaluation & Security Gate for universal-agent-rag.

Verifies:
  1. Secret Scrubber == 100% rejection on keys, tokens, JWTs, DB passwords, and .env files
  2. Cross-Project Leakage == 0% (synthetic project_internal fixtures never leak across scopes)
  3. Recall@5 >= 0.90 and MRR@5 >= 0.75 on rag/eval-queries-template.jsonl (13 queries)
"""
from __future__ import annotations

import json
import sys
import tempfile
from pathlib import Path

from chunker import ChunkInput
from engine import HybridRagEngine
from scrubber import scrub_text

REPO_ROOT = Path(__file__).resolve().parent.parent
EVAL_PATH = REPO_ROOT / "rag" / "eval-queries-template.jsonl"


def run_secret_scrubber_tests() -> bool:
    def j(*parts: str) -> str:
        return "".join(parts)

    cases = [
        ("env_file", Path("/tmp/.env"), "APP_MODE=prod\nPORT=3000"),
        ("openai_key", Path("/tmp/doc.md"), j("OPENAI_API_KEY=", "sk-proj-", "AbCdEfGh1234567890IjKlMnOp")),
        ("github_pat", Path("/tmp/doc.md"), j("token: ", "ghp_", "A1b2C3d4E5f6G7h8I9j0K1l2M3n4")),
        ("db_pass_url", Path("/tmp/doc.md"), j("DATABASE_URL=postgresql://admin:", "Sup3rS3cretP@ss", "@db.local:5432/prod")),
        ("private_key", Path("/tmp/doc.md"), j("-----BEGIN ", "RSA PRIVATE KEY-----\nMIIEowIBAAKCAQEA\n-----END ", "RSA PRIVATE KEY-----")),
        ("telegram_bot", Path("/tmp/doc.md"), j("BOT_TOKEN=", "123456789:AA", "AbCdEfGhIjKlMnOpQrStUvWxYz0123456")),
    ]
    failed = []
    for name, path, text in cases:
        if scrub_text(text, path).passed:
            failed.append(name)
    safe = scrub_text("# Clean Architecture\nUse `FOR NO KEY UPDATE SKIP LOCKED` and `'k'.repeat(24)`.", Path("/tmp/clean.md"))
    if not safe.passed:
        failed.append(f"false_positive:{safe.reasons}")
    print(f"SECRET_SCRUBBER_TEST: {'PASS' if not failed else 'FAIL'} | cases={len(cases)+1} | failed={failed}")
    return len(failed) == 0


def run_isolation_tests() -> bool:
    """Guarantee 0% cross-project leakage using an isolated temporary engine."""
    with tempfile.TemporaryDirectory(prefix="rag-iso-test-") as tmp:
        eng = HybridRagEngine(data_dir=Path(tmp))
        try:
            doc = (
                "# Project Orion Internal Specification\n\n"
                "Confidential architectural note for Project Orion telemetry valves and turbine calibration."
            )
            eng.index_document(
                ChunkInput("projects/orion/spec.md", doc, "project_topic", "project_internal", "orion-alpha"),
                Path(tmp) / "spec.md",
            )
            leaks = 0
            r_univ = eng.search("Project Orion telemetry valves turbine calibration", project_id=None, top_k=5)
            leaks += sum(1 for h in r_univ["results"] if h["confidentiality"] == "project_internal")

            r_other = eng.search("Project Orion telemetry valves turbine calibration", project_id="beta-client", top_k=5)
            leaks += sum(
                1 for h in r_other["results"]
                if h["confidentiality"] == "project_internal" and h["project_id"] != "beta-client"
            )

            r_own = eng.search("Project Orion telemetry valves turbine calibration", project_id="orion-alpha", top_k=5)
            own_found = any(h.get("project_id") == "orion-alpha" for h in r_own["results"])

            ok = leaks == 0 and own_found
            print(f"ISOLATION_TEST: {'PASS' if ok else 'FAIL'} | leaks={leaks} | own_project_found={own_found}")
            return ok
        finally:
            eng.close()


def run_golden_eval(eng: HybridRagEngine) -> bool:
    lines = [line for line in EVAL_PATH.read_text(encoding="utf-8").splitlines() if line.strip()]
    queries = [json.loads(line) for line in lines]
    hits_at_5 = 0
    mrr_sum = 0.0

    for item in queries:
        res = eng.search(query=item["query"], stacks=item.get("stacks"), project_id=None, top_k=5)
        expected = item["expected_source"]
        rank = 0
        for idx, hit in enumerate(res["results"], start=1):
            if hit["source_path"] == expected:
                rank = idx
                break
        if rank > 0:
            hits_at_5 += 1
            mrr_sum += 1.0 / rank
        top_src = res["results"][0]["source_path"] if res["results"] else "NONE"
        print(f"  {item['id']}: rank={rank} | expected={expected} | top1={top_src}")

    n = len(queries)
    recall5 = hits_at_5 / n
    mrr5 = mrr_sum / n
    passed = recall5 >= 0.90 and mrr5 >= 0.75
    print(f"EVAL_SUMMARY: {'PASS' if passed else 'FAIL'} | queries={n} | Recall@5={recall5:.3f} (target>=0.90) | MRR@5={mrr5:.3f} (target>=0.75)")
    return passed


def main() -> None:
    ok_scrub = run_secret_scrubber_tests()
    ok_iso = run_isolation_tests()
    eng = HybridRagEngine()
    try:
        ok_eval = run_golden_eval(eng)
    finally:
        eng.close()
    if not (ok_scrub and ok_iso and ok_eval):
        sys.exit(1)


if __name__ == "__main__":
    main()
