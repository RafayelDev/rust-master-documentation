"""Structure (STR*), link (LNK*) and managed-block checks."""
from __future__ import annotations

import re
from pathlib import Path
from urllib.parse import unquote

from . import managed
from .context import Context
from .markdown import Document

PLACEHOLDER_RE = re.compile(r"\b(TODO|TBD|FIXME)\b|lorem ipsum|\{\{\s*\w+\s*\}\}", re.IGNORECASE)
LESSON_NAME_RE = re.compile(r"^(\d{2})-([a-z0-9]+(?:-[a-z0-9]+)*)(\.en)?\.md$")
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
EDITIONS = {"2015", "2018", "2021", "2024"}


def _h1_and_skips(ctx: Context, doc: Document) -> None:
    prev = 0
    seen: set[tuple] = set()
    parent = ""
    for h in doc.headings:
        if prev and h.level > prev + 1:
            ctx.emit(doc, "STR004", h.line, f"после заголовка уровня {prev} идёт уровень {h.level}: «{h.plain}»")
        prev = h.level
        if h.level <= 2:
            parent = h.plain
        key = (parent if h.level > 2 else "", h.level, h.plain.lower())
        if key in seen:
            ctx.emit(doc, "STR015", h.line, f"заголовок «{h.plain}» уже есть в этом разделе")
        seen.add(key)


def _empty_sections(ctx: Context, doc: Document) -> None:
    content_lines = {ln for b in doc.blocks if b.kind != "heading" for ln, _ in b.parts}
    for cb in doc.code_blocks:
        content_lines.add(cb.line)
    for i, h in enumerate(doc.headings):
        end = len(doc.lines) + 1
        for nxt in doc.headings[i + 1:]:
            if nxt.level <= h.level:
                end = nxt.line
                break
        has_sub = any(n.line < end and n.level > h.level for n in doc.headings[i + 1:])
        if has_sub:
            continue
        if not any(h.line < ln < end for ln in content_lines):
            ctx.emit(doc, "STR006", h.line, f"раздел «{h.plain}» пуст")


