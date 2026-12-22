"""Config-Driven Corpus Discovery, Incremental Indexing & Lesson Persistence.

Indexes:
  - Universal Agent OS (rules, playbooks, skills, rag docs) -> confidentiality="universal"
  - Custom Skills (~/agent-os/custom-skills) -> confidentiality="universal"
  - Global lessons (~/agent-os/memory/global) -> confidentiality="universal"
  - Project History Topics (~/agent-os/project-memory/<project>/topics) -> confidentiality="project_internal"
  - User-configured project docs from projects.json -> confidentiality="project_internal"
"""
from __future__ import annotations

import datetime as dt
import hashlib
import json
import os
import re
from dataclasses import dataclass
from pathlib import Path
from typing import TYPE_CHECKING, Any

from chunker import ChunkInput
from scrubber import scrub_text

if TYPE_CHECKING:
    from engine import HybridRagEngine

HOME = Path.home()
REPO_ROOT = Path(__file__).resolve().parent.parent
AGENT_OS_ROOT = Path(os.environ.get("AGENT_OS_ROOT", HOME / "agent-os")).expanduser()
PACK_ROOT = Path(
    os.environ.get(
        "AGENT_OS_PACK_ROOT",
        REPO_ROOT if (REPO_ROOT / "rules").is_dir() else AGENT_OS_ROOT / "universal-agent-os",
    )
).expanduser()
CUSTOM_SKILLS_ROOT = Path(os.environ.get("RAG_CUSTOM_SKILLS_DIR", AGENT_OS_ROOT / "custom-skills")).expanduser()
PROJECT_MEMORY_ROOT = Path(os.environ.get("RAG_PROJECT_MEMORY_DIR", AGENT_OS_ROOT / "project-memory")).expanduser()
GLOBAL_MEMORY_ROOT = Path(os.environ.get("RAG_GLOBAL_MEMORY_DIR", AGENT_OS_ROOT / "memory" / "global")).expanduser()
DEFAULT_PROJECTS_CFG = Path(
    os.environ.get("RAG_PROJECTS_CONFIG", AGENT_OS_ROOT / "rag-data" / "projects.json")
).expanduser()

SKIP_DIRS = frozenset({
    ".git", ".hg", ".svn", "node_modules", ".next", ".nuxt", ".turbo", ".cache",
    ".venv", "venv", "__pycache__", ".pytest_cache", "dist", "build", "out",
    "coverage", "target", "vendor", "cache", "archive", "backups", "Backups",
    ".playwright-mcp", ".playwright-cli", "worktrees", "_work", "graphify-out",
})

ALLOWED_EXTS = frozenset({".md", ".mdx", ".txt", ".rst"})
MAX_DOC_BYTES = 180_000
SKILL_SLUG_RE = re.compile(r"^[a-z0-9][a-z0-9-]{1,63}$")


@dataclass(frozen=True, slots=True)
class ProjectDocRoot:
    project_id: str
    root: Path
    prefix: str
    max_depth: int = 5


def normalize_skill_id(raw: str | None) -> str | None:
    """Normalize arbitrary directory name into schema-valid skill_id slug or None."""
    if not raw:
        return None
    slug = re.sub(r"[^a-z0-9-]+", "-", raw.strip().lower()).strip("-")[:64]
    return slug if SKILL_SLUG_RE.match(slug) else None


def load_project_doc_roots(config_path: Path | None = None) -> tuple[ProjectDocRoot, ...]:
    """Load user-configured project document roots from JSON (zero hardcoded private paths)."""
    candidates = [config_path] if config_path else [DEFAULT_PROJECTS_CFG, Path(__file__).resolve().parent / "projects.json"]
    chosen = next((p for p in candidates if p is not None and p.exists()), None)
    if chosen is None:
        return ()

    raw = json.loads(chosen.read_text(encoding="utf-8-sig"))
    entries = raw.get("projects", []) if isinstance(raw, dict) else []
    roots: list[ProjectDocRoot] = []
    for item in entries:
        if not isinstance(item, dict):
            continue
        pid = str(item.get("project_id", "")).strip().lower()
        root_str = str(item.get("root", "")).strip()
        if not pid or not root_str:
            continue
        prefix = str(item.get("prefix") or f"projects/{pid}").strip("/")
        depth = max(1, min(int(item.get("max_depth", 5)), 10))
        roots.append(ProjectDocRoot(pid, Path(root_str).expanduser(), prefix, depth))
    return tuple(roots)


