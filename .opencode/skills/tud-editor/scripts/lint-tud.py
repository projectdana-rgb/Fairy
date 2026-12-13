#!/usr/bin/env python3
"""Обёртка над humanizer-ru/lint.py для проекта «Сказки Молодого Туда».

Правило 23 upstream-линтера («длинное тире») конфликтует с house style проекта:
длинное тире (—) обязательно в репликах, но запрещено в авторской речи. Обёртка
скрывает находки upstream-правила 23, которое не различает диалог и нарратив,
и пересчитывает итог, оставляя остальные проверки без изменений.

Использование:
    python3 .opencode/skills/tud-editor/scripts/lint-tud.py файл.md
    python3 .opencode/skills/tud-editor/scripts/lint-tud.py < файл.md
    python3 .opencode/skills/tud-editor/scripts/lint-tud.py --self-test
"""
from __future__ import annotations

import subprocess
import sys
from pathlib import Path

DASH_RULE = "[23 длинное тире]"
SKIP_PREFIXES = ("итого:", "ГЕЙТ НЕ ПРОЙДЕН", "текст не готов")


def upstream_linter() -> Path:
    # .../.opencode/skills/tud-editor/scripts/lint-tud.py
    return Path(__file__).resolve().parents[2] / "humanizer-ru" / "scripts" / "lint.py"


def main() -> int:
    linter = upstream_linter()
    if not linter.exists():
        print(f"Не найден линтер: {linter}", file=sys.stderr)
        return 2

    args = sys.argv[1:]
    if "--self-test" in args:
        return subprocess.run([sys.executable, str(linter), *args]).returncode

    if args:
        proc = subprocess.run(
            [sys.executable, str(linter), *args],
            text=True,
            capture_output=True,
        )
    else:
        proc = subprocess.run(
            [sys.executable, str(linter)],
            input=sys.stdin.read(),
            text=True,
            capture_output=True,
        )

    if proc.stderr:
        print(proc.stderr, file=sys.stderr, end="")

    findings = []
    for line in proc.stdout.splitlines():
        if DASH_RULE in line:
            continue
        if line.startswith(SKIP_PREFIXES):
            continue
        findings.append(line)

    errors = sum(1 for line in findings if line.startswith("ERROR"))
    warnings = sum(1 for line in findings if line.startswith("WARN"))

    for line in findings:
        print(line)

    print()
    print(
        "humanizer-ru: правило 23 (длинное тире) скрыто: "
        "в репликах тире разрешено, в авторской речи запрещено."
    )
    print(
        f"итого без тире: {errors} errors, {warnings} warnings -> "
        + ("есть ошибки" if errors else "чисто")
    )

    if proc.returncode == 2:
        return 2
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
