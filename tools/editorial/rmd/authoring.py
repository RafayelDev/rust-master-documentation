"""Helpers for authors: scaffolding new documents and tracking translations."""
from __future__ import annotations

import difflib
import re
from datetime import date
from pathlib import Path

from . import managed, markdown
from .checks_lang import body_hash, en_rel_for, ru_rel_for
from .config import Config

TEMPLATE_FOR = {"lesson": "lesson", "project": "project", "exercise": "exercise",
                "chapter": "chapter", "section": "chapter"}


def _fill(text: str, values: dict[str, str]) -> str:
    for k, v in values.items():
        text = text.replace("{{" + k + "}}", v)
    return text


def _minimal(doc_type: str, lang: str) -> str:
    sections = {
        "solution": ("Решения", "Solutions"),
        "reference": ("Источники", "Sources"),
        "guide": (None, None),
    }.get(doc_type, (None, None))
    head = ("---\nid: {{id}}\ntype: " + doc_type + "\ntitle: \"{{title}}\"\nstatus: draft\n"
            + ("edition: {{edition}}\n" if doc_type == "solution" else "")
            + "---\n\n# {{title}}\n\n<!-- hint: " + ("напишите текст" if lang == "ru" else "write the text") + " -->\n")
    sec = sections[0 if lang == "ru" else 1]
    return head + (f"\n## {sec}\n" if sec else "")


def new_document(cfg: Config, doc_id: str) -> list[Path]:
    lesson = cfg.curriculum.lessons.get(doc_id)
    if lesson is None:
        raise SystemExit(f"id «{doc_id}» нет в editorial/data/curriculum.toml — сначала добавьте его в план")
    created = []
    for lang, rel in (("ru", lesson.rel_ru), ("en", lesson.rel_en)):
        path = cfg.root / rel
        if path.exists():
            print(f"уже существует: {rel}")
            continue
        tpl_name = TEMPLATE_FOR.get(lesson.type)
        suffix = "" if lang == "ru" else ".en"
        tpl = cfg.root / "templates" / f"{tpl_name}-template{suffix}.md" if tpl_name else None
        text = tpl.read_text(encoding="utf-8") if tpl and tpl.exists() else _minimal(lesson.type, lang)
        unit = cfg.curriculum.unit_for_rel(rel)
        text = _fill(text, {
            "id": lesson.id, "title": lesson.title(lang), "level": lesson.level,
            "edition": cfg.default_edition, "type": lesson.type,
            "chapter_title": unit.title(lang) if unit else "",
            "date": date.today().isoformat(),
        })
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
        created.append(path)
    return created


def scaffold_readmes(cfg: Config) -> list[Path]:
    """Create README.md / README.en.md for every chapter and section that lacks one."""
    created = []
    units = []
    for ch in cfg.curriculum.chapters:
        units.append(ch)
        units.extend(ch.sections)
    for unit in units:
        if unit.readme_type not in ("chapter", "section"):
            continue
        made = 0
        for lang in ("ru", "en"):
            name = "README.md" if lang == "ru" else "README.en.md"
            path = cfg.root / unit.dir / name
            if path.exists():
                continue
            suffix = "" if lang == "ru" else ".en"
            tpl = (cfg.root / "templates" / f"chapter-template{suffix}.md").read_text(encoding="utf-8")
            text = _fill(tpl, {"id": unit.readme_id, "title": unit.title(lang), "type": unit.readme_type,
                               "summary": unit.summary(lang)})
            rel = f"{unit.dir}/{name}"
            text, _ = managed.sync_text(cfg, rel, text)
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text, encoding="utf-8")
            created.append(path)
            made += 1
        if made == 2:
            # Both languages come from the same curriculum entry at the same
            # moment, so the pair is in sync by construction.
            mark_translated(cfg, f"{unit.dir}/README.md")
    return created


def sync_all(cfg: Config, rels: list[str]) -> list[tuple[str, list[str]]]:
    changed = []
    for rel in rels:
        path = cfg.root / rel
        text = path.read_text(encoding="utf-8")
        new, names = managed.sync_text(cfg, rel, text)
        if names:
            path.write_text(new, encoding="utf-8")
            changed.append((rel, names))
    return changed


# ---------------------------------------------------------------- translation
def _snapshot_path(cfg: Config, ru_rel: str) -> Path:
    return cfg.root / "editorial" / "snapshots" / (ru_rel + ".snapshot")


def mark_translated(cfg: Config, rel: str) -> str:
    ru_rel, en_rel = ru_rel_for(rel), en_rel_for(rel)
    ru_path, en_path = cfg.root / ru_rel, cfg.root / en_rel
    if not ru_path.exists() or not en_path.exists():
        raise SystemExit(f"нужны оба файла: {ru_rel} и {en_rel}")
    ru = markdown.parse(ru_path, ru_rel)
    digest = body_hash(ru)
    lines = en_path.read_text(encoding="utf-8").replace("\r\n", "\n").split("\n")
    if not lines or lines[0].strip() != "---":
        raise SystemExit(f"{en_rel}: нет front matter")
    end = next((i for i in range(1, len(lines)) if lines[i].strip() == "---"), None)
    if end is None:
        raise SystemExit(f"{en_rel}: front matter не закрыт")
    for i in range(1, end):
        if re.match(r"^source_hash:", lines[i]):
            lines[i] = f'source_hash: "{digest}"'  # quoted: an all-digit hash must stay a string
            break
    else:
        lines.insert(end, f'source_hash: "{digest}"')
    en_path.write_text("\n".join(lines), encoding="utf-8")
    snap = _snapshot_path(cfg, ru_rel)
    snap.parent.mkdir(parents=True, exist_ok=True)
    snap.write_text(ru.body, encoding="utf-8")
    return digest


def translation_diff(cfg: Config, rel: str) -> str:
    ru_rel = ru_rel_for(rel)
    snap = _snapshot_path(cfg, ru_rel)
    if not snap.exists():
        raise SystemExit(f"нет снимка для {ru_rel}: перевод ещё ни разу не отмечали (mark-translated)")
    ru = markdown.parse(cfg.root / ru_rel, ru_rel)
    old = snap.read_text(encoding="utf-8").split("\n")
    new = ru.body.split("\n")
    diff = difflib.unified_diff(old, new, f"{ru_rel} (при переводе)", f"{ru_rel} (сейчас)", lineterm="")
    return "\n".join(diff) or "изменений нет"