def _should_skip_dir(name: str) -> bool:
    return name in SKIP_DIRS or name.startswith(".")


def _classify_pack_doc(rel: str) -> tuple[str, str | None, tuple[str, ...]]:
    if rel.startswith("rules/"):
        return "rule", None, ("universal",)
    if rel.startswith("playbooks/"):
        stacks = ("devops",) if "ci-cd" in rel else ("dashboard-ui",) if "dashboard" in rel else ("universal",)
        return "playbook", None, stacks
    if rel.startswith("skills/"):
        parts = rel.split("/")
        skill_id = normalize_skill_id(parts[1]) if len(parts) >= 3 else None
        doc_type = "skill_card" if rel.endswith("/SKILL.md") else "skill_reference"
        return doc_type, skill_id, ("universal",)
    if rel.startswith("rag/"):
        return "rule", None, ("rag", "universal")
    return "rule", None, ("universal",)


def _collect_markdown_files(root: Path, max_depth: int = 5) -> list[Path]:
    if not root.exists() or not root.is_dir():
        return []
    found: list[Path] = []
    for dirpath, dirnames, filenames in os.walk(root, followlinks=True):
        dirnames[:] = [d for d in sorted(dirnames) if not _should_skip_dir(d)]
        rel_parts = Path(dirpath).relative_to(root).parts
        if len(rel_parts) > max_depth:
            dirnames[:] = []
            continue
        for fname in sorted(filenames):
            fp = Path(dirpath) / fname
            if fp.suffix.lower() not in ALLOWED_EXTS:
                continue
            try:
                sz = fp.stat().st_size
            except OSError:
                continue
            if 20 <= sz <= MAX_DOC_BYTES:
                found.append(fp)
    return found


def index_universal_core(engine: HybridRagEngine) -> dict[str, Any]:
    """Index universal-agent-os, custom-skills, global lessons, and project-memory topics."""
    stats = {"indexed": 0, "unchanged": 0, "blocked_secret": 0, "pruned": 0, "chunks": 0}
    seen_core: set[str] = set()

    def _run(inp: ChunkInput, fp: Path) -> None:
        seen_core.add(inp.source_path)
        res = engine.index_document(inp, fp)
        st = res["status"]
        if st in stats:
            stats[st] += 1
        stats["chunks"] += int(res.get("chunks", 0))

    # 1. Universal Agent OS pack (exact canonical relative paths so golden eval matches)
    for fp in _collect_markdown_files(PACK_ROOT, max_depth=4):
        rel = fp.relative_to(PACK_ROOT).as_posix()
        if rel.startswith("rag-server/"):
            continue
        doc_type, skill_id, stacks = _classify_pack_doc(rel)
        text = fp.read_text(encoding="utf-8", errors="ignore")
        _run(ChunkInput(rel, text, doc_type, "universal", None, skill_id=skill_id, explicit_stacks=stacks), fp)

    # 2. Custom skills
    for fp in _collect_markdown_files(CUSTOM_SKILLS_ROOT, max_depth=4):
        rel_sub = fp.relative_to(CUSTOM_SKILLS_ROOT).as_posix()
        parts = rel_sub.split("/")
        skill_id = normalize_skill_id(parts[0]) if len(parts) >= 2 else None
        doc_type = "skill_card" if rel_sub.endswith("/SKILL.md") else "skill_reference"
        text = fp.read_text(encoding="utf-8", errors="ignore")
        _run(ChunkInput(f"custom-skills/{rel_sub}", text, doc_type, "universal", None, skill_id=skill_id), fp)

    # 3. Global lessons
    for fp in _collect_markdown_files(GLOBAL_MEMORY_ROOT, max_depth=2):
        rel_sub = fp.relative_to(GLOBAL_MEMORY_ROOT).as_posix()
        text = fp.read_text(encoding="utf-8", errors="ignore")
        _run(ChunkInput(f"global-memory/{rel_sub}", text, "postmortem", "universal", None), fp)

    # 4. Project memory topics (strictly project_internal)
    if PROJECT_MEMORY_ROOT.exists():
        for proj_dir in sorted(PROJECT_MEMORY_ROOT.iterdir()):
            topics_dir = proj_dir / "topics"
            if not proj_dir.is_dir() or not topics_dir.is_dir():
                continue
            pid = proj_dir.name.lower()
            for fp in _collect_markdown_files(topics_dir, max_depth=2):
                rel_sub = fp.relative_to(topics_dir).as_posix()
                dtype = "postmortem" if "postmortem" in rel_sub else "adr" if "decisions" in rel_sub else "project_topic"
                text = fp.read_text(encoding="utf-8", errors="ignore")
                _run(ChunkInput(f"project-memory/{pid}/{rel_sub}", text, dtype, "project_internal", pid), fp)

    # Prune deleted core / memory / custom-skill files (zero zombie chunks)
    for pref in ("rules/", "playbooks/", "skills/", "docs/", "rag/", "custom-skills/", "global-memory/", "project-memory/"):
        stats["pruned"] += engine.prune_missing(seen_core, prefix=pref)
    return stats