def check_structure(ctx: Context, doc: Document) -> None:
    cfg = ctx.cfg
    if doc.unclosed_fence:
        ctx.emit(doc, "STR007", doc.unclosed_fence, "блок кода не закрыт")
    for cb in doc.code_blocks:
        if not cb.lang:
            ctx.emit(doc, "STR007", cb.line, "у блока кода не указан язык",
                     "```rust, ```toml, ```console, ```text или ```output")
    _h1_and_skips(ctx, doc)
    h1 = [h for h in doc.headings if h.level == 1]

    if cfg.is_meta(doc.rel):
        if len(h1) != 1:
            ctx.emit(doc, "STR003", h1[1].line if len(h1) > 1 else 1, f"заголовков H1: {len(h1)}, нужен один")
        _empty_sections(ctx, doc)
        return

    if doc.meta is None:
        ctx.emit(doc, "STR001", 1, doc.meta_error or "нет front matter",
                 "Скопируйте блок метаданных из шаблона в templates/")
        return

    meta = doc.meta
    schema = cfg.meta_schema
    dtype = meta.get("type")
    required = list(schema["required"]["all"]) + list(schema["required"].get(dtype, []))
    for key in required:
        if key not in meta or meta[key] in ("", None):
            ctx.emit(doc, "STR002", 1, f"нет поля «{key}»")
    if dtype is not None and dtype not in schema["types"]:
        ctx.emit(doc, "STR002", 1, f"type: «{dtype}» — допустимо: {', '.join(schema['types'])}")
    if "level" in meta and meta["level"] not in schema["levels"]:
        ctx.emit(doc, "STR002", 1, f"level: «{meta['level']}» — допустимо: {', '.join(schema['levels'])}")
    if meta.get("status") not in schema["statuses"]:
        ctx.emit(doc, "STR002", 1, f"status: «{meta.get('status')}» — допустимо: {', '.join(schema['statuses'])}")
    if "prerequisites" in meta and not isinstance(meta["prerequisites"], list):
        ctx.emit(doc, "STR002", 1, "prerequisites должен быть списком: [id-1, id-2] или []")
    if "edition" in meta and str(meta["edition"]) not in EDITIONS:
        ctx.emit(doc, "STR002", 1, f"edition: «{meta['edition']}» — допустимо: {', '.join(sorted(EDITIONS))}")
    if meta.get("status") == "done":
        if not DATE_RE.match(str(meta.get("reviewed", ""))):
            ctx.emit(doc, "STR014", 1, "status: done, но нет поля reviewed: ГГГГ-ММ-ДД")

    # H1 = title
    if len(h1) != 1:
        ctx.emit(doc, "STR003", h1[1].line if len(h1) > 1 else 1, f"заголовков H1: {len(h1)}, нужен один")
    elif str(meta.get("title", "")).strip() != h1[0].plain:
        ctx.emit(doc, "STR003", h1[0].line, f"H1 «{h1[0].plain}» не совпадает с title «{meta.get('title')}»")

    # required sections, in order
    if dtype:
        wanted = cfg.sections_for(dtype, doc.lang)
        h2 = [h.plain for h in doc.headings if h.level == 2]
        positions = []
        for name in wanted:
            if name not in h2:
                ctx.emit(doc, "STR005", 1, f"нет раздела «## {name}»",
                         f"Обязательные разделы для type: {dtype}: {', '.join(wanted)}")
            else:
                positions.append((h2.index(name), name))
        for (a, an), (b, bn) in zip(positions, positions[1:]):
            if b < a:
                ctx.emit(doc, "STR005", 1, f"раздел «{bn}» должен идти после «{an}»")
    _empty_sections(ctx, doc)

    # placeholders and template hints
    sev = "info" if doc.status == "draft" else "error"
    for b in doc.blocks:
        m = PLACEHOLDER_RE.search(b.text)
        if m:
            ctx.emit(doc, "STR012", b.line_at(m.start()), f"заглушка «{m.group(0)}»", severity=sev)
    for c in doc.comments:
        if c.text.strip().lower().startswith("hint:"):
            ctx.emit(doc, "STR012", c.line, "осталась подсказка шаблона <!-- hint: ... -->",
                     "Выполните подсказку и удалите комментарий", severity=sev)

    _naming_and_curriculum(ctx, doc)


def _naming_and_curriculum(ctx: Context, doc: Document) -> None:
    cfg = ctx.cfg
    meta = doc.meta or {}
    doc_id = str(meta.get("id", ""))
    name = Path(doc.rel).name
    folder = str(Path(doc.rel).parent.as_posix())
    cur = cfg.curriculum

    if name in ("README.md", "README.en.md"):
        expected = folder.lower()
        if doc_id and doc_id != expected:
            ctx.emit(doc, "STR008", 1, f"id README должен совпадать с путём папки: «{expected}», а не «{doc_id}»")
        if folder not in cur.units_by_dir:
            ctx.emit(doc, "STR010", 1, f"папка «{folder}» не описана в curriculum.toml")
        return

    m = LESSON_NAME_RE.match(name)
    if not m:
        ctx.emit(doc, "STR008", 1, f"имя «{name}» не соответствует шаблону NN-id.md")
        return
    if doc_id and m.group(2) != doc_id:
        ctx.emit(doc, "STR008", 1, f"имя файла говорит id «{m.group(2)}», а в метаданных «{doc_id}»")
    lesson = cur.lessons.get(doc_id)
    if lesson is None:
        ctx.emit(doc, "STR010", 1, f"id «{doc_id}» нет в editorial/data/curriculum.toml")
    else:
        expected = lesson.rel_ru if doc.lang == "ru" else lesson.rel_en
        if expected != doc.rel:
            ctx.emit(doc, "STR008", 1, f"по учебному плану файл должен лежать в «{expected}»")
        if meta.get("type") and meta["type"] != lesson.type:
            ctx.emit(doc, "STR002", 1, f"type «{meta['type']}», а в curriculum.toml «{lesson.type}»")
        if meta.get("level") and meta["level"] != lesson.level:
            ctx.emit(doc, "STR002", 1, f"level «{meta['level']}», а в curriculum.toml «{lesson.level}»")
    for pre in meta.get("prerequisites", []) or []:
        if pre not in cur.lessons:
            ctx.emit(doc, "STR011", 1, f"prerequisites: «{pre}» нет в учебном плане")


