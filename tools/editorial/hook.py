#!/usr/bin/env python3
"""Claude Code PostToolUse hook.

After Claude writes or edits a Markdown file inside the documentation, this
script checks that file together with its RU/EN pair. Errors and warnings
go to stderr with exit code 2, which Claude Code shows to Claude so it can
fix them right away. Clean files and files outside the documentation exit 0
silently.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

from rmd import config, runner  # noqa: E402


def main() -> int:
    try:
        sys.stderr.reconfigure(encoding="utf-8")
    except (AttributeError, ValueError):
        pass
    # Claude Code sends UTF-8 JSON. Reading sys.stdin as text would use the
    # locale code page on Windows (cp1251) and mangle Cyrillic paths.
    raw = sys.stdin.buffer.read()
    try:
        data = json.loads(raw.decode("utf-8-sig"))
    except (json.JSONDecodeError, UnicodeDecodeError, ValueError):
        print("editorial hook: не удалось разобрать JSON на stdin", file=sys.stderr)
        return 0
    tool_input = data.get("tool_input") or {}
    file_path = tool_input.get("file_path") or tool_input.get("path")
    if not file_path:
        return 0
    root = HERE.parents[1]
    path = Path(file_path)
    if not path.is_absolute():
        path = Path(data.get("cwd") or ".") / path
    path = path.resolve()
    if path.suffix != ".md" or not path.is_file():
        return 0
    try:
        rel = path.relative_to(root).as_posix()
    except ValueError:
        return 0
    cfg = config.load(root)
    if cfg.is_excluded(rel) or cfg.is_generated(rel):
        return 0

    ctx = runner.run_checks(cfg, [rel], code=True)
    shown = [f for f in ctx.findings if f.severity in ("error", "warning")]
    if not shown:
        return 0
    lines = [f"Редакторская проверка {rel}: ошибок {sum(f.severity == 'error' for f in shown)}, "
             f"предупреждений {sum(f.severity == 'warning' for f in shown)}. Исправьте до перехода к следующему файлу."]
    for f in shown[:40]:
        lines.append(f"{f.rel}:{f.line}: [{f.severity} {f.rule}] {f.message}"
                     + (f" → {f.suggestion}" if f.suggestion else ""))
    if len(shown) > 40:
        lines.append(f"... и ещё {len(shown) - 40}; полный список: python tools/editorial/cli.py check {rel}")
    print("\n".join(lines), file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main())
