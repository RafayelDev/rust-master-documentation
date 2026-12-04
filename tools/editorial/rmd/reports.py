"""Generated files: quality reports, rule reference, glossary, term table."""
from __future__ import annotations

import os
from collections import Counter, defaultdict
from datetime import date
from pathlib import Path

from . import checks_lang, markdown
from .config import Config
from .context import Context
from .managed import LEVEL, STATUS
from .rules import RULES

HEADER = "<!-- Файл создан командой `python tools/editorial/cli.py report`. Не редактируйте вручную. -->\n"


def _write(cfg: Config, rel: str, text: str) -> str:
    path = cfg.root / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text.rstrip() + "\n", encoding="utf-8")
    return rel


def _meta(cfg: Config, rel: str) -> dict | None:
    p = cfg.root / rel
    if not p.is_file():
        return None
    meta, _, _ = markdown.parse_front_matter(p.read_text(encoding="utf-8").split("\n"))
    return meta or {}


def _counts_by_file(ctx: Context) -> dict[str, Counter]:
    out: dict[str, Counter] = defaultdict(Counter)
    for f in ctx.findings:
        out[f.rel][f.severity] += 1
    return out


def _outdated(ctx: Context) -> set[str]:
    return {f.rel for f in ctx.findings if f.rule == "PAR006"}


def coverage_matrix(cfg: Config, ctx: Context) -> str:
    counts = _counts_by_file(ctx)
    outdated = _outdated(ctx)
    lines = [HEADER, "# Матрица покрытия", "",
             f"Дата: {date.today().isoformat()}. Источник плана: `editorial/data/curriculum.toml`.", "",
             "RU и EN — статус файла (`—` — файла нет). «Ошибки/предупр.» — по обеим версиям.", ""]
    for ch in cfg.curriculum.chapters:
        units = [ch] + ch.sections
        if not ch.all_lessons():
            continue
        lines += [f"## {ch.key}. {ch.title_ru}", "",
                  "| Урок | id | Уровень | RU | EN | Ошибки/предупр. |", "|---|---|---|---|---|---|"]
        for u in units:
            for les in u.lessons:
                ru_m, en_m = _meta(cfg, les.rel_ru), _meta(cfg, les.rel_en)
                ru_s = STATUS["ru"][ru_m.get("status")] if ru_m is not None else "—"
                en_s = "—" if en_m is None else ("устарел" if les.rel_en in outdated else STATUS["ru"][en_m.get("status")])
                c = counts.get(les.rel_ru, Counter()) + counts.get(les.rel_en, Counter())
                err = f"{c['error']}/{c['warning']}" if (ru_m is not None or en_m is not None) else ""
                where = f"{u.dir.split('/')[-1]}/" if u is not ch else ""
                lines.append(f"| {where}{les.title_ru} | `{les.id}` | {LEVEL['ru'][les.level]} | {ru_s} | {en_s} | {err} |")
        lines.append("")
    return "\n".join(lines)


def progress(cfg: Config, ctx: Context) -> str:
    rows = []
    tot = Counter()
    for ch in cfg.curriculum.chapters:
        les = ch.all_lessons()
        if not les:
            continue
        c = Counter()
        for le in les:
            c["planned"] += 1
            rm, em = _meta(cfg, le.rel_ru), _meta(cfg, le.rel_en)
            c["ru"] += rm is not None
            c["en"] += em is not None
            c["done"] += bool(rm and rm.get("status") == "done")
        tot += c
        rows.append(f"| {ch.key}. {ch.title_ru} | {c['planned']} | {c['ru']} | {c['en']} | {c['done']} |")
    pct = lambda a, b: f"{100 * a / b:.0f}%" if b else "0%"
    summ = ctx.stats.get("summary", {})
    out = [HEADER, "# Прогресс", "", f"Дата: {date.today().isoformat()}.", "",
           f"- Уроков в плане: {tot['planned']}",
           f"- Написано на русском: {tot['ru']} ({pct(tot['ru'], tot['planned'])})",
           f"- Переведено на английский: {tot['en']} ({pct(tot['en'], tot['planned'])})",
           f"- Со статусом done: {tot['done']}",
           f"- Последняя проверка: ошибок {summ.get('error', 0)}, предупреждений {summ.get('warning', 0)}, "
           f"советов {summ.get('info', 0)} в {ctx.stats.get('documents', 0)} документах", "",
           "## По главам", "", "| Глава | В плане | RU | EN | done |", "|---|---|---|---|---|", *rows, "",
           "## По учебным маршрутам", "", "| Маршрут | Уроков | Написано (RU) |", "|---|---|---|"]
    cur = cfg.curriculum
    for t in cur.tracks:
        ids = []
        for item in t.items:
            kind, _, ref = item.partition(":")
            if kind == "lesson":
                ids.append(ref)
            else:
                unit = next((u for u in cur.units_by_dir.values() if u.key == ref), None)
                if unit:
                    ids += [x.id for x in unit.all_lessons()]
        ids = list(dict.fromkeys(ids))
        written = sum(1 for i in ids if (cfg.root / cur.lessons[i].rel_ru).is_file())
        out.append(f"| {t.title_ru} | {len(ids)} | {written} ({pct(written, len(ids))}) |")
    return "\n".join(out)


