#!/usr/bin/env python3
"""Editorial tool for Rust Master Documentation.

    python tools/editorial/cli.py check [PATH ...] [--no-code] [--cargo] [--strict]
    python tools/editorial/cli.py new <lesson-id>
    python tools/editorial/cli.py sync
    python tools/editorial/cli.py report [--no-code] [--cargo]
    python tools/editorial/cli.py mark-translated <file.en.md>
    python tools/editorial/cli.py translation-diff <file.md>
    python tools/editorial/cli.py explain <RULE>
    python tools/editorial/cli.py rules
    python tools/editorial/cli.py term <word>
    python tools/editorial/cli.py stats <file.md> ...
    python tools/editorial/cli.py scaffold

Run from any folder inside the repository.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from rmd import authoring, config, markdown, reports, runner  # noqa: E402
from rmd.checks_style import text_stats  # noqa: E402
from rmd.rules import RULES, describe  # noqa: E402

SEV_RANK = {"info": 0, "warning": 1, "error": 2}
LABEL = {"error": "ОШИБКА", "warning": "ПРЕДУПР", "info": "СОВЕТ"}


def _utf8_stdout() -> None:
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8")
        except (AttributeError, ValueError):
            pass


def format_findings(findings, min_sev: str = "info") -> str:
    out, current = [], None
    for f in findings:
        if SEV_RANK[f.severity] < SEV_RANK[min_sev]:
            continue
        if f.rel != current:
            current = f.rel
            out.append(f"\n{f.rel}")
        out.append(f"  {f.line:>4}: [{LABEL[f.severity]} {f.rule}] {f.message}")
        if f.suggestion:
            out.append(f"        → {f.suggestion}")
    return "\n".join(out)


def cmd_check(cfg, args) -> int:
    targets = runner.normalize_targets(cfg, args.paths)
    ctx = runner.run_checks(cfg, targets, code=not args.no_code, cargo=args.cargo)
    summ = runner.summarize(ctx.findings)
    if args.format == "json":
        print(json.dumps({"summary": summ, "stats": ctx.stats,
                          "findings": [f.as_dict() for f in ctx.findings]}, ensure_ascii=False, indent=2))
    else:
        text = format_findings(ctx.findings, args.min_severity)
        if text.strip():
            print(text)
        code = ctx.stats.get("code")
        tail = ""
        if code and code.get("blocks"):
            tail = (f"; блоков rust: {code['blocks']}, успешно {code['ok']}, с ошибками {code['failed']}, "
                    f"пропущено {code['ignored']}")
        print(f"\nДокументов: {ctx.stats['documents']}. Ошибок: {summ['error']}, "
              f"предупреждений: {summ['warning']}, советов: {summ['info']}{tail}.")
    if summ["error"] or (args.strict and summ["warning"]):
        return 1
    return 0


def cmd_report(cfg, args) -> int:
    ctx = runner.run_checks(cfg, None, code=not args.no_code, cargo=args.cargo)
    ctx.stats["summary"] = runner.summarize(ctx.findings)
    for rel in reports.write_all(cfg, ctx):
        print(f"записан {rel}")
    s = ctx.stats["summary"]
    print(f"Ошибок: {s['error']}, предупреждений: {s['warning']}, советов: {s['info']}.")
    return 0


def cmd_sync(cfg, args) -> int:
    rels = [r for r in runner.discover(cfg) if not cfg.is_generated(r)]
    changed = authoring.sync_all(cfg, rels)
    for rel, names in changed:
        print(f"обновлено: {rel} ({', '.join(names)})")
    if not changed:
        print("все автоматические блоки актуальны")
    return 0


def cmd_new(cfg, args) -> int:
    for p in authoring.new_document(cfg, args.id):
        print(f"создан {cfg.rel(p)}")
    authoring.sync_all(cfg, [r for r in runner.discover(cfg) if not cfg.is_generated(r)])
    print("Дальше: заполните разделы, удалите подсказки <!-- hint: -->, запустите check.")
    return 0


def cmd_scaffold(cfg, args) -> int:
    created = authoring.scaffold_readmes(cfg)
    for p in created:
        print(f"создан {cfg.rel(p)}")
    if not created:
        print("все README на месте")
    return 0


def cmd_mark(cfg, args) -> int:
    rel = cfg.rel(Path(args.file).resolve())
    digest = authoring.mark_translated(cfg, rel)
    print(f"source_hash = {digest}; снимок оригинала сохранён в editorial/snapshots/")
    return 0


def cmd_diff(cfg, args) -> int:
    rel = cfg.rel(Path(args.file).resolve())
    print(authoring.translation_diff(cfg, rel))
    return 0


def cmd_explain(cfg, args) -> int:
    print(describe(args.rule))
    return 0 if args.rule.upper() in RULES else 1


def cmd_rules(cfg, args) -> int:
    for r in RULES.values():
        sev = cfg.severity_override(r.id) or r.severity
        print(f"{r.id}  {sev:<7}  {r.title}")
    return 0


def cmd_term(cfg, args) -> int:
    q = args.word.lower()
    found = False
    for t in cfg.terms:
        hay = [t["ru"], t["en"], *t.get("forbidden_ru", []), *t.get("forbidden_en", [])]
        if any(q in h.lower() for h in hay) or t["_ru"].search(q) or t["_en"].search(q) or \
                any(r.search(q) for r in t["_forbidden_ru"] + t["_forbidden_en"]):
            found = True
            print(f"{t['ru']}  ↔  {t['en']}")
            if t.get("forbidden_ru") or t.get("forbidden_en"):
                print(f"  не использовать: {', '.join(t.get('forbidden_ru', []) + t.get('forbidden_en', []))}")
            if t.get("note"):
                print(f"  примечание: {t['note']}")
            print(f"  {t.get('definition_ru', '')}\n")
    for n in cfg.names:
        if q in n["canonical"].lower():
            found = True
            print(f"{n['canonical']} — {n.get('note', '')}")
    if not found:
        print("термин не найден в editorial/data/terms.toml")
    return 0


def cmd_stats(cfg, args) -> int:
    for p in args.files:
        path = Path(p).resolve()
        rel = cfg.rel(path)
        doc = markdown.parse(path, rel)
        s = text_stats(doc)
        print(rel)
        for k, v in s.items():
            print(f"  {k:<16} {v}")
    return 0


def main(argv=None) -> int:
    _utf8_stdout()
    ap = argparse.ArgumentParser(prog="cli.py", description="Редакторские проверки Rust Master Documentation")
    sub = ap.add_subparsers(dest="cmd", required=True)

    c = sub.add_parser("check", help="проверить документы (по умолчанию все)")
    c.add_argument("paths", nargs="*")
    c.add_argument("--no-code", action="store_true", help="не компилировать примеры")
    c.add_argument("--cargo", action="store_true", help="запустить cargo test для пакетов в 18-PRACTICE")
    c.add_argument("--strict", action="store_true", help="код возврата 1 и при предупреждениях")
    c.add_argument("--format", choices=["text", "json"], default="text")
    c.add_argument("--min-severity", choices=["info", "warning", "error"], default="info")
    c.set_defaults(func=cmd_check)

    r = sub.add_parser("report", help="полная проверка и генерация отчётов в quality/")
    r.add_argument("--no-code", action="store_true")
    r.add_argument("--cargo", action="store_true")
    r.set_defaults(func=cmd_report)

    sub.add_parser("sync", help="обновить автоматические оглавления").set_defaults(func=cmd_sync)
    sub.add_parser("scaffold", help="создать недостающие README глав и разделов").set_defaults(func=cmd_scaffold)

    n = sub.add_parser("new", help="создать пару RU/EN для урока из curriculum.toml")
    n.add_argument("id")
    n.set_defaults(func=cmd_new)

    m = sub.add_parser("mark-translated", help="отметить перевод синхронизированным")
    m.add_argument("file")
    m.set_defaults(func=cmd_mark)

    d = sub.add_parser("translation-diff", help="что изменилось в RU после последнего перевода")
    d.add_argument("file")
    d.set_defaults(func=cmd_diff)

    e = sub.add_parser("explain", help="описание правила")
    e.add_argument("rule")
    e.set_defaults(func=cmd_explain)

    sub.add_parser("rules", help="список правил").set_defaults(func=cmd_rules)

    t = sub.add_parser("term", help="найти термин в словаре")
    t.add_argument("word")
    t.set_defaults(func=cmd_term)

    s = sub.add_parser("stats", help="метрики текста")
    s.add_argument("files", nargs="+")
    s.set_defaults(func=cmd_stats)

    args = ap.parse_args(argv)
    cfg = config.load(Path.cwd())
    return args.func(cfg, args)


if __name__ == "__main__":
    sys.exit(main())
