"""SQLite File Manifest & Secret-Scrub Audit Store (Imperative Shell Helper).

Tracks SHA-256 hashes and Qdrant point IDs per indexed source file so incremental
re-indexing skips unchanged files and prunes deleted files with zero zombie chunks.
"""
from __future__ import annotations

import datetime as dt
import json
import sqlite3
from pathlib import Path
from typing import Any


class ManifestStore:
    """Thin SQLite persistence wrapper for indexed file tracking and scrub audit."""

    def __init__(self, db_path: Path) -> None:
        self._conn = sqlite3.connect(str(db_path), check_same_thread=False)
        self._conn.row_factory = sqlite3.Row
        self._init_schema()

    def _init_schema(self) -> None:
        self._conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS indexed_files (
                source_path TEXT PRIMARY KEY,
                abs_path TEXT NOT NULL,
                source_hash TEXT NOT NULL,
                confidentiality TEXT NOT NULL,
                project_id TEXT,
                doc_type TEXT NOT NULL,
                chunk_ids_json TEXT NOT NULL,
                indexed_at TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS scrub_audit (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                checked_at TEXT NOT NULL,
                source_path TEXT NOT NULL,
                reasons TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS meta (
                key TEXT PRIMARY KEY,
                value TEXT NOT NULL
            );
            """
        )
        self._conn.commit()

    def record_blocked(self, source_path: str, reasons: tuple[str, ...]) -> None:
        self._conn.execute(
            "INSERT INTO scrub_audit (checked_at, source_path, reasons) VALUES (?, ?, ?)",
            (dt.datetime.now(dt.UTC).isoformat(), source_path, ",".join(reasons)),
        )
        self._conn.commit()

    def get_file(self, source_path: str) -> sqlite3.Row | None:
        return self._conn.execute(
            "SELECT source_hash, chunk_ids_json FROM indexed_files WHERE source_path = ?",
            (source_path,),
        ).fetchone()

    def upsert_file(
        self,
        source_path: str,
        abs_path: Path,
        source_hash: str,
        confidentiality: str,
        project_id: str | None,
        doc_type: str,
        point_ids: list[str],
    ) -> None:
        now = dt.datetime.now(dt.UTC).isoformat()
        self._conn.execute(
            """
            INSERT INTO indexed_files
                (source_path, abs_path, source_hash, confidentiality, project_id, doc_type, chunk_ids_json, indexed_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(source_path) DO UPDATE SET
                abs_path=excluded.abs_path, source_hash=excluded.source_hash,
                confidentiality=excluded.confidentiality, project_id=excluded.project_id,
                doc_type=excluded.doc_type, chunk_ids_json=excluded.chunk_ids_json,
                indexed_at=excluded.indexed_at
            """,
            (source_path, str(abs_path), source_hash, confidentiality, project_id, doc_type, json.dumps(point_ids), now),
        )
        self._conn.execute(
            "INSERT INTO meta (key, value) VALUES ('last_reindex_at', ?) ON CONFLICT(key) DO UPDATE SET value=excluded.value",
            (now,),
        )
        self._conn.commit()

    def iter_all_files(self) -> list[sqlite3.Row]:
        return self._conn.execute("SELECT source_path, chunk_ids_json FROM indexed_files").fetchall()

    def delete_files(self, source_paths: list[str]) -> None:
        if not source_paths:
            return
        self._conn.executemany("DELETE FROM indexed_files WHERE source_path = ?", [(p,) for p in source_paths])
        self._conn.commit()

    def snapshot_stats(self, include_paths: bool = False) -> dict[str, Any]:
        total_files = int(self._conn.execute("SELECT COUNT(*) FROM indexed_files").fetchone()[0])
        by_scope = [
            dict(r)
            for r in self._conn.execute(
                """
                SELECT confidentiality, COALESCE(project_id, 'universal') AS scope, COUNT(*) AS files
                FROM indexed_files
                GROUP BY confidentiality, scope
                ORDER BY confidentiality, scope
                """
            ).fetchall()
        ]
        blocked = int(self._conn.execute("SELECT COUNT(*) FROM scrub_audit").fetchone()[0])
        last_row = self._conn.execute("SELECT value FROM meta WHERE key = 'last_reindex_at'").fetchone()
        abs_paths = (
            [r["abs_path"] for r in self._conn.execute("SELECT abs_path FROM indexed_files").fetchall()]
            if include_paths
            else []
        )
        return {
            "indexed_files": total_files,
            "scopes": by_scope,
            "blocked": blocked,
            "last_reindex_at": last_row["value"] if last_row else None,
            "abs_paths": abs_paths,
        }

    def close(self) -> None:
        self._conn.close()