def technical_audit(cfg: Config, ctx: Context) -> str:
    code = ctx.stats.get("code", {})
    cargo = ctx.stats.get("cargo")
    cod = [f for f in ctx.findings if f.rule.startswith("COD")]
    out = [HEADER, "# Технический аудит кода", "", f"Дата: {date.today().isoformat()}.", ""]
    if not code:
        out.append("Проверка кода в этом запуске не выполнялась (`--no-code`).")
    else:
        bm = code.get("by_mode", {})
        out += [f"- Компилятор: `{code.get('rustc') or 'не найден'}`",
                f"- Блоков `rust`: {code.get('blocks', 0)}; проверено успешно: {code.get('ok', 0)}; "
                f"с ошибками: {code.get('failed', 0)}; пропущено (`ignore`): {code.get('ignored', 0)}",
                f"- Режимы: компиляция {bm.get('check', 0)}, запуск со сверкой вывода {bm.get('run', 0)}, "
                f"ожидаемая ошибка компиляции {bm.get('fail', 0)}, ожидаемая паника {bm.get('panic', 0)}",
                f"- Взято из кэша: {code.get('cached', 0)}"]
    if cargo is not None:
        out.append(f"- Пакеты Cargo: {cargo.get('packages', 0)}, `cargo test` прошли: {cargo.get('ok', 0)}, "
                   f"упали: {cargo.get('failed', 0)}")
    else:
        out.append("- Пакеты Cargo в этом запуске не проверялись (нужен флаг `--cargo`).")
    out += ["", "## Проблемы", ""]
    if cod:
        out += ["| Файл | Строка | Правило | Сообщение |", "|---|---|---|---|"]
        for f in cod:
            msg = f.message.replace("\n", " ").replace("|", "\\|")
            out.append(f"| `{f.rel}` | {f.line} | {f.rule} | {msg[:200]} |")
    else:
        out.append("Нет.")
    reasons = []
    for rel in sorted(ctx._docs):
        d = ctx._docs[rel]
        for c, text in d.directives("ignore-reason"):
            reasons.append(f"| `{rel}` | {c.line} | {text} |")
    out += ["", "## Непроверяемые блоки и причины", ""]
    out += (["| Файл | Строка | Причина |", "|---|---|---|", *reasons] if reasons else ["Нет."])
    return "\n".join(out)


def terminology_check(cfg: Config, ctx: Context) -> str:
    trm = [f for f in ctx.findings if f.rule.startswith("TRM")]
    usage_ru, usage_en = Counter(), Counter()
    for rel, d in ctx._docs.items():
        if cfg.is_generated(rel):
            continue
        for term, n in checks_lang.term_usage(ctx, d).items():
            if n:
                (usage_en if d.lang == "en" else usage_ru)[term] += 1
    out = [HEADER, "# Проверка терминологии", "", f"Дата: {date.today().isoformat()}. "
           "Словарь: `editorial/data/terms.toml`, таблица: [term-table.md](../00-FOUNDATION/terminology/term-table.md).", "",
           "## Замечания", ""]
    if trm:
        out += ["| Файл | Строка | Правило | Сообщение |", "|---|---|---|---|"]
        for f in trm:
            out.append(f"| `{f.rel}` | {f.line} | {f.rule} | {f.message.replace('|', '/')} |")
    else:
        out.append("Нет.")
    out += ["", "## Употребление терминов", "", "Сколько документов используют термин.", "",
            "| Термин (RU) | Термин (EN) | Документов RU | Документов EN |", "|---|---|---|---|"]
    for t in sorted(cfg.terms, key=lambda t: t["ru"]):
        out.append(f"| {t['ru']} | {t['en']} | {usage_ru[t['en']]} | {usage_en[t['en']]} |")
    return "\n".join(out)


