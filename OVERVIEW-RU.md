# Universal Agent OS — Понятное описание системы правил, пайплайнов, скиллов и Hybrid RAG

Этот репозиторий — готовый кросс-платформенный (Windows, macOS, Linux/WSL) харнесс и набор скиллов для **OpenAI Codex**, **Google Antigravity** и **Anthropic Claude Code**. Он объединяет чистый ФП+ООП код, объективный выбор стека, 4-уровневую юнит-экономику моделей, `1M` контекстное окно в Codex, автоматические сканеры безопасности, идеальную гигиену Git, топики памяти проекта, Safety Hook и общий локальный **Hybrid RAG MCP-сервер**.

---

## 1. Трёхуровневая память агента (0 потерь контекста)

1. **Уровень A — Компактный роутер (`AGENTS.md` / `CLAUDE.md`, `3–5 КБ`):** всегда в контексте (гарантированно ниже лимита 24 КБ Antigravity — ничего не обрезается молча). Хранит ключевые инварианты, старшинство моделей и таблицу модулей.
2. **Уровень B — Модули и скиллы по требованию (`rules/01..08`, `playbooks/01..05`, `10` скиллов в `skills/`):** подгружаются строго под текущую задачу (zero skill spam).
3. **Уровень C — Общий локальный Hybrid RAG MCP-сервер (`rag-server/`) + AST GraphRAG (`graphify`):** единый локальный сервер `http://127.0.0.1:8765/mcp` сразу для всех 3 харнесов с жёсткой изоляцией `project_internal` и Secret Scrubber до индексации.

---

## 2. Полный замкнутый цикл разработки

```text
[1. Уточнение требований и план (Decision-First)]
        ↓
[2. Навигация: Graphify AST -> Hybrid RAG -> Context7 -> rg/sg]
        ↓
[3. Код + тесты (ФП-ядро + ООП-оболочка, 0 самовольного рефакторинга)]
        ↓
[4. Самопроверка (lint + strict types + gitleaks + semgrep + audit + live)]
        ↓
[5. Независимый Критик на Tier 3 -> VERDICT: APPROVE (0 P0 / 0 P1)]
        ↓
[6. PR + CI-бэбиситтер (gh pr checks --watch) -> Merge -> Post-Merge Verify -> Топики памяти]
```

---

## 3. Главные компоненты в коробке

- **8 правил (`rules/01..08`):** чистый код (`<= 300` строк/файл, `<= 40` строк/функция, сложность `<= 10`, `knip = 0`, `jscpd` clean), контракты БД/API и конкурентность (`FOR NO KEY UPDATE SKIP LOCKED`, `40P01`), безопасность (OWASP, anti-SSRF IPv4+IPv6, канонический HMAC, `gitleaks`/`semgrep`/`audit`), оркестрация и старшинство моделей, протокол скиллов, гибкая гигиена Git (`.git/info/exclude` по умолчанию), топики истории и бэбиситтеры, объективный выбор стека + юнит-экономика + приоритет правил при конфликтах.
- **5 плейбуков (`playbooks/01..05`):** мультиязычные идиомы (TS, Python, Go, Rust, Kotlin, Swift, PostgreSQL), глубокий ресёрч/аудит (`CONFIRMED/DOWNGRADED/REFUTED`), дашборды и anti-slop UI, 1:1 факт-чекинг документации, CI/CD с атомарным zero-downtime деплоем и откатом.
- **10 готовых скиллов (`skills/`):**
  1. `adversarial-code-review` — жёсткий независимый ревью на Tier 3 (`P0/P1/P2` + `APPROVE/REJECT`).
  2. `dashboard-architect` — аналитические дашборды, честные графики и 5 UX-состояний.
  3. `deep-research-verifier` — многопоточный аудит и факт-чекинг чужих отчётов.
  4. `docs-fact-checker` — верификация README/PRD/ADR 1:1 с реальным кодом.
  5. `project-memory-and-babysitter` — топики истории проекта + CI-бэбиситтинг.
  6. `skill-router-and-authoring` — подключение и создание своих скиллов сразу для 3 харнесов.
  7. `rag-and-memory-protocol` — 4-слойный протокол навигации для экономии токенов.
  8. `safe-review-and-release` — чек-лист безопасности и готовности к релизу.
  9. `stack-nextjs-react` — чек-лист для Next.js App Router, React, TypeScript, Postgres/Supabase.
  10. `stack-python-bots` — чек-лист для Python 3.12+, FastAPI, Telegram-ботов и SQLite/Postgres.
- **Safety Guard Hook (`hooks/safety_guard.py`):** перехватывает деструктивные команды (`rm -rf`, `git reset --hard`, `git push --force`, `DROP TABLE`, продовый деплой, живые миграции БД, массовые рассылки) с быстрыми переключателями вверху файла.
- **Codex `1M` контекст + 4 профиля (`adapters/codex/config.example.toml`):** `model_context_window = 1000000`, `model_auto_compact_token_limit = 900000` на корневом уровне конфига (0 предупреждений `configWarning`) + 4 профиля юнит-экономики (`fast`, `worker`, `builder`, `critic`).
- **Локальный Hybrid RAG MCP (`rag-server/`):** Qdrant + мультиязычный Dense ONNX (`paraphrase-multilingual-MiniLM-L12-v2`) + `Qdrant/bm25` + RRF + `BAAI/bge-reranker-v2-m3-int8` + Secret Scrubber + 100% изоляция `project_internal` + конфигурируемый `projects.json` + быстрый `/health` (< 10 мс).
- **Кросс-платформенные установщики и диагностика (`scripts/`):** `install.sh` (macOS/Linux/WSL), `install.ps1` (Windows 10/11), `uninstall.sh` / `uninstall.ps1`, `doctor.py`, `bootstrap-project.sh` / `.ps1`, `validate-pack.mjs`.

Подробное руководство по установке и требованиям к железу: [README.ru.md](./README.ru.md) | [docs/HARDWARE-AND-TIERS.md](./docs/HARDWARE-AND-TIERS.md).
