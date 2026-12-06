"""Style checks (STY*). All numbers are heuristics; see editorial.toml [style]."""
from __future__ import annotations

import re
import statistics
from collections import Counter, defaultdict

from .context import Context
from .markdown import Document, split_sentences, words

LETTER_RUN_RE = re.compile(r"[^\W\d_]+")
LATIN_RE = re.compile(r"[A-Za-z]")
CYR_RE = re.compile(r"[А-Яа-яЁё]")
PERF_RE = {
    "ru": re.compile(r"\d+([.,]\d+)?\s*(раз[а]?|x|×)\s+(быстрее|медленнее)|быстрее,?\s+чем\s+(на\s+)?(C\b|C\+\+|Python|Go\b|Java)", re.I),
    "en": re.compile(r"\d+(\.\d+)?\s*(x|×|times)\s+(faster|slower)|faster than (C\b|C\+\+|Python|Go\b|Java)", re.I),
}
PROPER = {"Rust", "Cargo", "WebAssembly", "Wasm", "GitHub", "Clippy", "Tokio", "Linux", "Windows",
          "macOS", "Python", "Java", "JavaScript", "TypeScript", "Go", "C", "C++", "LLVM", "Miri",
          "Serde", "Rayon", "Bevy", "Axum", "API", "CLI", "HTTP", "FFI", "SIMD", "I/O", "UTF-8"}


def _per_1k(count: int, total: int) -> float:
    return 1000.0 * count / total if total else 0.0


