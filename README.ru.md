# ai-context-hierarchy

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Validate](https://github.com/CreatmanCEO/ai-context-hierarchy/actions/workflows/validate.yml/badge.svg)](https://github.com/CreatmanCEO/ai-context-hierarchy/actions/workflows/validate.yml)
[![В roadmap Graphify v5.0](https://img.shields.io/badge/Graphify-roadmap%20v5.0-9d6cff)](https://github.com/safishamsi/graphify/issues/425)
[![Featured on Habr](https://img.shields.io/badge/Habr-%D1%81%D1%82%D0%B0%D1%82%D1%8C%D1%8F-77a2b6)](https://habr.com/ru/articles/1024878/)
[![Featured on dev.to](https://img.shields.io/badge/dev.to-article-0a0a0a)](https://dev.to/creatman/the-context-problem-nobody-talks-about-why-ai-coding-agents-waste-80-of-tokens-on-files-they-mp1)
[![Поддержка](https://img.shields.io/badge/%D0%9F%D0%BE%D0%B4%D0%B4%D0%B5%D1%80%D0%B6%D0%BA%D0%B0-Claude%20Code%20%C2%B7%20Cursor%20%C2%B7%20Codex%20%C2%B7%20Gemini%20CLI%20%C2%B7%20Claude%20Desktop-cc785c)](#поддержка-платформ)

🇷🇺 Русский · [🇬🇧 English](README.md)

**Трёхуровневая иерархия контекста для AI-агентов программирования. Перестань объяснять свой кодбейс заново на каждой сессии. Включено в [roadmap Graphify v5.0](https://github.com/safishamsi/graphify/issues/425) самим автором Graphify.**

> Сопровождающие статьи: [Habr (RU)](https://habr.com/ru/articles/1024878/) · [dev.to (EN)](https://dev.to/creatman/the-context-problem-nobody-talks-about-why-ai-coding-agents-waste-80-of-tokens-on-files-they-mp1)

![Диаграмма трёхуровневой иерархии](docs/diagram.svg)

---

## Проблема

AI-агенты для кода (Claude Code, Cursor, Codex, Gemini CLI, Copilot) начинают каждую сессию вслепую. Ты спрашиваешь про проект — агент гриппает весь диск, читает десять файлов чтобы понять архитектуру, упускает контекст, идёт по SSH на VPS читать конфиги, сжигает половину контекстного окна на разведку до того как сделать что-то полезное. Следующая сессия — повтор с шага один.

Если у тебя несколько проектов, несколько серверов или код живёт на удалённых VPS — стоимость растёт нелинейно.

## Решение

Три уровня контекста, загружаются сверху-вниз, по аналогии с тем, как человек навигирует по своему workspace:

```
Level 0:   Глобальная карта проектов  — ~2 КБ, всегда загружено   (ВСЕ проекты)
Level 1:   Контекст одного проекта    — ~3–5 КБ, по запросу        (архитектура одного)
Level 1.5: Граф Graphify              — ~10 КБ, опционально        (структура кода)
Level 2:   Исходные файлы             — только когда нужно
```

Агент идёт **вниз** от карты проектов к конкретному файлу, вместо того чтобы гриппать **снизу-вверх** от корня диска. Тот же агент, та же модель — другое время-до-ответа.

> **Внешняя валидация.** [Issue #425 в roadmap Graphify v5.0](https://github.com/safishamsi/graphify/issues/425) — Sash Hamsi (автор Graphify) подтвердил, что все четыре предложения из этой статьи войдут в v5.0, при этом «conversation ingestion» точно совпадает со скриптами в этом репозитории.

## Результаты тестов

Три сравнения «без иерархии vs с иерархией» на одном workspace под Claude Code (Opus 4.6).

### T1 — «Какая архитектура у Project A?»

| | Без иерархии | С иерархией |
|---|---|---|
| Поведение | Гриппает диск, читает 4+ файла | Читает 1 файл (`CLAUDE.md`) |
| Tool calls | 12 | 1 |
| Качество ответа | Верно, но медленно | Верно, мгновенно |

### T2 — «Какие проекты используют LiteLLM?»

| | Без иерархии | С иерархией |
|---|---|---|
| Поведение | Сканирует весь диск, упал на permission prompt | Точечный grep в известных путях |
| Найдено проектов | 2 из 3 (один пропустил) | 3 из 3 |
| Tool calls | 44 (до падения) | 2 |

### T3 — «Где задеплоен Project B? Как называется сервис? Логи?»

| | Без иерархии | С иерархией |
|---|---|---|
| Поведение | Читает файлы, ходит по SSH | Отвечает из памяти |
| Tool calls | 9+ | 0 |
| SSH нужен | Да | Нет |

### T4 — Claude Desktop через Graphify MCP

Спросил про другой проект в Claude Desktop с Graphify, подключённым как MCP-сервер:

- Desktop **сам, без подсказки, дважды вызвал `query_graph`**
- Получил статус деплоя, стек, последнюю рабочую сессию, результаты тестов
- Ноль чтений файлов, ноль SSH

### Ключевой вывод

Ценность не в «10× экономии токенов». Ценность в том, что **агент перестаёт быть слепым:**

- Знает, где лежат проекты, не ища
- Читает 1 файл вместо 10
- Не лезет по SSH за информацией, которая уже в контексте
- Находит cross-project паттерны (общие библиотеки, инфраструктуру)
- Становится **точнее**, не только быстрее — в T2 baseline пропустил один проект

## Quick Start (10 минут)

### 1. Сделай Level 0 — карту проектов

Положи карту в глобальный instruction-файл агента:

| Агент | Файл |
|---|---|
| Claude Code | `~/.claude/CLAUDE.md` |
| Cursor | "Rules for AI" в Settings (или `.cursorrules` per-project) |
| Codex | `~/AGENTS.md` |
| Gemini CLI | `~/GEMINI.md` |
| Copilot | `.github/copilot-instructions.md` |
| Aider | `CONVENTIONS.md` |
| Windsurf | `.windsurfrules` |
| Claude Desktop | поле "Instructions" в Project'е |

Шаблон — [`templates/level-0.md.template`](templates/level-0.md.template).

### 2. Сделай Level 1 — контекст проекта

В корне каждого проекта создай `CLAUDE.md` (или эквивалент платформы) со статусом, стеком, ключевыми файлами, деплоем, последними изменениями. Шаблон — [`templates/level-1.md.template`](templates/level-1.md.template).

Этот репозиторий **демонстрирует паттерн на самом себе** — см. [CLAUDE.md](CLAUDE.md) как рабочий пример Level 1.

### 3. (Опционально) Graphify для Level 1.5

```bash
pip install graphifyy
cd ~/projects/your-project
graphify .                     # создаёт graphify-out/GRAPH_REPORT.md
graphify claude install        # ставит PreToolUse-хук
```

Для других агентов: `graphify cursor install`, `graphify codex install`, `graphify gemini install`.

### 4. (Опционально) Индексация бесед

Превращает Claude Code или Claude Desktop сессии в искомый markdown:

```bash
python scripts/parse-sessions.py            # Claude Code JSONL → markdown с YAML frontmatter
python scripts/parse-desktop-export.py      # Claude Desktop export JSON → markdown
```

Формат frontmatter (`date`, `project`, `topics`, `files_touched`) ложится 1:1 на узлы графа Graphify — детали в [issue #425](https://github.com/safishamsi/graphify/issues/425).

### 5. (Опционально) Синхронизация VPS

Если продакшн-код живёт на удалённых серверах — см. [`scripts/vps-sync.md`](scripts/vps-sync.md), там готовый шаблон slash-команды для подтягивания удалённого кода в локальное зеркало (чтобы Graphify его проиндексировал).

## Поддержка платформ

Per-platform setup-гайды — открой файл по своему стеку:

| Платформа | Level 0 файл | Level 1 файл | Хук | MCP | Setup-гайд |
|---|---|---|---|---|---|
| Claude Code | `~/.claude/CLAUDE.md` | project `CLAUDE.md` | `PreToolUse` | да | [platforms/claude-code.md](platforms/claude-code.md) |
| Claude Desktop | Project Instructions | — | — | да (`graphify.serve`) | [platforms/claude-desktop.md](platforms/claude-desktop.md) |
| Cursor | "Rules for AI" | `.cursorrules` | `alwaysApply` rule | да | [platforms/cursor.md](platforms/cursor.md) |
| Codex | `~/AGENTS.md` | project `AGENTS.md` | `.codex/hooks.json` | да | [platforms/codex.md](platforms/codex.md) |
| Gemini CLI | `~/GEMINI.md` | project `GEMINI.md` | `BeforeTool` hook | — | [platforms/gemini-cli.md](platforms/gemini-cli.md) |
| Aider | `CONVENTIONS.md` | `CONVENTIONS.md` | — | — | (PR приветствуется) |
| Windsurf | `.windsurfrules` | `.windsurfrules` | — | — | (PR приветствуется) |

## Как это сочетается с Graphify

[Graphify](https://github.com/safishamsi/graphify) — это инструмент, который превращает кодбейс в навигируемый граф. Этот репо добавляет **иерархический слой над ним:**

```
Без иерархии:    Агент → грипает всё → читает 20 файлов → может найти ответ
С иерархией:     Агент → Level 0 (2 КБ) → Level 1 (5 КБ) → точечное чтение (1 файл)
С Graphify:      Агент → Level 0 → Level 1 → GRAPH_REPORT → точная нода
```

Graphify отвечает за навигацию на уровне кода. Этот репо — за навигацию на уровне проектов. Вместе они дают полную иерархию от «какой проект?» до «какая функция?».

## Реальный пример

[`examples/multi-project-setup.md`](examples/multi-project-setup.md) — анонимизированный Level 0 для production workspace из 15 проектов на 4 VPS.

## Структура

```
ai-context-hierarchy/
├── README.md                     # английская версия
├── README.ru.md                  # этот файл
├── CLAUDE.md                     # Level 1 этого репо (eats its own dog food)
├── LICENSE                       # MIT
├── CHANGELOG.md
├── docs/diagram.svg              # hero-диаграмма
├── templates/                    # шаблоны Level 0/1, Desktop prompt
├── scripts/                      # parse-sessions.py · parse-desktop-export.py · vps-sync.md
├── platforms/                    # per-platform setup-гайды
├── examples/                     # анонимизированный пример
├── article/draft.md              # исходник статей
└── .github/workflows/validate.yml
```

## Ограничения

- Это **соглашение**, а не enforcement. Агенты *предпочитают* иерархию, когда она дана, но всё ещё могут гриппать вслепую, если промпт это провоцирует. Парь с хуком (`graphify claude install`) для жёстче.
- У Level 0 есть бюджет токенов. Больше ~3 КБ — начинает теснить реальный диалог. Одна строка на проект, не больше двух.
- `parse-sessions.py` только читает `~/.claude/projects/` и пишет в `~/conversations/claude-code/`. Поправь пути в скрипте если у тебя другая раскладка.
- Индексация бесед **не автоматическая** — это скрипт, который ты запускаешь. Подключение к `Stop`-хуку Claude Code тривиально (см. [Claude Code Anti-Regression Setup](https://github.com/CreatmanCEO/claude-code-antiregression-setup) для паттернов хуков), но осознанно вынесено за пределы этого репо чтобы он оставался agent-neutral.
- Паттерн не решает **prompt injection** и **загрязнение контекста** некачественными предыдущими turn'ами. Это про навигацию, не про безопасность.

## Связанные проекты

- [Graphify](https://github.com/safishamsi/graphify) — knowledge-graph инструмент, который якорит Level 1.5. В roadmap v5.0 — нативный multi-project mode и conversation ingestion (см. [issue #425](https://github.com/safishamsi/graphify/issues/425)).
- [Claude Code Anti-Regression Setup](https://github.com/CreatmanCEO/claude-code-antiregression-setup) — sister-репо того же автора. Иерархия даёт агенту *правильный* контекст; anti-regression configs не дают агенту его испортить.
- [awesome-claude-code](https://github.com/hesreallyhim/awesome-claude-code) — кураторский список skills, hooks, agents.

## Контрибьют

Это паттерн, не фреймворк. PR приветствуются — см. [CONTRIBUTING.md](CONTRIBUTING.md): приоритеты — setup-файлы для Aider/Windsurf/новых платформ, дополнительные language-specific Level 1 шаблоны, альтернативные парсеры бесед.

## Автор

**Николай Подоляк (Nick Podolyak)** — Python-разработчик и цифровой архитектор в [CREATMAN](https://creatman.site)

- GitHub: [@CreatmanCEO](https://github.com/CreatmanCEO)
- Habr: [creatman](https://habr.com/ru/users/creatman/)
- dev.to: [@creatman](https://dev.to/creatman)

## Лицензия

[MIT](LICENSE) · Николай Подоляк
