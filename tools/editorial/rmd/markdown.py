"""A small Markdown reader tailored to the checks.

It is not a full CommonMark parser. It understands what the documentation
uses: YAML-like front matter, ATX headings, fenced code, lists, quotes,
tables, inline links and HTML comments. Reference-style links and setext
headings are not supported (the style guide forbids them).
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path

FENCE_RE = re.compile(r"^(?P<indent>\s*)(?P<fence>`{3,}|~{3,})(?P<info>[^`]*)$")
# CommonMark: a closing run of "#" counts only after whitespace, so "C#" keeps its "#".
HEADING_RE = re.compile(r"^(#{1,6})\s+(.*?)(?:\s+#+)?\s*$")
LIST_RE = re.compile(r"^(\s*)(?:[-*+]|\d+[.)])\s+")
QUOTE_RE = re.compile(r"^\s*>\s?")
LINK_RE = re.compile(r"(!?)\[([^\]]*)\]\(\s*<?([^)\s>]*)>?(?:\s+\"[^\"]*\")?\s*\)")
INLINE_CODE_RE = re.compile(r"(`+)(.+?)\1")
BOLD_RE = re.compile(r"\*\*[^*\n]+?\*\*|__[^_\n]+?__")
DIRECTIVE_RE = re.compile(r"^\s*editorial:\s*(\S+)\s*(.*?)\s*$", re.S)
WORD_RE = re.compile(r"[A-Za-zА-Яа-яЁё0-9]+(?:['’\-][A-Za-zА-Яа-яЁё0-9]+)*")


# --------------------------------------------------------------------- data
@dataclass
class Heading:
    level: int
    text: str       # raw heading text
    plain: str      # without inline markup
    line: int
    slug: str


@dataclass
class CodeBlock:
    lang: str
    attrs: list[str]
    code: str
    line: int       # line of the opening fence
    end_line: int


@dataclass
class Link:
    image: bool
    text: str
    target: str
    line: int


@dataclass
class Block:
    kind: str                       # para | list | quote | table | heading
    section: str                    # text of the enclosing H2 ('' before the first H2)
    parts: list[tuple[int, str]] = field(default_factory=list)   # (line, cleaned text)
    bold: int = 0
    links: list[Link] = field(default_factory=list)
    generated: bool = False         # inside <!-- editorial:begin/end -->, written by `sync`

    @property
    def text(self) -> str:
        return " ".join(p for _, p in self.parts)

    @property
    def line(self) -> int:
        return self.parts[0][0] if self.parts else 0

    def line_at(self, offset: int) -> int:
        pos = 0
        for line, part in self.parts:
            pos += len(part) + 1
            if offset < pos:
                return line
        return self.parts[-1][0] if self.parts else 0


@dataclass
class Comment:
    text: str
    line: int
    end_line: int


@dataclass
class Document:
    path: Path
    rel: str
    lang: str
    raw: str
    lines: list[str]
    meta: dict | None
    meta_error: str | None
    body_start: int                 # 1-based line number where the body begins
    headings: list[Heading] = field(default_factory=list)
    code_blocks: list[CodeBlock] = field(default_factory=list)
    links: list[Link] = field(default_factory=list)
    blocks: list[Block] = field(default_factory=list)
    comments: list[Comment] = field(default_factory=list)
    disabled_file: set[str] = field(default_factory=set)
    disabled_ranges: list[tuple[int, int, set[str]]] = field(default_factory=list)
    unclosed_fence: int | None = None

    # ---- helpers ---------------------------------------------------------
    @property
    def doc_type(self) -> str | None:
        return (self.meta or {}).get("type")

    @property
    def status(self) -> str:
        return str((self.meta or {}).get("status", "draft"))

    @property
    def body(self) -> str:
        return "\n".join(self.lines[self.body_start - 1:])

    def is_disabled(self, rule: str, line: int) -> bool:
        if rule in self.disabled_file or "all" in self.disabled_file:
            return True
        for start, end, rules in self.disabled_ranges:
            if start <= line <= end and (rule in rules or "all" in rules):
                return True
        return False

    def prose_blocks(self, kinds=("para", "list", "quote"), generated=False) -> list[Block]:
        """Blocks of the given kinds. Text that `sync` generates from the
        curriculum is skipped unless generated=True: it is not the author's
        prose, so style, term and parity rules do not apply to it."""
        return [b for b in self.blocks if b.kind in kinds and (generated or not b.generated)]

    def prose_words(self, kinds=("para", "list", "quote")) -> list[str]:
        out: list[str] = []
        for b in self.prose_blocks(kinds):
            out.extend(WORD_RE.findall(b.text))
        return out

    def anchors(self) -> set[str]:
        return {h.slug for h in self.headings}

    def directives(self, name: str) -> list[tuple[Comment, str]]:
        out = []
        for c in self.comments:
            m = DIRECTIVE_RE.match(c.text)
            if m and m.group(1) == name:
                out.append((c, m.group(2)))
        return out


# ------------------------------------------------------------ front matter
def _split_list(inner: str) -> list[str]:
    items, buf, quote = [], [], None
    for ch in inner:
        if quote:
            buf.append(ch)
            if ch == quote:
                quote = None
        elif ch in "\"'":
            quote = ch
            buf.append(ch)
        elif ch == ",":
            items.append("".join(buf))
            buf = []
        else:
            buf.append(ch)
    if "".join(buf).strip():
        items.append("".join(buf))
    return items


def parse_scalar(value: str):
    v = value.strip()
    if not v:
        return ""
    if len(v) >= 2 and v[0] in "\"'" and v[-1] == v[0]:
        return v[1:-1]
    if v.startswith("["):
        if not v.endswith("]"):
            raise ValueError(f"незакрытый список: {v}")
        inner = v[1:-1].strip()
        return [parse_scalar(x) for x in _split_list(inner)] if inner else []
    if v in ("true", "false"):
        return v == "true"
    if re.fullmatch(r"-?\d+", v):
        return int(v)
    return v


def parse_front_matter(lines: list[str]) -> tuple[dict | None, str | None, int]:
    """Return (meta, error, index of the first body line, 0-based)."""
    if not lines or lines[0].strip() != "---":
        return None, None, 0
    for i in range(1, len(lines)):
        if lines[i].strip() == "---":
            meta: dict = {}
            for n, line in enumerate(lines[1:i], start=2):
                if not line.strip() or line.lstrip().startswith("#"):
                    continue
                m = re.match(r"^([A-Za-z_][\w-]*):(.*)$", line)
                if not m:
                    return None, f"строка {n}: ожидалось «ключ: значение»", i + 1
                try:
                    meta[m.group(1)] = parse_scalar(m.group(2))
                except ValueError as exc:
                    return None, f"строка {n}: {exc}", i + 1
            return meta, None, i + 1
    return None, "front matter не закрыт строкой ---", 0


# ------------------------------------------------------------ inline text
def strip_inline_markup(s: str) -> str:
    """Text as a reader sees it, for headings and slugs."""
    spans: list[str] = []

    def keep(m):
        spans.append(m.group(2).strip())
        return f"\u0003{len(spans) - 1}\u0003"

    s = INLINE_CODE_RE.sub(keep, s)        # code may contain <T>, which is not HTML
    s = LINK_RE.sub(lambda m: m.group(2), s)
    s = re.sub(r"<[^>]+>", "", s)
    s = re.sub("\u0003(\\d+)\u0003", lambda m: spans[int(m.group(1))], s)
    s = s.replace("**", "").replace("__", "")
    s = re.sub(r"(?<![\w])[*_]|[*_](?![\w])", "", s)
    return s.strip()


def slugify(text: str, seen: dict[str, int]) -> str:
    """Approximation of GitHub's heading anchors (works for Cyrillic)."""
    s = strip_inline_markup(text).lower()
    s = re.sub(r"[^\w\- ]", "", s)
    s = s.replace(" ", "-")
    if s in seen:
        seen[s] += 1
        return f"{s}-{seen[s]}"
    seen[s] = 0
    return s


