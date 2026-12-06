"""Terminology (TRM*) and RU/EN parity (PAR*) checks."""
from __future__ import annotations

import hashlib
import re
from pathlib import Path

from .context import Context
from .markdown import Document, strip_inline_markup, words


# ---------------------------------------------------------------- terminology
def check_terms(ctx: Context, doc: Document) -> None:
    cfg = ctx.cfg
    lang = doc.lang
    blocks = doc.prose_blocks(("para", "list", "quote", "heading", "table"))
    for t in cfg.terms:
        for rx in t[f"_forbidden_{lang}"]:
            for b in blocks:
                for m in rx.finditer(b.text):
                    canon = t["ru"] if lang == "ru" else t["en"]
                    ctx.emit(doc, "TRM001", b.line_at(m.start()),
                             f"«{m.group(0)}» → используйте «{canon}»", t.get("note", ""))
    for n in cfg.names:
        for rx in n["_wrong"]:
            for b in blocks:
                for m in rx.finditer(b.text):
                    ctx.emit(doc, "TRM004", b.line_at(m.start()),
                             f"«{m.group(0)}» → «{n['canonical']}»", n.get("note", ""))

    # TRM002: first mention in a Russian lesson introduces the English term
    if lang != "ru" or doc.doc_type != "lesson":
        return
    prose = doc.prose_blocks(("para", "list", "quote", "table"))
    for t in cfg.terms:
        if not t.get("introduce"):
            continue
        first = None
        introduced = False
        # ru_match may cover only the first word of a multi-word term
        # («небезопасн\w*» in «небезопасный код (unsafe code)»), so allow up
        # to two words between the match and the parenthesis.
        en_rx = re.compile(r"^(?:\s+[^\s(]+){0,2}?\s*\((?:англ\.\s*)?"
                           + re.escape(t["en"].split()[0]), re.I)
        for b in prose:
            for m in t["_ru"].finditer(b.text):
                if first is None:
                    first = (b, m)
                if en_rx.match(b.text[m.end():m.end() + 40]) or any(
                        t["_ru"].search(link.text) for link in b.links):
                    introduced = True
            if introduced:
                break
        if first is not None and not introduced:
            b, m = first
            ctx.emit(doc, "TRM002", b.line_at(m.start()),
                     f"«{m.group(0)}» без английского эквивалента",
                     f"Например: «{t['ru']} ({t['en']})» или ссылка на урок/глоссарий")


def term_usage(ctx: Context, doc: Document) -> dict[str, int]:
    text = "\n".join(b.text for b in doc.prose_blocks(("para", "list", "quote", "heading", "table")))
    key = "_ru" if doc.lang == "ru" else "_en"
    return {t["en"]: len(t[key].findall(text)) for t in ctx.cfg.terms}


# --------------------------------------------------------------------- parity
def _without_link_labels(block) -> str:
    text = block.text
    for link in block.links:
        label = strip_inline_markup(link.text)
        if label:
            text = text.replace(label, " ", 1)
    return text


_BEGIN = re.compile(r"^\s*<!--\s*editorial:begin\s+\S+\s*-->\s*$")
_END = re.compile(r"^\s*<!--\s*editorial:end\s+\S+\s*-->\s*$")


def body_hash(doc: Document) -> str:
    """Hash of the author's text. Contents of managed blocks are left out:
    `sync` regenerates them from the curriculum, and that must not mark the
    translation as outdated."""
    lines, inside = [], False
    for ln in doc.lines[doc.body_start - 1:]:
        if _END.match(ln):
            inside = False
        if not inside:
            lines.append(ln.rstrip())
        if _BEGIN.match(ln):
            inside = True
    text = "\n".join(lines).strip("\n")
    return hashlib.sha256(text.encode("utf-8")).hexdigest()[:12]


def _strip_rust_comments(code: str) -> str:
    out, i, n = [], 0, len(code)
    in_str = False
    while i < n:
        c = code[i]
        if in_str:
            out.append(c)
            if c == "\\" and i + 1 < n:
                out.append(code[i + 1])
                i += 2
                continue
            if c == '"':
                in_str = False
            i += 1
            continue
        if c == '"':
            in_str = True
            out.append(c)
            i += 1
        elif code.startswith("//", i):
            j = code.find("\n", i)
            i = n if j == -1 else j
        elif code.startswith("/*", i):
            j = code.find("*/", i + 2)
            i = n if j == -1 else j + 2
        else:
            out.append(c)
            i += 1
    return "".join(out)


def normalize_code(lang: str, code: str) -> str:
    if lang == "rust":
        code = _strip_rust_comments(code)
    elif lang in ("toml", "sh", "bash", "powershell", "console"):
        code = "\n".join(re.sub(r"(^|\s)#.*$", "", ln) for ln in code.split("\n"))
    lines = [ln.rstrip() for ln in code.split("\n")]
    return "\n".join(ln for ln in lines if ln.strip())


def _internal_targets(ctx: Context, doc: Document) -> set[str]:
    out = set()
    for link in doc.links:
        t = link.target
        if not t or re.match(r"^[a-zA-Z][a-zA-Z+.-]*:", t) or t.startswith("#"):
            continue
        path = (doc.path.parent / t.partition("#")[0]).resolve()
        name = path.name
        if name.endswith(".en.md"):
            path = path.with_name(name[:-6] + ".md")
        if path.name == "README.md":
            path = path.parent
        try:
            out.add(path.relative_to(ctx.cfg.root).as_posix())
        except ValueError:
            out.add(str(path))
    return out