def index_all_project_docs(
    engine: HybridRagEngine,
    only_project: str | None = None,
    config_path: Path | None = None,
) -> dict[str, Any]:
    """Index documentation/specs for user-configured repositories (project_internal)."""
    stats: dict[str, Any] = {"indexed": 0, "unchanged": 0, "blocked_secret": 0, "pruned": 0, "chunks": 0, "per_project": {}}
    target = (only_project or "").strip().lower() or None

    for entry in load_project_doc_roots(config_path):
        if target and entry.project_id != target:
            continue
        files = _collect_markdown_files(entry.root, max_depth=entry.max_depth)
        pstat = stats["per_project"].setdefault(entry.project_id, {"files": 0, "indexed": 0, "blocked": 0, "chunks": 0})
        seen_entry: set[str] = set()
        for fp in files:
            pstat["files"] += 1
            rel = fp.relative_to(entry.root).as_posix()
            src_path = f"{entry.prefix}/{rel}"
            seen_entry.add(src_path)
            dtype = "adr" if "/adr" in src_path.lower() else "api_contract" if "openapi" in src_path.lower() else "project_topic"
            text = fp.read_text(encoding="utf-8", errors="ignore")
            res = engine.index_document(
                ChunkInput(src_path, text, dtype, "project_internal", entry.project_id),
                fp,
            )
            st = res["status"]
            if st in stats:
                stats[st] += 1
            if st == "indexed":
                pstat["indexed"] += 1
            elif st == "blocked_secret":
                pstat["blocked"] += 1
            ch = int(res.get("chunks", 0))
            stats["chunks"] += ch
            pstat["chunks"] += ch
        stats["pruned"] += engine.prune_missing(seen_entry, prefix=f"{entry.prefix}/")
    return stats


def save_lesson_and_index(
    engine: HybridRagEngine,
    project_id: str,
    title: str,
    content: str,
    tags: str = "",
) -> dict[str, Any]:
    """Scrub first, then persist a verified Markdown lesson and immediately index it."""
    pid = re.sub(r"[^a-z0-9_-]+", "-", (project_id or "global").strip().lower()).strip("-") or "global"
    clean_title = title.strip()[:160]
    slug = re.sub(r"[^0-9a-zA-Zа-яА-ЯёЁ_-]+", "-", clean_title.lower()).strip("-")[:48] or "lesson"
    h6 = hashlib.sha1(f"{pid}:{clean_title}".encode()).hexdigest()[:6]
    today = dt.date.today().isoformat()

    if pid == "global":
        out_dir = GLOBAL_MEMORY_ROOT
        fpath = out_dir / f"{today}_{slug}_{h6}.md"
        src_path = f"global-memory/{fpath.name}"
        conf, proj_val = "universal", None
    else:
        out_dir = PROJECT_MEMORY_ROOT / pid / "topics" / "lessons"
        fpath = out_dir / f"{today}_{slug}_{h6}.md"
        src_path = f"project-memory/{pid}/lessons/{fpath.name}"
        conf, proj_val = "project_internal", pid

    md = (
        f"---\nproject: {pid}\ntitle: {clean_title}\ntags: {tags.strip()}\ndate: {today}\n---\n\n"
        f"# {clean_title}\n\n{content.strip()}\n"
    )
    # CRITICAL: Scrub BEFORE creating directories or writing anything to disk!
    scrub = scrub_text(md, fpath)
    if not scrub.passed:
        return {
            "ok": False,
            "saved_to": None,
            "index_result": {"status": "blocked_secret", "source_path": src_path, "reasons": list(scrub.reasons)},
        }

    out_dir.mkdir(parents=True, exist_ok=True)
    fpath.write_text(md, encoding="utf-8")
    idx_res = engine.index_document(ChunkInput(src_path, md, "postmortem", conf, proj_val), fpath)
    return {"ok": idx_res["status"] != "blocked_secret", "saved_to": str(fpath), "index_result": idx_res}