def clean_prose(s: str) -> tuple[str, int, list[tuple[bool, str, str]]]:
    """Return (cleaned text, number of bold spans, links found).

    Inline code becomes the token `0`, so it counts as a word but never
    matches a phrase or a term. URLs and HTML are removed.
    """
    s = s.replace("\\*", "\u0001").replace("\\_", "\u0002")
    code_free = INLINE_CODE_RE.sub("0", s)
    links = [(m.group(1) == "!", m.group(2), m.group(3)) for m in LINK_RE.finditer(code_free)]
    bold = len(BOLD_RE.findall(code_free))
    t = LINK_RE.sub(lambda m: m.group(2), code_free)
    t = re.sub(r"<https?://[^>]+>", "", t)
    t = re.sub(r"https?://\S+", "", t)
    t = re.sub(r"<[^>]+>", "", t)
    t = t.replace("**", "").replace("__", "")
    t = re.sub(r"(?<![\w])[*_]+|[*_]+(?![\w])", "", t)
    t = t.replace("\u0001", "*").replace("\u0002", "_")
    return t.strip(), bold, links


# ------------------------------------------------------------------ parser
def parse(path: Path, rel: str, text: str | None = None) -> Document:
    raw = text if text is not None else path.read_text(encoding="utf-8")
    raw = raw.replace("\r\n", "\n")
    lines = raw.split("\n")
    meta, meta_error, body_idx = parse_front_matter(lines)
    lang = "en" if rel.endswith(".en.md") else "ru"
    doc = Document(path, rel, lang, raw, lines, meta, meta_error, body_idx + 1)

    slugs: dict[str, int] = {}
    section = ""
    block: Block | None = None
    fence: tuple[str, int, str, int, list[str]] | None = None   # char, len, info, line, buf
    comment: tuple[int, list[str]] | None = None

    def flush():
        nonlocal block
        if block is not None and block.parts:
            doc.blocks.append(block)
        block = None

    def add_text(kind: str, lineno: int, text: str, new_block: bool):
        nonlocal block
        cleaned, bold, links = clean_prose(text)
        link_objs = [Link(img, t, tgt, lineno) for img, t, tgt in links]
        doc.links.extend(link_objs)
        if new_block or block is None or block.kind != kind:
            flush()
            block = Block(kind, section)
        if cleaned:
            block.parts.append((lineno, cleaned))
        block.bold += bold
        block.links.extend(link_objs)

    for idx in range(body_idx, len(lines)):
        lineno = idx + 1
        line = lines[idx]

        # ---- inside a fenced code block
        if fence is not None:
            ch, ln, info, start, buf = fence
            stripped = line.strip()
            if stripped and set(stripped) == {ch} and len(stripped) >= ln:
                tokens = [t for t in re.split(r"[,\s]+", info.strip()) if t]
                lang_tag = tokens[0].lower() if tokens else ""
                doc.code_blocks.append(CodeBlock(lang_tag, tokens[1:], "\n".join(buf), start, lineno))
                fence = None
            else:
                buf.append(line)
            continue

        # ---- inside a multi-line HTML comment
        if comment is not None:
            start, buf = comment
            if "-->" in line:
                before, after = line.split("-->", 1)
                buf.append(before)
                doc.comments.append(Comment("\n".join(buf), start, lineno))
                comment = None
                line = after
                if not line.strip():
                    continue
            else:
                buf.append(line)
                continue

        # ---- single-line comments (possibly several) and comment openings
        while "<!--" in line:
            before, rest = line.split("<!--", 1)
            if "-->" in rest:
                body, after = rest.split("-->", 1)
                doc.comments.append(Comment(body, lineno, lineno))
                line = before + after
            else:
                comment = (lineno, [rest])
                line = before
                break
        if comment is not None and not line.strip():
            continue

        m = FENCE_RE.match(line)
        if m:
            flush()
            fence = (m.group("fence")[0], len(m.group("fence")), m.group("info"), lineno, [])
            continue

        if not line.strip():
            flush()
            continue

        h = HEADING_RE.match(line)
        if h:
            flush()
            level, text = len(h.group(1)), h.group(2)
            plain = strip_inline_markup(text)
            doc.headings.append(Heading(level, text, plain, lineno, slugify(text, slugs)))
            if level <= 2:
                section = plain if level == 2 else ""
            add_text("heading", lineno, text, True)
            flush()
            continue

        if line.lstrip().startswith("|"):
            add_text("table", lineno, line.strip().strip("|"), block is None or block.kind != "table")
            continue

        if QUOTE_RE.match(line):
            add_text("quote", lineno, QUOTE_RE.sub("", line), block is None or block.kind != "quote")
            continue

        lm = LIST_RE.match(line)
        if lm:
            add_text("list", lineno, line[lm.end():], True)
            continue

        # continuation of a list item or a paragraph
        if block is not None and block.kind in ("list", "para", "quote"):
            add_text(block.kind, lineno, line, False)
        else:
            add_text("para", lineno, line, True)

    flush()
    if fence is not None:
        doc.unclosed_fence = fence[3]
    if comment is not None:
        doc.comments.append(Comment("\n".join(comment[1]), comment[0], len(lines)))

    _apply_directives(doc)
    _mark_generated(doc)
    return doc


