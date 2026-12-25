"""Unit tests for SQLite ManifestStore (incremental tracking, prune & scrub audit)."""
from __future__ import annotations

from pathlib import Path

from manifest import ManifestStore


def test_manifest_upsert_snapshot_and_delete(tmp_path: Path) -> None:
    store = ManifestStore(tmp_path / "manifest.sqlite")
    try:
        src_file = tmp_path / "rule.md"
        src_file.write_text("# Rule\n", encoding="utf-8")
        store.upsert_file(
            source_path="rules/demo.md",
            abs_path=src_file,
            source_hash="abc123",
            confidentiality="universal",
            project_id=None,
            doc_type="rule",
            point_ids=["p1", "p2"],
        )
        row = store.get_file("rules/demo.md")
        assert row is not None and row["source_hash"] == "abc123"

        snap = store.snapshot_stats(include_paths=True)
        assert snap["indexed_files"] == 1
        assert snap["abs_paths"] == [str(src_file)]
        assert snap["last_reindex_at"] is not None

        store.delete_files(["rules/demo.md"])
        assert store.get_file("rules/demo.md") is None
    finally:
        store.close()


def test_manifest_records_scrub_audit(tmp_path: Path) -> None:
    store = ManifestStore(tmp_path / "manifest.sqlite")
    try:
        store.record_blocked("projects/demo/.env", ("forbidden_filename:.env",))
        snap = store.snapshot_stats(include_paths=False)
        assert snap["blocked"] == 1
        assert snap["abs_paths"] == []
    finally:
        store.close()