def check_parity(ctx: Context, ru: Document | None, en: Document | None, ru_rel: str) -> None:
    cfg = ctx.cfg
    if ru is None and en is not None:
        ctx.emit(en, "PAR008", 1, f"нет русского оригинала {ru_rel}")
        return
    if ru is None:
        return
    if en is None:
        sev = "warning" if ru.status in ("review", "done") else "info"
        if cfg.is_meta(ru.rel):
            sev = "warning"
        ctx.emit(ru, "PAR001", 1, f"нет файла {ru_rel[:-3]}.en.md", severity=sev)
        return

    # headings
    rl = [h.level for h in ru.headings]
    el = [h.level for h in en.headings]
    if rl != el:
        idx = next((i for i, (a, b) in enumerate(zip(rl, el)) if a != b), min(len(rl), len(el)))
        rh = ru.headings[idx] if idx < len(ru.headings) else None
        eh = en.headings[idx] if idx < len(en.headings) else None
        rdesc = f"RU стр. {rh.line} «{'#' * rh.level} {rh.plain}»" if rh else "RU: заголовков меньше"
        edesc = f"EN стр. {eh.line} «{'#' * eh.level} {eh.plain}»" if eh else "EN: заголовков меньше"
        ctx.emit(en, "PAR002", eh.line if eh else 1,
                 f"заголовков RU {len(rl)}, EN {len(el)}; первое расхождение: {rdesc} ↔ {edesc}")

    # code
    langs = set(cfg.code.get("parity_langs", []))
    rc = [c for c in ru.code_blocks if c.lang in langs]
    ec = [c for c in en.code_blocks if c.lang in langs]
    if [c.lang for c in rc] != [c.lang for c in ec]:
        ctx.emit(en, "PAR003", 1, f"блоки кода RU: {[c.lang for c in rc]}, EN: {[c.lang for c in ec]}")
    else:
        for a, b in zip(rc, ec):
            if normalize_code(a.lang, a.code) != normalize_code(b.lang, b.code):
                ctx.emit(en, "PAR003", b.line, f"блок {b.lang} отличается от RU (стр. {a.line}) не только комментариями")

    # links
    rt, et = _internal_targets(ctx, ru), _internal_targets(ctx, en)
    if rt != et:
        miss, extra = sorted(rt - et), sorted(et - rt)
        parts = []
        if miss:
            parts.append("нет в EN: " + ", ".join(miss[:5]))
        if extra:
            parts.append("лишние в EN: " + ", ".join(extra[:5]))
        ctx.emit(en, "PAR004", 1, "; ".join(parts))

    # metadata
    if ru.meta is not None and en.meta is not None:
        for key in ("id", "type", "level", "prerequisites", "edition"):
            if str(ru.meta.get(key)) != str(en.meta.get(key)):
                ctx.emit(en, "PAR005", 1, f"{key}: RU «{ru.meta.get(key)}», EN «{en.meta.get(key)}»")
        expected = body_hash(ru)
        actual = en.meta.get("source_hash")
        if not actual:
            ctx.emit(en, "PAR006", 1, "нет source_hash: перевод не отмечен как синхронизированный",
                     f"python tools/editorial/cli.py mark-translated {en.rel}")
        elif str(actual) != expected:
            snap = cfg.root / "editorial" / "snapshots" / (ru.rel + ".snapshot")
            hint = f"python tools/editorial/cli.py translation-diff {ru.rel}" if snap.exists() else \
                "снимка исходника нет — сравните версии вручную"
            ctx.emit(en, "PAR006", 1, f"RU изменился после перевода (source_hash {actual} ≠ {expected})", hint)

    # length
    pr = cfg.parity
    rw, ew = len(ru.prose_words()), len(en.prose_words())
    if rw >= pr.get("min_words", 200):
        lo, hi = pr.get("en_ru_word_ratio", [0.8, 1.8])
        ratio = ew / rw if rw else 0
        if not lo <= ratio <= hi:
            ctx.emit(en, "PAR007", 1, f"слов RU {rw}, EN {ew}, отношение {ratio:.2f} (норма {lo}–{hi})")

    # TRM003 term parity. Link labels are skipped: titles of English sources
    # («The Rust Reference: Statements») stay untranslated in both versions.
    rtext = "\n".join(_without_link_labels(b) for b in ru.prose_blocks(("para", "list", "quote", "heading", "table")))
    etext = "\n".join(_without_link_labels(b) for b in en.prose_blocks(("para", "list", "quote", "heading", "table")))
    for t in cfg.terms:
        if not t.get("parity", True):
            continue
        r_n, e_n = len(t["_ru"].findall(rtext)), len(t["_en"].findall(etext))
        if r_n and not e_n:
            ctx.emit(en, "TRM003", 1, f"в RU «{t['ru']}» ×{r_n}, в EN нет «{t['en']}»")
        elif e_n and not r_n:
            ctx.emit(ru, "TRM003", 1, f"в EN «{t['en']}» ×{e_n}, в RU нет «{t['ru']}»")


def ru_rel_for(rel: str) -> str:
    return rel[:-6] + ".md" if rel.endswith(".en.md") else rel


def en_rel_for(rel: str) -> str:
    return rel if rel.endswith(".en.md") else rel[:-3] + ".en.md"
