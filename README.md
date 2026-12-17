# Сказки Молодого Туда

Статический литературный сайт серии «Сказки Молодого Туда». Первая книга — «Как Новый год пришёл в Молодой Туд» — на русском, английском, французском и испанском языках; вторая — «Весна в Молодом Туде» — на тех же четырёх языках; третья — «Лето в Молодом Туде» — пока на русском; четвёртая — «Осень в Молодом Туде» — на русском и английском.

## Что в репозитории

- `site/` — готовый статический сайт;
- `tools/` — сборка сайта из DOCX, карта иллюстраций и восстановленное начало французской главы 3;
- `.github/workflows/pages.yml` — публикация `site/` на GitHub Pages.

Подробности о структуре, сборке и правках текста — в `site/README.md`.

## Локальный просмотр

Из корня проекта:

```bash
mkdir -p /tmp/fairy-preview
ln -sfn "$PWD/site" /tmp/fairy-preview/Fairy
python3 -m http.server 4173 --directory /tmp/fairy-preview
```

Затем открыть `http://localhost:4173/Fairy/`.

Сайт собирается с базовым путём `/Fairy`, потому что GitHub Pages для репозитория `Fairy` публикует его по адресу `https://projectdana-rgb.github.io/Fairy/`. Для просмотра из корня можно пересобрать с `SITE_BASE= python3 tools/build_site.py`.

## Сборка

```bash
python3 tools/build_site.py
```

Скрипт читает DOCX-файлы из `~/Downloads` (первая книга), тексты из `tools/spring/` (вторая книга), `tools/summer/` (третья книга) и `tools/autumn/` (четвёртая книга) и заново собирает все страницы сайта.

## Публикация

Workflow публикует папку `site/` на GitHub Pages при каждом пуше в `main`.

После первого пуша в настройках репозитория нужно выбрать:

**Settings → Pages → Build and deployment → Source: GitHub Actions**

Если репозиторий называется `<username>.github.io`, сайт откроется по адресу `https://<username>.github.io/`. Иначе — по адресу `https://<username>.github.io/<repository>/`.