_MANAGED_BEGIN = re.compile(r"^\s*<!--\s*editorial:begin\s+\S+\s*-->\s*$")
_MANAGED_END = re.compile(r"^\s*<!--\s*editorial:end\s+\S+\s*-->\s*$")


def _mark_generated(doc: Document) -> None:
    ranges, start, in_fence = [], None, False
    for i, line in enumerate(doc.lines, start=1):
        if FENCE_RE.match(line):
            in_fence = not in_fence
        if in_fence:
            continue
        if _MANAGED_BEGIN.match(line):
            start = i
        elif _MANAGED_END.match(line) and start is not None:
            ranges.append((start, i))
            start = None
    for b in doc.blocks:
        if any(a < b.line < z for a, z in ranges):
            b.generated = True


def _apply_directives(doc: Document) -> None:
    meta_disable = (doc.meta or {}).get("editorial_disable", [])
    if isinstance(meta_disable, str):
        meta_disable = [meta_disable]
    doc.disabled_file.update(meta_disable)
    for c, args in doc.directives("disable-file"):
        doc.disabled_file.update(args.split())
    for c, args in doc.directives("disable-next-line"):
        rules = set(args.split()) or {"all"}
        # the next non-empty line and the rest of its block (until a blank line)
        i = c.end_line  # 0-based index of the following line
        while i < len(doc.lines) and not doc.lines[i].strip():
            i += 1
        start = i + 1
        end = start
        in_fence = FENCE_RE.match(doc.lines[i]) if i < len(doc.lines) else None
        j = i + 1
        while j < len(doc.lines):
            if in_fence:
                if doc.lines[j].strip().startswith(in_fence.group("fence")[:3]):
                    end = j + 1
                    break
            elif not doc.lines[j].strip():
                break
            end = j + 1
            j += 1
        doc.disabled_ranges.append((start, end, rules))


def split_sentences(text: str) -> list[tuple[int, str]]:
    """Split into sentences; return (offset, sentence) pairs."""
    protected = text
    for abbr in ("т. е.", "т. д.", "т. п.", "т. к.", "т.е.", "т.д.", "т.п.", "e.g.", "i.e.",
                 "etc.", "vs.", "см.", "напр.", "др.", "рис.", "англ.", "стр.", "Mr.", "Dr."):
        protected = protected.replace(abbr, abbr.replace(".", "\u0000"))
    out, start = [], 0
    for m in re.finditer(r"[.!?…]+[»\")\]]*\s+", protected):
        nxt = protected[m.end():m.end() + 2]
        if nxt and re.match(r"[«\"(\[]?[A-ZА-ЯЁ0-9]", nxt):
            out.append((start, text[start:m.end()].strip()))
            start = m.end()
    if text[start:].strip():
        out.append((start, text[start:].strip()))
    return out


def words(text: str) -> list[str]:
    return WORD_RE.findall(text)