def check_duplicate_ids(ctx: Context, docs: list[Document], targets: set[str]) -> None:
    by_id: dict[tuple[str, str], list[Document]] = {}
    for d in docs:
        if d.meta and d.meta.get("id"):
            by_id.setdefault((d.lang, str(d.meta["id"])), []).append(d)
    for (lang, doc_id), group in by_id.items():
        if len(group) > 1:
            for d in group:
                if d.rel in targets:
                    others = ", ".join(o.rel for o in group if o is not d)
                    ctx.emit(d, "STR009", 1, f"id «{doc_id}» также в: {others}")


def check_managed(ctx: Context, doc: Document) -> None:
    for name, b, e in managed.find_blocks(doc.lines):
        new = managed.render(ctx.cfg, name, doc.rel, doc.lang)
        if new is None:
            ctx.emit(doc, "STR013", b + 1, f"неизвестный автоматический блок «{name}»")
        elif doc.lines[b + 1:e] != new:
            ctx.emit(doc, "STR013", b + 1, f"блок «{name}» устарел",
                     "python tools/editorial/cli.py sync")


# --------------------------------------------------------------------- links
def check_links(ctx: Context, doc: Document) -> None:
    for link in doc.links:
        target = link.target.strip()
        if not link.text.strip():
            what = "alt-текст изображения" if link.image else "текст ссылки"
            ctx.emit(doc, "LNK005", link.line, f"пустой {what}: ({target})")
        if target.startswith("http://"):
            ctx.emit(doc, "LNK004", link.line, f"небезопасная ссылка {target}")
        if re.match(r"^[a-zA-Z][a-zA-Z+.-]*:", target):
            continue
        if not target:
            ctx.emit(doc, "LNK001", link.line, "пустой адрес ссылки")
            continue
        path_part, _, anchor = target.partition("#")
        if path_part:
            dest = (doc.path.parent / unquote(path_part)).resolve()
            if not dest.exists():
                ctx.emit(doc, "LNK001", link.line, f"нет файла: {path_part}")
                continue
            if dest.is_dir():
                en_readme = dest / "README.en.md"
                if doc.lang == "en" and en_readme.exists():
                    ctx.emit(doc, "LNK003", link.line, f"ссылка на папку откроет русский README: {path_part}",
                             f"Ссылайтесь на {path_part.rstrip('/')}/README.en.md")
                dest = dest / "README.md"
        else:
            dest = doc.path

        if dest.suffix == ".md":
            if doc.lang == "ru" and dest.name.endswith(".en.md"):
                ctx.emit(doc, "LNK003", link.line, f"русский текст ссылается на английскую версию: {path_part}")
            if doc.lang == "en" and not dest.name.endswith(".en.md") and path_part:
                counterpart = dest.with_name(dest.name[:-3] + ".en.md")
                if counterpart.exists():
                    ctx.emit(doc, "LNK003", link.line, f"английский текст ссылается на русскую версию: {path_part}",
                             f"Ссылайтесь на {counterpart.name}")
            if anchor and dest.exists():
                target_doc = ctx.doc_at(dest)
                if target_doc is not None and unquote(anchor).lower() not in target_doc.anchors():
                    ctx.emit(doc, "LNK002", link.line, f"нет якоря #{anchor} в {dest.name}")
