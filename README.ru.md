<div align="center">

# Universal Agent OS

**Единый кросс-платформенный харнесс, 10 скиллов, Safety Guard и локальный Hybrid RAG MCP**  
для **OpenAI Codex**, **Google Antigravity** и **Anthropic Claude Code**

[English](./README.md) · [**Русский**](./README.ru.md) · [**Установка агентом**](./AGENT-INSTALL.md) · [llms.txt](./llms.txt) · [Архитектура](./docs/ARCHITECTURE.md) · [Требования к железу](./docs/HARDWARE-AND-TIERS.md)

[![CI](https://github.com/pavvelltour-web/universal-agent-os/actions/workflows/ci.yml/badge.svg)](https://github.com/pavvelltour-web/universal-agent-os/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](./LICENSE)
[![OS: Windows | macOS | Linux](https://img.shields.io/badge/OS-Windows%20%7C%20macOS%20%7C%20Linux-brightgreen.svg)](#способ-2--ручная-установка-одной-командой-windows-macos-linux)
[![Harnesses: Codex | Antigravity | Claude Code](https://img.shields.io/badge/Harnesses-Codex%20%7C%20Antigravity%20%7C%20Claude%20Code-7c3aed.svg)](#что-внутри)

</div>

---

## Установка за 10 секунд

### Способ 1 — Готовый промпт для твоего AI-агента (самый быстрый)

Открой **OpenAI Codex**, **Google Antigravity** или **Claude Code** и просто скопируй этот промпт — агент сам проверит ОС/RAM/GPU, предложит `lite` или `full`, сделает бэкап конфигов, установит всё и прогонит `scripts/doctor.py`:

```text
Установи мне Universal Agent OS из https://github.com/pavvelltour-web/universal-agent-os — действуй строго по AGENT-INSTALL.md: проверь мою ОС/RAM/GPU и установленные харнессы, порекомендуй Lite или Full, сначала сделай dry-run, аккуратно установи с бэкапами и проверь через scripts/doctor.py.
```

*(Короткий вариант — просто скинь ссылку: `Установи по AGENT-INSTALL.md: https://github.com/pavvelltour-web/universal-agent-os`)*

> **Для AI-агентов:** откройте [**AGENT-INSTALL.md**](./AGENT-INSTALL.md) (или [**llms.txt**](./llms.txt)) — там детерминированный 5-шаговый ранбук автономной установки без угадывания: проверка железа → выбор профиля → dry-run → безопасная установка с `*.bak-*` бэкапами → верификация через `scripts/doctor.py`.

### Способ 2 — Ручная установка одной командой (Windows, macOS, Linux)

Выберите профиль:
- **`lite`** — **0 МБ RAM в фоне**, ставится за 10 секунд (8 правил, 5 плейбуков, 10 скиллов, Safety Guard, `1M` контекст Codex + 4 профиля, облачные MCP с документацией).
- **`full`** — всё из `lite` **+** общий локальный **Hybrid RAG MCP-сервер** (`http://127.0.0.1:8765/mcp`) с автозапуском в ОС.

Все установщики **не перезатирают** ваши текущие конфиги вслепую — перед правкой создаётся бэкап `*.bak-YYYYMMDD-HHMMSS`.

#### Windows 10 / 11 (PowerShell — права администратора не нужны)
```powershell
git clone https://github.com/pavvelltour-web/universal-agent-os.git "$HOME\agent-os\universal-agent-os"; cd "$HOME\agent-os\universal-agent-os"
powershell -ExecutionPolicy Bypass -File .\scripts\install.ps1 -Profile lite
# Нужен локальный Hybrid RAG MCP? Замените на: -Profile full   (для NVIDIA CUDA добавьте -Gpu)
```
Подробный гайд (+ связка с WSL2): [docs/INSTALL-WINDOWS.md](./docs/INSTALL-WINDOWS.md)

#### macOS (Apple Silicon M1–M4 и Intel)
```bash
git clone https://github.com/pavvelltour-web/universal-agent-os.git ~/agent-os/universal-agent-os && cd ~/agent-os/universal-agent-os
./scripts/install.sh --profile lite
# Нужен локальный Hybrid RAG MCP (с автозапуском launchd)? Замените на: --profile full
```
Подробный гайд: [docs/INSTALL-MACOS.md](./docs/INSTALL-MACOS.md)

#### Linux (Ubuntu / Debian / Arch / WSL2)
```bash
git clone https://github.com/pavvelltour-web/universal-agent-os.git ~/agent-os/universal-agent-os && cd ~/agent-os/universal-agent-os
./scripts/install.sh --profile lite
# Нужен локальный Hybrid RAG MCP (systemd --user)? Замените на: --profile full  (для NVIDIA CUDA добавьте --gpu)
```
Подробный гайд: [docs/INSTALL-LINUX.md](./docs/INSTALL-LINUX.md)

#### Только скиллы (без полного харнесса)
Все 10 скиллов лежат в стандартном формате `skills/<name>/SKILL.md` — подключите нужные папки в `~/.agents/skills/`, `~/.codex/skills/`, `~/.claude/skills/` или укажите `skills/` в `~/.gemini/config/skills.json`. Диагностика всей системы в любой момент: `python3 scripts/doctor.py` (`python scripts/doctor.py` на Windows).

---

## Реальные цифры и измеримый эффект

Каждая цифра ниже подтверждена живыми замерами или проверяется автоматически в [CI](./.github/workflows/ci.yml):

| Метрика | Стоковый агент | С Universal Agent OS | Что это даёт на практике |
|---|---|---|---|
| **Контекстное окно Codex** | `200k–272k` токенов (часто сбрасывается) | **`1,000,000` токенов** (`900k` автокомпакт, `0` warnings) | **В 3.7×–5× больше рабочей памяти** в каждом проекте без раннего сжатия |
| **Размер постоянно загруженных правил** | Раздутые `25–60 КБ` молча обрезаются | **`< 4.5 КБ` L0-роутер** (`5×+` ниже лимита 24 КБ Antigravity) | **0% потери правил** — глубокие модули и 10 скиллов подгружаются строго по задаче |
| **Юнит-экономика моделей** | Одна дорогая модель на всё подряд | **4 уровня (`Tier 0..3`)** | Быстрые дешёвые модели на поиск/логи; **обязательный Tier-3 Критик** на аудит и PR |
| **Навигация по архитектуре кода** | Чтение десятков сырых файлов за запрос | **`graphify` AST-граф (`0` LLM-токенов)** | Точная карта зависимостей и вызовов при кратном снижении расхода токенов |
| **Качество локального Hybrid RAG** | Нет общей памяти между инструментами | **`Recall@5 = 1.000`**, **`MRR@5 = 0.821`**, **`< 10 мс` `/health`** | Подтверждено на [13 эталонных RU/EN-запросах](./rag/eval-queries-template.jsonl) |
| **Безопасность и изоляция клиентов** | Риск смешать NDA-проекты и ключи | **`0%` кросс-утечек**, **`7/7` pre-write Secret Scrubber**, **CSRF/Host lock** | `.env`, ключи, JWT и пароли БД блокируются до записи на диск и в Qdrant |
| **Чистота клиентских Git-реп** | `AGENTS.md` / `.claude/` попадают в PR | **`0` агентских файлов в Git** по умолчанию (`.git/info/exclude`) | Чистый `git diff` без редактирования tracked `.gitignore` |
| **Качество самого репозитория** | Непроверенные скрипты | **100% файлов кода `<= 300` строк**, 22 юнит-теста, CI на 3 ОС + gitleaks | Харнесс сам исполняет собственные правила из `rules/01` |

---

## Бизнес-логика: как мыслит и работает агент

Universal Agent OS — это не «простыня промпта», а **воспроизводимая инженерная операционная система** для коммерческой разработки:

1. **Сначала глубокое уточнение → затем быстрое выполнение под ключ:** перед крупной или неоднозначной задачей агент задаёт один исчерпывающий список вопросов; когда всё ясно — реализует, тестирует, проверяет и сдаёт без лишних итераций.
2. **Формат ответа Decision-First Summary:** сначала **выбранное решение и ПОЧЕМУ**, затем альтернативы и влияние, явно подсвеченные риски `[CRITICAL]` / `[HIGH]` и точный вывод реальных проверок (сборка, тесты, мобилка + десктоп) — никакого фейкового «всё готово!».
3. **4-уровневая юнит-экономика + обязательный независимый Критик:**
   - **Tier 0 (`fast`):** поиск файлов, grep, разбор логов, шаблонный код.
   - **Tier 1 (`worker`):** параллельные сабагенты, ресёрч модулей, рутинные тесты, черновики доков.
   - **Tier 2 (`builder`, по умолчанию):** повседневные фичи, API/БД, дашборды, интеграционные тесты.
   - **Tier 3 (`critic`):** сложная архитектура, SQL/RLS/security-аудит и **обязательный независимый Критик** в чистом read-only контексте (`VERDICT: APPROVE`, `0 P0 / 0 P1`) перед крупными модулями и PR.
4. **Ноль самовольного рефакторинга (упрощение KISS приветствуется):** агент не сжигает токены, переписывая работающий код вне задачи, но предлагает более простые решения, если они чище закрывают бизнес-цель.
5. **Объективный выбор стека:** выбирает оптимальный язык/фреймворк под реальные ограничения (Python, TypeScript, Go, Rust, Kotlin, Swift, Flutter, PostgreSQL/SQLite), без ленивого перекоса в JS.
6. **Жёсткий приоритет при конфликте правил:** если в старом проекте лежат устаревшие `AGENTS.md` или `.codex/config.toml`:
   - **Глобальный Universal Agent OS побеждает** в безопасности (`gitleaks`/`semgrep`), запрете ослабленных гейтов (`@ts-ignore`/`--no-verify`), актуальных тирах моделей и обязательном Tier-3 Критике.
   - **Проектный `AGENTS.md` побеждает** в бизнес-требованиях, замороженных контрактах/схемах, NDA-исключениях и точных командах сборки/тестов.

---

## Схемы работы и выбора профиля

### 1. Замкнутый инженерный цикл (Closed-Loop Pipeline)

```mermaid
flowchart TD
    P["Запрос разработчика (Codex / Antigravity / Claude Code)"] --> C["1. Глубокое уточнение (если задача неоднозначна)"]
    C --> L0["2. L0-роутер (< 4.5 КБ) + 4-слойная навигация"]
    L0 --> N1["Graphify AST (0 LLM-токенов)"]
    L0 --> N2["Общий Hybrid RAG MCP (127.0.0.1:8765/mcp)"]
    L0 --> N3["Живые доки MCP (Context7 + OpenAI Docs)"]
    L0 --> N4["Точный поиск (rg / fd / sg)"]
    N1 & N2 & N3 & N4 --> B["3. Tier-2 Builder: Точечный ФП+ООП код (0 самовольного рефакторинга)"]
    B --> S["4. Самопроверка: Линт + Типы + gitleaks + semgrep + audit + Тесты"]
    S --> CR["5. Tier-3 Независимый Критик (VERDICT: APPROVE, 0 P0 / 0 P1)"]
    CR -->|"REJECT"| B
    CR -->|"APPROVE"| CI["6. PR + CI-бэбиситтер (100% зелёный) -> Запись в топики памяти проекта"]
```

### 2. Какой профиль выбрать под ваше железо?

```mermaid
flowchart LR
    START["Проверка железа"] --> Q1{"ОЗУ >= 16 ГБ?"}
    Q1 -->|"Нет (< 16 ГБ) или нужен 0 МБ RAM в фоне"| LITE["Ставить: Lite (~2 МБ диск, 0 МБ RAM)"]
    Q1 -->|"Да (>= 16 ГБ)"| Q2{"Есть NVIDIA CUDA GPU >= 4 ГБ VRAM?"}
    Q2 -->|"Нет (CPU / Apple Silicon)"| FULL["Ставить: Full (CPU / NEON Hybrid RAG)"]
    Q2 -->|"Да (Linux / Windows CUDA)"| GPU["Ставить: Full + --gpu / -Gpu (GPU-ускоренный RAG)"]
    LITE --> OPT["Опционально: доставить graphify + rg + gitleaks (0 МБ RAM в фоне)"]
```

### 3. Один локальный мозг сразу для всех 3 харнессов

```mermaid
flowchart LR
    AGY["Google Antigravity (Плагин + Safety Hook)"] --> CORE["~/agent-os/universal-agent-os (8 правил, 5 плейбуков, 10 скиллов)"]
    CDX["OpenAI Codex (1M контекст + 4 профиля)"] --> CORE
    CC["Claude Code (CLAUDE.md + Скиллы)"] --> CORE
    AGY & CDX & CC -->|"Streamable HTTP (Host/Origin/JSON защита)"| RAG["Локальный Hybrid RAG MCP (127.0.0.1:8765/mcp)"]
    RAG --> U["confidentiality: universal (Правила, скиллы, общие уроки)"]
    RAG --> P1["project_internal: project-a (Строгая изоляция)"]
    RAG --> P2["project_internal: project-b (0% протечек)"]
```

Подробная архитектура, защита от browser-CSRF / DNS-rebinding и схема чанков: [docs/ARCHITECTURE.md](./docs/ARCHITECTURE.md) и [OVERVIEW-RU.md](./OVERVIEW-RU.md).

---

## Требования к железу и что открывается на каждом уровне

Система масштабируется от любого ноутбука до мощного ПК с GPU — **вы тратите RAM/диск только на те слои, которые сами включили**:

| Уровень | Мин. требования | Диск / RAM в фоне | Как включить | Что конкретно улучшается |
|---|---|---|---|---|
| **1. Lite** | Любой ПК/ноутбук (4 ГБ RAM, без GPU, Python 3.10+) | ~2 МБ / **0 МБ RAM** | `install --profile lite` | Контекст `1M` в Codex, 4-tier юнит-экономика, 8 правил, 5 плейбуков, 10 скиллов, `PreToolUse` Safety Guard, `.git/info/exclude` |
| **2. Standard** | 8 ГБ RAM, 2+ ядра, без GPU | ~300 МБ / **0 МБ RAM** | Доставить `graphify`, `rg`, `gitleaks`, `semgrep`, `actionlint`, `ruff` | Детерминированный AST-граф кода (**0 LLM-токенов**) + авто-проверки секретов, SAST и CI перед PR |
| **3. Full CPU** | 16 ГБ RAM, 4+ ядра, Python 3.11+ (`uv`) | ~1.5 ГБ / ~1.5–2.2 ГБ RAM | `install --profile full` | Общий локальный Hybrid RAG (`Dense + BM25 + RRF + INT8 Reranker`, `Recall@5 = 1.000`) на все 3 харнесса |
| **4. Pro GPU** | 16–32 ГБ RAM + NVIDIA CUDA GPU (>= 4 ГБ VRAM) или Apple Silicon 16 ГБ+ | ~2.5 ГБ / ~1 ГБ VRAM | `install --profile full --gpu` | Сверхбыстрая пакетная индексация тысяч документов по 10+ изолированным проектам |

Детальные замеры задержек и настройки моделей: [docs/HARDWARE-AND-TIERS.md](./docs/HARDWARE-AND-TIERS.md).

---

## Что нужно подключить (обязательно vs опционально)

| Интеграция | Обязательна? | Цена / Где крутится | Что даёт |
|---|---|---|---|
| **OpenAI Codex** и/или **Google Antigravity** (или **Claude Code**) | **Обязательна** | Ваша подписка/API | Запускает роутер, 10 скиллов, 4-tier маршрутизацию и цикл проверок |
| **Python 3.10+** (`3.11+` для RAG) и **Git** | **Обязательна** | Бесплатно / Локально | Аккуратное слияние конфигов, `safety_guard.py`, `doctor.py`, `.git/info/exclude` |
| **`universal-agent-rag` MCP** (внутри `rag-server/`) | Опционально (`full`) | Бесплатно / 100% локально | `knowledge_search`, `skill_lookup`, `search_memory`, `save_lesson`, `reindex_status` |
| **`Context7` MCP** (`https://mcp.context7.com/mcp`) | Рекомендуется | Бесплатный тариф / Облако | Живая документация библиотек (Next.js, React, FastAPI, Supabase, Go, Rust) |
| **`openaiDeveloperDocs` MCP** (`https://developers.openai.com/mcp`) | Рекомендуется | Бесплатно / Облако | Официальная живая документация OpenAI и Codex |
| **`graphify` CLI** (`pip install graphifyy`) | Рекомендуется | Бесплатно / Локально | Бесплатный AST-граф кода (`graphify query/path/explain/update`) |
| **`gitleaks`, `semgrep`, `actionlint`, `ruff`, `rg`** | Рекомендуется | Бесплатно / Локально | Авто-проверка секретов, SAST, CI-линтер и сверхбыстрый поиск |

---

## Что внутри

- **8 модульных правил ([rules/01–08](./rules/)):** ФП+ООП лимиты (`<= 300` строк/файл, `<= 40` строк/функция, сложность `<= 10`), конкурентность и дедлоки БД, безопасность OWASP/SSRF/HMAC, старшинство моделей, скиллы, гибкий Git, топики памяти + бэбиситтеры, объективный выбор стека + юнит-экономика + приоритет конфликтов.
- **5 плейбуков ([playbooks/01–05](./playbooks/)):** мультиязычные идиомы (TS, Python, Go, Rust, Kotlin, Swift, PostgreSQL), глубокий аудит (`CONFIRMED/DOWNGRADED/REFUTED`), дашборды, 1:1 факт-чекинг доков, атомарный zero-downtime CI/CD с откатом.
- **10 провалидированных скиллов ([skills/](./skills/)):**
  1. `adversarial-code-review` — независимый Tier-3 аудит `P0/P1/P2` (`APPROVE`/`REJECT`)
  2. `dashboard-architect` — аналитические дашборды, честные графики и 5 UX-состояний
  3. `deep-research-verifier` — многопоточный факт-чекинг чужих отчётов и технологий
  4. `docs-fact-checker` — сверка README/PRD/ADR 1:1 с живым кодом
  5. `project-memory-and-babysitter` — 6 топиков истории проекта + дожим CI
  6. `skill-router-and-authoring` — подключение и создание своих скиллов сразу на 3 харнесса
  7. `rag-and-memory-protocol` — 4-слойная навигация для экономии токенов
  8. `safe-review-and-release` — чек-лист безопасности, изоляции тенантов и релиза
  9. `stack-nextjs-react` — чек-лист Next.js App Router, React 19, TypeScript, Postgres/Supabase
  10. `stack-python-bots` — чек-лист Python 3.12+, FastAPI, Telegram-ботов и SQLite WAL
- **Настраиваемый Safety Guard ([hooks/safety_guard.py](./hooks/safety_guard.py)):** просит подтверждение на `rm -rf`/`-fr ~`, `git reset --hard`, `git push --force`, `git clean -fd`/`-df`, `Remove-Item C:\ -Recurse`, `DROP TABLE`, продовый деплой, миграции живой БД и массовые рассылки — 4 флага `True/False` прямо вверху файла.
- **Авто-подготовка любого нового проекта (`scripts/bootstrap-project.sh` / `.ps1`):** прописывает `.git/info/exclude`, создаёт 6 топиков памяти в `~/agent-os/project-memory/<slug>/topics/` и строит AST-граф `graphify` с **0 грязных файлов в Git**.
- **4 профиля Codex ([adapters/codex/config.example.toml](./adapters/codex/config.example.toml)):**
  ```bash
  codex --profile fast    # Tier 0: поиск, логи, шаблонный код
  codex --profile worker  # Tier 1: параллельные сабагенты, ресёрч модулей, простые тесты
  codex                   # Tier 2 (дефолт / --profile builder): основная разработка фич и API
  codex --profile critic  # Tier 3: архитектура, SQL/security-аудит, обязательный Критик
  ```
- **Чистый деинсталлятор (`scripts/uninstall.sh` / `.ps1`):** проверяет принадлежность симлинков, останавливает RAG-демон и сохраняет ваши `project-memory/`, `custom-skills/` и `*.bak-*` бэкапы.

---

## Индексация своих проектов в локальный RAG (опционально)

Отредактируйте `~/agent-os/rag-data/projects.json` (создаётся из [rag-server/projects.example.json](./rag-server/projects.example.json)), остановите RAG-демон, запустите индексацию и перезапустите демон:

```bash
# macOS / Linux
~/agent-os/universal-agent-os/rag-server/.venv/bin/python ~/agent-os/universal-agent-os/rag-server/server.py --index-projects

# Windows
"$HOME\agent-os\universal-agent-os\rag-server\.venv\Scripts\python.exe" "$HOME\agent-os\universal-agent-os\rag-server\server.py" --index-projects
```

Каждый документ проходит `scrubber.py` **до** разбиения на чанки и записи — `.env`, приватные ключи, JWT, API-ключи и строки БД с паролями блокируются намертво.

---

## Самопроверка и CI

Каждый пуш и PR автоматически проверяется на **Ubuntu, macOS и Windows** через [.github/workflows/ci.yml](./.github/workflows/ci.yml):

```bash
node scripts/validate-pack.mjs       # Проверка лимита <= 24 КБ, 10 скиллов, JSON/JSONL, ссылок, LF и секретов
python3 scripts/doctor.py            # Проверка Antigravity, 1M Codex в корне, Claude и RAG /health
ruff check --config rag-server/pyproject.toml rag-server scripts hooks
(cd rag-server && pytest -v)         # 22 юнит-теста: scrubber, manifest, schema, HTTP CSRF/Host, merger, safety guard
```

## Лицензия

[MIT](./LICENSE) — свободно используйте, форкайте и адаптируйте для личных и коммерческих проектов.