def check_style(ctx: Context, doc: Document) -> None:
    cfg = ctx.cfg
    st = cfg.style
    lang = doc.lang
    prose = doc.prose_blocks()
    all_text_blocks = doc.prose_blocks(("para", "list", "quote", "heading", "table"))
    total_words = sum(len(words(b.text)) for b in prose)
    min_words = st.get("min_words_for_rates", 200)
    question_sections = set(cfg.meta_schema.get("question_sections", []))

    # STY001 phrases
    for p in cfg.phrases:
        if p.get("lang", "any") not in (lang, "any"):
            continue
        for b in all_text_blocks:
            for m in p["_re"].finditer(b.text):
                ctx.emit(doc, "STY001", b.line_at(m.start()),
                         f"«{m.group(0)}»: {p['reason']}", p.get("suggest", ""),
                         severity=p.get("severity"))

    # STY002 / STY009 / STY010 densities
    joined = "\n".join(b.text for b in prose)
    rule_for = {"intensifiers": "STY002", "hedges": "STY009", "bureaucratese": "STY010"}
    for name, d in cfg.densities.items():
        regs = d.get(f"_re_{lang}", [])
        if not regs or total_words < min_words:
            continue
        hits = Counter()
        for r in regs:
            for m in r.finditer(joined):
                hits[m.group(0).lower()] += 1
        n = sum(hits.values())
        rate = _per_1k(n, total_words)
        if rate > d.get("max_per_1k", 8):
            top = ", ".join(f"«{w}» ×{c}" for w, c in hits.most_common(5))
            ctx.emit(doc, rule_for.get(name, "STY002"), 1,
                     f"{d.get('label', name)}: {rate:.1f} на 1000 слов (порог {d.get('max_per_1k')}): {top}",
                     d.get("suggest", ""))

    # sentences from paragraphs and quotes
    sentences: list[tuple[int, str, str]] = []      # (line, sentence, section)
    para_sentence_groups: list[list[tuple[int, str]]] = []
    max_len = st.get("max_sentence_words", {}).get(lang, 35)
    for b in doc.prose_blocks(("para", "quote")):
        group = []
        for off, s in split_sentences(b.text):
            line = b.line_at(off)
            sentences.append((line, s, b.section))
            group.append((line, s))
            n = len(words(s))
            if n > max_len:
                ctx.emit(doc, "STY003", line, f"{n} слов (порог {max_len}): «{s[:70]}…»")
        para_sentence_groups.append(group)
        nwords = len(words(b.text))
        if b.kind == "para" and nwords > st.get("max_paragraph_words", 150):
            ctx.emit(doc, "STY004", b.line, f"абзац из {nwords} слов")

    # STY007 uniformity
    lens = [len(words(s)) for _, s, _ in sentences if words(s)]
    if len(lens) >= st.get("uniformity_min_sentences", 20):
        mean = statistics.mean(lens)
        cv = statistics.pstdev(lens) / mean if mean else 0
        if cv < st.get("uniformity_min_cv", 0.35):
            ctx.emit(doc, "STY007", 1,
                     f"разброс длины предложений CV={cv:.2f} (порог {st.get('uniformity_min_cv')}), "
                     f"средняя длина {mean:.1f} слов, предложений {len(lens)}")

    # STY008 parallel openers
    for group in para_sentence_groups:
        run, prev = 1, None
        for line, s in group:
            w = words(s)
            first = w[0].lower() if w else ""
            if first == "0":
                # Inline code is replaced by "0" in prose text; sentences that
                # open with different identifiers (`insert`, `get`) are not monotone.
                first = ""
            if first and first == prev:
                run += 1
                if run == 3:
                    ctx.emit(doc, "STY008", line, f"три предложения подряд начинаются с «{first}»")
            else:
                run = 1
            prev = first

    # STY005 repeated n-grams, STY006 duplicate sentences
    n = st.get("repeated_ngram_size", 5)
    min_count = st.get("repeated_ngram_min_count", 3)
    grams: dict[tuple, list[tuple[int, int, int]]] = defaultdict(list)
    for bi, b in enumerate(prose):
        toks = [w.lower() for w in words(b.text)]
        offsets = [m.start() for m in re.finditer(r"[A-Za-zА-Яа-яЁё0-9]+(?:['’\-][A-Za-zА-Яа-яЁё0-9]+)*", b.text)]
        for i in range(len(toks) - n + 1):
            g = tuple(toks[i:i + n])
            if sum(1 for t in g if t == "0") >= 2:
                continue
            grams[g].append((bi, i, b.line_at(offsets[i]) if i < len(offsets) else b.line))
    covered: set[tuple[int, int]] = set()
    for g, occ in sorted(grams.items(), key=lambda kv: -len(kv[1])):
        if len(occ) < min_count:
            continue
        if all((bi, i) in covered for bi, i, _ in occ):
            continue
        for bi, i, _ in occ:
            for k in range(i, i + n):
                covered.add((bi, k))
        ctx.emit(doc, "STY005", occ[0][2], f"«{' '.join(g)}» встречается {len(occ)} раз")
    seen: dict[str, int] = {}
    min_dup = st.get("duplicate_sentence_min_words", 6)
    for line, s, _ in sentences:
        key = " ".join(w.lower() for w in words(s))
        if len(key.split()) < min_dup:
            continue
        if key in seen:
            ctx.emit(doc, "STY006", line, f"повтор предложения со строки {seen[key]}: «{s[:60]}…»")
        else:
            seen[key] = line

    # STY011 typography
    for b in doc.prose_blocks(("para", "list", "quote", "heading")):
        if lang == "ru":
            for m in re.finditer(r"(?<=\S) (-|--) (?=\S)", b.text):
                ctx.emit(doc, "STY011", b.line_at(m.start()), f"«{m.group(1)}» между словами", "Используйте тире: « — »")
            if '"' in b.text:
                ctx.emit(doc, "STY011", b.line_at(b.text.index('"')), "прямые кавычки в русском тексте",
                         "Используйте «ёлочки»; внутри — „лапки“")
        else:
            if "«" in b.text or "»" in b.text:
                ctx.emit(doc, "STY011", b.line, "«ёлочки» в английском тексте", 'Используйте "..."')
            for m in re.finditer(r"(?<=\w) -- (?=\w)|(?<=\w)--(?=\w)", b.text):
                ctx.emit(doc, "STY011", b.line_at(m.start()), "«--» вместо тире", "Используйте «—» или перестройте фразу")

    # STY012 em dash density (EN)
    if lang == "en" and total_words >= 300:
        dashes = sum(b.text.count("—") for b in prose)
        rate = _per_1k(dashes, total_words)
        if rate > st.get("max_em_dash_per_1k_en", 6):
            ctx.emit(doc, "STY012", 1, f"{dashes} тире на {total_words} слов ({rate:.1f} на 1000)")

    # STY013 bold density
    bold = sum(b.bold for b in prose)
    if total_words >= min_words and _per_1k(bold, total_words) > st.get("max_bold_per_1k", 8):
        ctx.emit(doc, "STY013", 1, f"{bold} выделений полужирным на {total_words} слов")

    # STY014 exclamation marks
    for b in doc.prose_blocks(("para", "list", "quote")):
        for m in re.finditer(r"!(?!=)", b.text):
            ctx.emit(doc, "STY014", b.line_at(m.start()), "восклицательный знак")

    # STY015 mixed scripts
    for b in all_text_blocks:
        for m in LETTER_RUN_RE.finditer(b.text):
            w = m.group(0)
            if LATIN_RE.search(w) and CYR_RE.search(w):
                ctx.emit(doc, "STY015", b.line_at(m.start()), f"«{w}»: латиница и кириллица в одном слове")

    # STY016 performance claims without a source
    for b in doc.prose_blocks(("para", "list", "quote")):
        m = PERF_RE[lang].search(b.text)
        if m and not b.links:
            ctx.emit(doc, "STY016", b.line_at(m.start()), f"«{m.group(0)}» без ссылки на измерение")

    # STY017 rhetorical questions
    q_lines = [(ln, s) for ln, s, sec in sentences if s.rstrip("»\")").endswith("?") and sec not in question_sections]
    if total_words >= min_words and len(q_lines) >= 3 and _per_1k(len(q_lines), total_words) > st.get("max_questions_per_1k", 4):
        ctx.emit(doc, "STY017", q_lines[0][0], f"{len(q_lines)} вопросов в тексте вне упражнений")

    # STY018 Title Case headings (EN)
    if lang == "en":
        for h in doc.headings:
            if h.level < 2:
                continue
            ws = re.findall(r"[A-Za-z][A-Za-z'-]*", re.sub(r"`[^`]*`", "", h.text))[1:]
            cand = [w for w in ws if len(w) >= 4 and w not in PROPER]
            caps = [w for w in cand if w[0].isupper()]
            if len(cand) >= 2 and len(caps) / len(cand) >= 0.75:
                ctx.emit(doc, "STY018", h.line, f"«{h.plain}»")

    # STY019 list-heavy lessons
    if doc.doc_type == "lesson" and total_words >= 300:
        list_words = sum(len(words(b.text)) for b in prose if b.kind == "list")
        ratio = list_words / total_words
        if ratio > st.get("list_heavy_ratio", 0.6):
            ctx.emit(doc, "STY019", 1, f"{ratio:.0%} текста урока — пункты списков")


def text_stats(doc: Document) -> dict:
    """Numbers for `cli.py stats`."""
    prose = doc.prose_blocks()
    total = sum(len(words(b.text)) for b in prose)
    lens = []
    for b in doc.prose_blocks(("para", "quote")):
        lens += [len(words(s)) for _, s in split_sentences(b.text) if words(s)]
    paras = [len(words(b.text)) for b in prose if b.kind == "para"]
    out = {"words": total, "sentences": len(lens), "paragraphs": len(paras),
           "code_blocks": len(doc.code_blocks),
           "reading_minutes": round(total / (180 if doc.lang == "ru" else 220), 1)}
    if lens:
        mean = statistics.mean(lens)
        out.update({"sentence_mean": round(mean, 1), "sentence_max": max(lens),
                    "sentence_cv": round(statistics.pstdev(lens) / mean, 2) if mean else 0})
    if paras:
        out["paragraph_mean"] = round(statistics.mean(paras), 1)
    return out
