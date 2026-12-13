# Редакторские скиллы проекта

Здесь лежат открытые Agent Skills, которые помогают редактировать главы
«Сказок Молодого Туда»: убирать ИИ-штампы, канцелярит и «гладкий машинный
ритм», проверять строку, механику и канон серии.

Главный вход — `tud-editor`. Он знает правила проекта и решает, какой скилл
подключить. Остальные скиллы можно вызывать и напрямую.

## Что установлено

| Скилл | Источник | Звёзды* | Лицензия | Зачем |
|---|---|---:|---|---|
| `tud-editor` | этот проект | — | — | Маршрутизатор и проектные правила: приоритет голоса, исключения, порядок проходов |
| `humanizer` | [blader/humanizer](https://github.com/blader/humanizer) | 79 826 | MIT | Английские AI-штампы: staged openers, triads, one-line closers, inflated claims |
| `humanizer-ru` | [smixs/humanizer-ru](https://github.com/smixs/humanizer-ru) | 242 | MIT | Русский AI-слоп, канцелярит, вода; есть детерминированный линтер |
| `sepia` | [Nanako0129/sepia](https://github.com/Nanako0129/sepia) | 4 089 | MIT | Художественная проза: архитектура нарратива, discourse, style; режимы review/refactor |
| `line-editor` | [Calliope-Editor/writing-skills](https://github.com/Calliope-Editor/writing-skills) | 20 | MIT | Строка: фильтры, overwriting, плоский ритм, voice slips |
| `copy-editor` | [Calliope-Editor/writing-skills](https://github.com/Calliope-Editor/writing-skills) | 20 | MIT | Орфография, пунктуация, единообразие, house style |
| `developmental-editor` | [Calliope-Editor/writing-skills](https://github.com/Calliope-Editor/writing-skills) | 20 | MIT | Структура, темп, арка, ставки, причинность |
| `continuity-editor` | [Calliope-Editor/writing-skills](https://github.com/Calliope-Editor/writing-skills) | 20 | MIT | Канон, таймлайн, противоречия между главами |

\* Звёзды GitHub на 12 декабря 2026 года. Они быстро меняются; цифры нужны
только для ориентира.

## Почему такой набор

`humanizer` — самый популярный открытый скилл против AI-текста, но он написан
под англоязычную публицистику. `humanizer-ru` закрывает русскую специфику:
канцелярит, «является», «в современном мире», штампы ChatGPT. `sepia` —
редкий скилл, который смотрит именно на художественную прозу и нарративную
архитектуру, а не только на слова-маркеры.

Отдельная история — редакторские скиллы Calliope. У них мало звёзд, потому что
проект новый и нишевый, но это не «ещё один humanizer»: `line-editor`,
`copy-editor`, `developmental-editor` и `continuity-editor` специально сделаны
для художественной редактуры и не переписывают текст за автора. Для проекта,
где важен голос, это полезнее, чем многозвёздные универсальные «улучшатели».

## Приоритет правил

1. `AGENTS.md` и прямой замысел автора.
2. `tud-editor`.
3. Настройки upstream-скиллов по умолчанию.

Практические исключения проекта:

- длинное тире сохраняется только в репликах; в авторской речи его нет;
- длинные плавные предложения не считаются «водой»;
- «ё» сохраняется;
- намеренные повторы и сезонные рефрены не вычищаются;
- «человечность» не добавляется через сленг или ошибки.

## Установка и обновление

OpenCode ищет скиллы в `.opencode/skills/<id>/SKILL.md`. Чтобы обновить
upstream-скилл, склонируйте репозиторий и скопируйте нужные файлы, сохранив
`LICENSE`. Не редактируйте upstream `SKILL.md` без необходимости: проектные
исключения лучше держать в `tud-editor`, чтобы обновление было предсказуемым.

Закреплённые версии (commit SHA):

- `blader/humanizer` — `a32f24407364c74c812b43c15926d638bee1e072`
- `smixs/humanizer-ru` — `ff990df404f78fb1a43fc574a725490bd1be8070`
- `Nanako0129/sepia` — `c2d7c3d47bd5e4ab6bde0bcf78edd8a02526ef37`
- `Calliope-Editor/writing-skills` — `2fad031982cbbcb00c4da14c2fc9712d2daa78da`

## Что именно скопировано

- `tud-editor`: `SKILL.md` и `scripts/lint-tud.py` — обёртка над линтером
  `humanizer-ru`, которая скрывает конфликтующее с проектом правило о длинном
  тире и оставляет остальные проверки.
- `humanizer`: `SKILL.md`, `LICENSE`.
- `humanizer-ru`: `SKILL.md`, `LICENSE`, `references/patterns.md`,
  `scripts/lint.py`, `knowledge/corrections.md`.
- `sepia`: `SKILL.md`, `LICENSE`, весь `references/` (включая `domains/`,
  `languages/`, `voices/`). Служебный `agents/openai.yaml` не нужен OpenCode и
  не включён.
- Calliope: по одному `SKILL.md` для каждого редактора плюс общий `LICENSE`.

Все upstream-файлы сохранены без изменений. Проектные поправки живут только в
`tud-editor`.