def rules_reference(cfg: Config) -> str:
    out = [HEADER, "# Правила редакторской проверки", "",
           "Список создаётся из `tools/editorial/rmd/rules.py`, поэтому совпадает с тем, что реально проверяется.",
           "Подробно о правиле: `python tools/editorial/cli.py explain STY003`.", ""]
    groups = [("STR", "Структура"), ("STY", "Стиль"), ("TRM", "Терминология"),
              ("PAR", "Согласованность RU/EN"), ("LNK", "Ссылки"), ("COD", "Код")]
    for prefix, title in groups:
        out += [f"## {title}", "", "| Правило | Уровень | Что проверяет | Как исправить |", "|---|---|---|---|"]
        for r in RULES.values():
            if r.id.startswith(prefix):
                sev = cfg.severity_override(r.id) or r.severity
                out.append(f"| {r.id} | {sev} | {r.title} | {r.fix.replace('|', '/')} |")
        out.append("")
    return "\n".join(out)


def glossary(cfg: Config, lang: str) -> str:
    cur = cfg.curriculum
    title = "Глоссарий" if lang == "ru" else "Glossary"
    fm = (f"---\nid: 19-appendices/glossary\ntype: guide\ntitle: {title}\nstatus: draft\n---\n\n")
    intro = ("Термины в алфавитном порядке. В скобках — английский эквивалент, который встречается в "
             "сообщениях компилятора и англоязычной документации." if lang == "ru" else
             "Terms in alphabetical order, with the Russian translation used in this documentation.")
    out = [fm + HEADER, f"# {title}", "", intro, ""]
    key = "ru" if lang == "ru" else "en"
    here = "19-APPENDICES/glossary/README.md" if lang == "ru" else "19-APPENDICES/glossary/README.en.md"
    for t in sorted(cfg.terms, key=lambda t: t[key].lower()):
        other = t["en"] if lang == "ru" else t["ru"]
        definition = t.get(f"definition_{lang}", "")
        line = f"- **{t[key]}** ({other}) — {definition}"
        les = cur.lessons.get(t.get("lesson", ""))
        if les:
            target = les.rel_ru if lang == "ru" else les.rel_en
            if (cfg.root / target).is_file():
                link = Path(os.path.relpath(target, os.path.dirname(here))).as_posix()
                line += f" [{'Урок' if lang == 'ru' else 'Lesson'}]({link})."
        out.append(line)
    return "\n".join(out)


def term_table(cfg: Config) -> str:
    out = [HEADER, "# Таблица терминов / Term table", "",
           "Источник: `editorial/data/terms.toml`. Нарушения проверяет правило TRM001.", "",
           "| Русский | English | Запрещено (RU) | Forbidden (EN) | Примечание |", "|---|---|---|---|---|"]
    for t in sorted(cfg.terms, key=lambda t: t["ru"]):
        fr = ", ".join(f"`{x}`" for x in t.get("forbidden_ru", []))
        fe = ", ".join(f"`{x}`" for x in t.get("forbidden_en", []))
        out.append(f"| {t['ru']} | {t['en']} | {fr} | {fe} | {t.get('note', '').replace('|', '/')} |")
    out += ["", "## Имена собственные", "", "| Правильно | Ошибочные варианты (регулярные выражения) |", "|---|---|"]
    for n in cfg.names:
        out.append(f"| {n['canonical']} | {', '.join(f'`{w}`' for w in n.get('wrong', []))} |")
    return "\n".join(out)


def write_all(cfg: Config, ctx: Context) -> list[str]:
    return [
        _write(cfg, "quality/coverage-matrix.md", coverage_matrix(cfg, ctx)),
        _write(cfg, "quality/progress.md", progress(cfg, ctx)),
        _write(cfg, "quality/technical-audit.md", technical_audit(cfg, ctx)),
        _write(cfg, "quality/terminology-check.md", terminology_check(cfg, ctx)),
        _write(cfg, "editorial/RULES.md", rules_reference(cfg)),
        _write(cfg, "19-APPENDICES/glossary/README.md", glossary(cfg, "ru")),
        _write(cfg, "19-APPENDICES/glossary/README.en.md", glossary(cfg, "en")),
        _write(cfg, "00-FOUNDATION/terminology/term-table.md", term_table(cfg)),
    ]
