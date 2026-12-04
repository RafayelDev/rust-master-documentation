"""Managed blocks: tables of contents generated from curriculum.toml.

In any document:

    <!-- editorial:begin lessons -->
    ...generated, do not edit by hand...
    <!-- editorial:end lessons -->

Supported names:
  lessons        lessons (and sections) of the folder that holds the README
  chapters       all chapters with their progress (for the root README)
  track:<key>    ordered learning route from curriculum.toml [[track]]
"""
from __future__ import annotations

import os
import re
from pathlib import Path

from .config import Config, Lesson, Unit
from . import markdown

BEGIN_RE = re.compile(r"^\s*<!--\s*editorial:begin\s+(\S+)\s*-->\s*$")
END_RE = re.compile(r"^\s*<!--\s*editorial:end\s+(\S+)\s*-->\s*$")

STATUS = {
    "ru": {"draft": "черновик", "review": "на проверке", "done": "готов", None: "в плане"},
    "en": {"draft": "draft", "review": "in review", "done": "done", None: "planned"},
}
LEVEL = {
    "ru": {"beginner": "начальный", "intermediate": "средний", "advanced": "продвинутый"},
    "en": {"beginner": "beginner", "intermediate": "intermediate", "advanced": "advanced"},
}
HEAD = {
    "ru": {"n": "№", "lesson": "Урок", "level": "Уровень", "status": "Статус", "section": "Раздел",
           "chapter": "Глава", "planned": "В плане", "written": "Написано"},
    "en": {"n": "#", "lesson": "Lesson", "level": "Level", "status": "Status", "section": "Section",
           "chapter": "Chapter", "planned": "Planned", "written": "Written"},
}


def find_blocks(lines: list[str]) -> list[tuple[str, int, int]]:
    """Return (name, begin index, end index) using 0-based line indices."""
    out, open_ = [], None
    in_fence = False
    for i, line in enumerate(lines):
        if markdown.FENCE_RE.match(line):
            in_fence = not in_fence
        if in_fence:
            continue
        b = BEGIN_RE.match(line)
        if b:
            open_ = (b.group(1), i)
            continue
        e = END_RE.match(line)
        if e and open_ and e.group(1) == open_[0]:
            out.append((open_[0], open_[1], i))
            open_ = None
    return out


def _file_lang(rel_ru: str, lang: str) -> str:
    return rel_ru if lang == "ru" else rel_ru[:-3] + ".en.md"


def _status(cfg: Config, rel: str, lang: str) -> str | None:
    path = cfg.root / rel
    if not path.is_file():
        return None
    meta, _, _ = markdown.parse_front_matter(path.read_text(encoding="utf-8").split("\n"))
    return (meta or {}).get("status", "draft")


def _link(from_rel: str, to_rel: str) -> str:
    rel = os.path.relpath(to_rel, os.path.dirname(from_rel) or ".")
    return Path(rel).as_posix()


def _readme(unit_dir: str, lang: str) -> str:
    return f"{unit_dir}/README.md" if lang == "ru" else f"{unit_dir}/README.en.md"


def _lesson_rows(cfg: Config, doc_rel: str, lang: str, lessons: list[Lesson]) -> list[str]:
    h = HEAD[lang]
    rows = [f"| {h['n']} | {h['lesson']} | {h['level']} | {h['status']} |", "|---|---|---|---|"]
    for les in lessons:
        target = _file_lang(les.rel_ru, lang)
        st = _status(cfg, target, lang)
        title = les.title(lang)
        cell = f"[{title}]({_link(doc_rel, target)})" if st else title
        rows.append(f"| {les.number} | {cell} | {LEVEL[lang].get(les.level, les.level)} | {STATUS[lang][st]} |")
    return rows


def _count_written(cfg: Config, unit: Unit, lang: str) -> tuple[int, int]:
    lessons = unit.all_lessons()
    written = sum(1 for les in lessons if (cfg.root / _file_lang(les.rel_ru, lang)).is_file())
    return len(lessons), written


def render(cfg: Config, name: str, doc_rel: str, lang: str) -> list[str] | None:
    cur = cfg.curriculum
    h = HEAD[lang]
    if name == "lessons":
        unit = cur.units_by_dir.get(str(Path(doc_rel).parent.as_posix()))
        if unit is None:
            return None
        out: list[str] = []
        if unit.sections:
            out += [f"| {h['section']} | {h['planned']} | {h['written']} |", "|---|---|---|"]
            for sec in unit.sections:
                planned, written = _count_written(cfg, sec, lang)
                out.append(f"| [{sec.title(lang)}]({_link(doc_rel, _readme(sec.dir, lang))}) | {planned} | {written} |")
            if unit.lessons:
                out.append("")
        if unit.lessons:
            out += _lesson_rows(cfg, doc_rel, lang, unit.lessons)
        if not out:
            out = ["Уроков в учебном плане пока нет." if lang == "ru"
                   else "No lessons in the curriculum yet."]
        return out
    if name == "chapters":
        out = [f"| {h['chapter']} | {h['planned']} | {h['written']} |", "|---|---|---|"]
        for ch in cur.chapters:
            planned, written = _count_written(cfg, ch, lang)
            out.append(f"| [{ch.key}. {ch.title(lang)}]({_link(doc_rel, _readme(ch.dir, lang))}) | {planned} | {written} |")
        return out
    if name.startswith("track:"):
        key = name.split(":", 1)[1]
        track = next((t for t in cur.tracks if t.key == key), None)
        if track is None:
            return None
        out = []
        for n, item in enumerate(track.items, start=1):
            kind, _, ref = item.partition(":")
            if kind in ("chapter", "section"):
                unit = next((u for u in cur.units_by_dir.values()
                             if u.key == ref), None)
                if unit is None:
                    out.append(f"{n}. ??? {item}")
                    continue
                out.append(f"{n}. [{unit.title(lang)}]({_link(doc_rel, _readme(unit.dir, lang))})")
            elif kind == "lesson":
                les = cur.lessons.get(ref)
                if les is None:
                    out.append(f"{n}. ??? {item}")
                    continue
                target = _file_lang(les.rel_ru, lang)
                if (cfg.root / target).is_file():
                    out.append(f"{n}. [{les.title(lang)}]({_link(doc_rel, target)})")
                else:
                    suffix = " (в плане)" if lang == "ru" else " (planned)"
                    out.append(f"{n}. {les.title(lang)}{suffix}")
            else:
                out.append(f"{n}. ??? {item}")
        return out
    return None


def sync_text(cfg: Config, rel: str, text: str) -> tuple[str, list[str]]:
    """Return updated text and the names of blocks that changed."""
    lines = text.replace("\r\n", "\n").split("\n")
    lang = "en" if rel.endswith(".en.md") else "ru"
    changed = []
    for name, b, e in reversed(find_blocks(lines)):
        new = render(cfg, name, rel, lang)
        if new is None:
            continue
        if lines[b + 1:e] != new:
            lines[b + 1:e] = new
            changed.append(name)
    return "\n".join(lines), changed
