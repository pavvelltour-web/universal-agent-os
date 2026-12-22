<div align="center">

# Universal Agent OS

**Боевой харнесс, 10 кросс-харнесных скиллов, Safety Guard и локальный Hybrid RAG MCP**  
для **OpenAI Codex**, **Google Antigravity** и **Anthropic Claude Code**

[English](./README.md) · [**Русский**](./README.ru.md) · [Архитектура](./docs/ARCHITECTURE.md) · [Требования к железу](./docs/HARDWARE-AND-TIERS.md)

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](./LICENSE)
[![OS: Windows | macOS | Linux](https://img.shields.io/badge/OS-Windows%20%7C%20macOS%20%7C%20Linux-brightgreen.svg)](#быстрая-установка-windows-macos-linux)
[![Harnesses: Codex | Antigravity | Claude Code](https://img.shields.io/badge/Harnesses-Codex%20%7C%20Antigravity%20%7C%20Claude%20Code-7c3aed.svg)](#что-внутри)

</div>

---

## Почему это на голову выше стоковой настройки Codex и Antigravity

Из коробки AI-агенты спотыкаются о пять системных проблем: **молчаливая обрезка длинных правил**, **сброс контекста Codex до 200k–272k вместо 1M**, **самовольный рефакторинг и сжигание токенов**, **фейковое «всё готово!» без реальных проверок** и **загрязнение клиентских Git-репозиториев или протечка контекста между проектами**.

**Universal Agent OS** решает все пять проблем одной кросс-платформенной установкой:

| Проблема стокового агента | Решение в Universal Agent OS | Реальный измеримый эффект |
|---|---|---|
| **Обрезка правил** (промпт > 24 КБ) | **3-уровневая память:** компактный L0-роутер (`< 4 КБ`) + подгрузка `rules/01..08`, `playbooks/01..05` и 10 скиллов строго по задаче | **0% потери правил** — с запасом укладывается в 24 КБ / 20K-токенный бюджет Antigravity |
| **Codex сбрасывает контекст до 200k–272k** | `model_context_window = 1000000` и `model_auto_compact_token_limit = 900000` прописаны строго в корне `config.toml` (не внутри `[profiles.*]`) | **В 3.7×–5× больше рабочей памяти** в каждом проекте и **`0` `configWarning`** |
| **Одна тяжёлая модель на всё (перерасход квоты)** | **4-уровневая юнит-экономика (`Tier 0..3`)** для профилей Codex (`fast`/`worker`/`builder`/`critic`), субагентов Antigravity и Claude Code | Поиск и рутина идут на дешёвых быстрых моделях; **обязательный Tier-3 Критик** ловит дыры до PR |
| **Чтение всего репозитория целиком** | **4-слойная навигация:** `graphify` AST (`0` LLM-токенов) → локальный Hybrid RAG MCP → живые доки `Context7` → `rg`/`sg` | Выше архитектурная точность при кратном снижении расхода токенов |
| **Фейковое «готово», сломанная мобилка, утечка секретов** | **Замкнутый конвейер:** линт/типы + `gitleaks`/`semgrep`/`audit` + **независимый Tier-3 Критик (`0 P0 / 0 P1`)** + CI-бэбиситтер + `PreToolUse` Safety Hook | Перехватывает опасные команды (`rm -rf`, `git push --force`, продовый деплой), держит Git чистым через `.git/info/exclude` |
| **Амнезия между сессиями и проектами** | **6 топиков истории проекта** (`~/agent-os/project-memory/<slug>/topics/`) + **общий локальный Hybrid RAG MCP** (`Qdrant` + Multilingual Dense + BM25 + RRF + INT8 Reranker) | Проверено на golden eval: **`Recall@5 = 1.000`**, **`MRR@5 = 0.821`**, **`0%` протечек между проектами**, **`< 10 мс` `/health`** |

---

## Как это работает (схема пайплайна)

```mermaid
flowchart TD
    U["Запрос разработчика (Codex / Antigravity / Claude Code)"] --> L0["Слой 0: Компактный роутер (< 4 КБ AGENTS.md / CLAUDE.md)"]
    L0 --> NAV["4-слойная навигация (сначала самый дешёвый сигнал)"]
    NAV --> G["1. Graphify AST-граф (0 LLM-токенов)"]
    NAV --> R["2. Общий Hybrid RAG MCP (127.0.0.1:8765/mcp)"]
    NAV --> C["3. Живые доки MCP (Context7 + OpenAI Docs)"]
    NAV --> S["4. Точный поиск по коду (rg / fd / sg)"]
    L0 --> L1["Слой 1: Модули по требованию — 8 правил, 5 плейбуков, 10 скиллов"]
    L1 --> BUILD["Tier 2 Builder: Точечный ФП+ООП код (0 самовольного рефакторинга)"]
    BUILD --> CHECK["Самопроверка: Линт + Типы + gitleaks + semgrep + audit + Тесты"]
    CHECK --> CRITIC["Tier 3 Независимый Критик (VERDICT: APPROVE, 0 P0 / 0 P1)"]
    CRITIC --> CI["PR + CI-бэбиситтер (100% зелёный) -> Запись в топики памяти проекта"]
```

Подробный разбор архитектуры, приоритета при конфликте проектных и глобальных правил и изоляции NDA: [docs/ARCHITECTURE.md](./docs/ARCHITECTURE.md) и [OVERVIEW-RU.md](./OVERVIEW-RU.md).

---

## Быстрая установка (Windows, macOS, Linux)

Есть **два профиля установки**:
- **`lite` (рекомендуется для старта — 0 МБ RAM в фоне, ставится за 10 секунд):** ставит 8 правил, 5 плейбуков, 10 скиллов, `PreToolUse` Safety Hook, `1M` контекст Codex + 4 профиля юнит-экономики и облачные MCP с документацией.
- **`full` (плюс общий локальный Hybrid RAG MCP-сервер):** всё из `lite` **+** локальный сервер `Qdrant` + мультиязычные ONNX-эмбеддинги + BM25 + RRF + Cross-Encoder Reranker (`http://127.0.0.1:8765/mcp`) с автозапуском в ОС (`launchd` на macOS, `systemd --user` на Linux/WSL, фоновый автозапуск на Windows).

> Все установщики **не перезатирают** ваши текущие конфиги вслепую — перед правкой автоматически создаётся бэкап `*.bak-YYYYMMDD-HHMMSS`. Для сухого прогона без изменений добавьте `--dry-run` (macOS/Linux) или `-DryRun` (Windows).

### Windows 10 / 11 (PowerShell — права администратора не нужны)

```powershell
git clone https://github.com/pavvelltour-web/universal-agent-os.git "$HOME\agent-os\universal-agent-os"
cd "$HOME\agent-os\universal-agent-os"

# Профиль Lite (Правила + 10 скиллов + Safety Hook + 1M Codex + 4 профиля):
powershell -ExecutionPolicy Bypass -File .\scripts\install.ps1 -Profile lite

# ИЛИ профиль Full (+ локальный Hybrid RAG MCP-сервер):
powershell -ExecutionPolicy Bypass -File .\scripts\install.ps1 -Profile full
# (Добавьте -Gpu, если установлена видеокарта NVIDIA с CUDA)
```

Полный гайд по Windows (включая связку с WSL2): [docs/INSTALL-WINDOWS.md](./docs/INSTALL-WINDOWS.md).

### macOS (Apple Silicon M1–M4 и Intel)

```bash
git clone https://github.com/pavvelltour-web/universal-agent-os.git ~/agent-os/universal-agent-os
cd ~/agent-os/universal-agent-os

# Профиль Lite:
./scripts/install.sh --profile lite

# ИЛИ профиль Full (+ локальный Hybrid RAG MCP с автозапуском launchd):
./scripts/install.sh --profile full
```

Полный гайд по macOS: [docs/INSTALL-MACOS.md](./docs/INSTALL-MACOS.md).

### Linux (Ubuntu / Debian / Arch / WSL2)

```bash
git clone https://github.com/pavvelltour-web/universal-agent-os.git ~/agent-os/universal-agent-os
cd ~/agent-os/universal-agent-os

# Профиль Lite:
./scripts/install.sh --profile lite

# ИЛИ профиль Full (+ локальный Hybrid RAG MCP через systemd --user):
./scripts/install.sh --profile full
# (Добавьте --gpu для видеокарт NVIDIA CUDA)
```

Полный гайд по Linux и CUDA: [docs/INSTALL-LINUX.md](./docs/INSTALL-LINUX.md).

### Использование только как пакета скиллов

Все 10 скиллов лежат в стандартном формате `skills/<name>/SKILL.md`:
- **Antigravity:** укажите папку `skills/` в `~/.gemini/config/skills.json` (или поставьте весь плагин установщиком).
- **Codex / Claude Code:** подключите нужные папки из `skills/*` в `~/.agents/skills/`, `~/.codex/skills/` или `~/.claude/skills/`.
- **Проверка здоровья всей установки в любой момент:** `python3 scripts/doctor.py` (на Windows: `python scripts/doctor.py`).

---

## Минимальные требования и как железо влияет на возможности

Харнесс масштабируется от любого слабого ноутбука до мощной рабочей станции с GPU — **тяжёлые модели ставятся только если вы сами включите профиль `full`**:

| Уровень | Мин. требования | Диск / RAM в фоне | Что подключается | Что конкретно улучшается |
|---|---|---|---|---|
| **1. Lite** (Правила + Скиллы + Safety Hook + 1M Codex) | Любой ПК/ноутбук (4 ГБ RAM, без GPU, Python 3.10+) | ~2 МБ на диске, **0 МБ RAM в фоне** | `install --profile lite` | Контекст `1M` в Codex без сброса до 200k, 4-tier юнит-экономика, 10 скиллов, `PreToolUse` защита от опасных команд, чистый Git через `.git/info/exclude`, запрет самовольного рефакторинга |
| **2. Standard** (+ AST-граф кода + Security CLI) | 8 ГБ RAM, 2+ ядра, без GPU | ~300 МБ на диске, **0 МБ RAM в фоне** | Доставить `graphify`, `rg`, `gitleaks`, `semgrep`, `actionlint`, `ruff` | Детерминированный AST-граф кода (**0 LLM-токенов** на навигацию по архитектуре) + авто-сканеры секретов, SAST и CI перед каждым PR |
| **3. Full CPU** (+ Локальный Hybrid RAG MCP) | 16 ГБ RAM, 4+ ядра CPU, Python 3.11+ (`uv`) | ~1.5 ГБ на диске, ~1.5–2.2 ГБ RAM при работе | `install --profile full` | Общий семантический + BM25 + Cross-Encoder поиск (`Recall@5 = 1.000`) сразу для Codex, Antigravity и Claude Code со строгой изоляцией проектов и Secret Scrubber |
| **4. Pro GPU** (Ускоренный RAG на десятки проектов) | 16–32 ГБ RAM + NVIDIA CUDA GPU (>= 4 ГБ VRAM) или Apple Silicon (16 ГБ+) | ~2–3 ГБ на диске, ~1–2 ГБ VRAM | `install --profile full --gpu` | Мгновенная переиндексация тысяч документов и спеков по 10+ изолированным проектам без нагрузки на CPU |

Подробная матрица железа, времени отклика и выбора моделей: [docs/HARDWARE-AND-TIERS.md](./docs/HARDWARE-AND-TIERS.md).

---

## Что нужно подключить (обязательно vs опционально)

| Компонент | Обязателен? | Цена / Где работает | Что даёт |
|---|---|---|---|
| **OpenAI Codex** и/или **Google Antigravity** (или **Claude Code**) | **Обязателен** | Ваша подписка/API | Выполняет правила, скиллы, маршрутизацию моделей и цикл проверок |
| **Python 3.10+** (`3.11+` для RAG) и **Git** | **Обязателен** | Бесплатно / Локально | Аккуратное слияние конфигов, `safety_guard.py`, `doctor.py`, `.git/info/exclude` |
| **`universal-agent-rag` MCP** (внутри `rag-server/`) | Опционально (`full`) | Бесплатно / 100% локально (`127.0.0.1:8765`) | 5 MCP-инструментов: `knowledge_search`, `skill_lookup`, `search_memory`, `save_lesson`, `reindex_status` |
| **`Context7` MCP** (`https://mcp.context7.com/mcp`) | Рекомендуется | Есть бесплатный тариф / Облако | Актуальная документация библиотек (Next.js, React, FastAPI, Supabase, Go, Rust) — меньше галлюцинаций устаревших API |
| **`openaiDeveloperDocs` MCP** (`https://developers.openai.com/mcp`) | Рекомендуется | Бесплатно / Облако | Официальная живая документация OpenAI и Codex |
| **`graphify` CLI** (`pip install graphifyy`) | Рекомендуется | Бесплатно / Локально | Бесплатный AST-граф зависимостей (`graphify query/path/explain/update`) |
| **`gitleaks`, `semgrep`, `actionlint`, `ruff`, `rg`** | Рекомендуется | Бесплатно / Локально | Автоматические проверки безопасности, секретов и линтинга перед PR |

---

## Что внутри

- **8 модульных правил (`rules/01`–`08`):** чистый ФП+ООП код (`<= 300` строк/файл, `<= 40` строк/функция, сложность `<= 10`), контракты БД/API и защита от дедлоков, безопасность (OWASP/anti-SSRF/HMAC/сканеры), старшинство моделей, протокол скиллов, гибкая гигиена Git, топики памяти + бэбиситтеры CI, объективный выбор стека + юнит-экономика + приоритет правил при конфликтах.
- **5 боевых плейбуков (`playbooks/01`–`05`):** мультиязычные идиомы (TS, Python, Go, Rust, Kotlin, Swift, PostgreSQL), глубокий аудит и факт-чекинг чужих отчётов, аналитические дашборды, 1:1 проверка документации, атомарный zero-downtime CI/CD с откатом.
- **10 провалидированных скиллов (`skills/`):**
  1. `adversarial-code-review` — независимый Tier-3 аудит (`P0/P1/P2` + жёсткий вердикт `APPROVE`/`REJECT`)
  2. `dashboard-architect` — дашборды, честные графики и 5 обязательных UX-состояний
  3. `deep-research-verifier` — проверка фактов с вердиктами `CONFIRMED`/`DOWNGRADED`/`REFUTED`
  4. `docs-fact-checker` — сверка README/PRD/ADR 1:1 с живым кодом
  5. `project-memory-and-babysitter` — 6 топиков памяти проекта + дожим PR и post-merge CI
  6. `skill-router-and-authoring` — создание и подключение своих скиллов сразу на 3 харнеса
  7. `rag-and-memory-protocol` — 4-слойный протокол экономии токенов
  8. `safe-review-and-release` — чек-лист безопасности, изоляции тенантов и релиза
  9. `stack-nextjs-react` — чек-лист Next.js App Router, React 19, TypeScript, Postgres/Supabase
  10. `stack-python-bots` — чек-лист Python 3.12+, FastAPI, Telegram-ботов и SQLite WAL
- **Настраиваемый Safety Guard (`hooks/safety_guard.py`):** спрашивает подтверждение на `rm -rf ~`, `git reset --hard`, `git push --force`, `DROP TABLE`, продовый деплой, живые миграции БД и рассылки клиентам — вверху файла 4 флага `True/False`, можно ослабить любой за 2 секунды.
- **Авто-подготовка любого нового проекта (`scripts/bootstrap-project.sh` / `.ps1`):** одной командой добавляет `.git/info/exclude`, создаёт 6 топиков памяти вне репы и строит AST-граф `graphify` с **0 грязных файлов в Git**.
- **Чистый деинсталлятор (`scripts/uninstall.sh` / `.ps1`):** аккуратно снимает ссылки и сервис RAG, не трогая ваши бэкапы, кастомные скиллы и топики проектов.

---

## Как пользоваться 4 профилями Codex (юнит-экономика + 1M контекста)

```bash
codex --profile fast    # Tier 0: быстрый поиск, разбор логов, шаблонный код
codex --profile worker  # Tier 1: параллельные сабагенты, ресёрч модулей, простые тесты
codex                   # Tier 2 (дефолт / --profile builder): основная разработка фич и API
codex --profile critic  # Tier 3: архитектура, SQL/security-аудит, обязательный Критик
```

*(Если на вашем тарифе OpenAI используются другие slug-имена моделей — посмотрите `codex models` или `~/.codex/models_cache.json` и замените их только в 4 блоках `[profiles.*]` в `~/.codex/config.toml`: вся остальная система ссылается на абстрактные уровни `Tier 0..3`.)*

---

## Индексация своих проектов в локальный RAG (опционально)

Отредактируйте `~/agent-os/rag-data/projects.json` (создаётся автоматически из [rag-server/projects.example.json](./rag-server/projects.example.json)) и запустите:

```bash
# macOS / Linux
~/agent-os/universal-agent-os/rag-server/.venv/bin/python ~/agent-os/universal-agent-os/rag-server/server.py --index-projects

# Windows
"$HOME\agent-os\universal-agent-os\rag-server\.venv\Scripts\python.exe" "$HOME\agent-os\universal-agent-os\rag-server\server.py" --index-projects
```

Перед разбивкой на чанки каждый файл проходит через `scrubber.py` — `.env`, приватные ключи, JWT, API-ключи и строки подключения с паролями **блокируются намертво** и никогда не попадают в Qdrant.

---

## Проверка и автотесты

Репозиторий сам проверяет свои же правила через [GitHub Actions CI](./.github/workflows/ci.yml):

```bash
node scripts/validate-pack.mjs       # Проверка лимита 24 КБ, 10 SKILL.md, JSON/JSONL, ссылок и секретов
python3 scripts/doctor.py            # Диагностика харнесов, 1M Codex и ответа RAG /health
ruff check rag-server scripts hooks  # 0 предупреждений линтера
pytest rag-server/tests              # Юнит-тесты scrubber, chunker schema, config merger и safety guard
```

## Лицензия

[MIT](./LICENSE) — свободно используйте, форкайте и адаптируйте под свои личные и коммерческие проекты.
