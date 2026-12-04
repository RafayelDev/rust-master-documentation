"""Loading editorial.toml and the data files in editorial/data/."""
from __future__ import annotations

import fnmatch
import re
import tomllib
from dataclasses import dataclass, field
from pathlib import Path


CONFIG_NAME = "editorial.toml"


def find_root(start: Path | None = None) -> Path:
    """Walk up from `start` until a directory containing editorial.toml is found."""
    here = (start or Path.cwd()).resolve()
    if here.is_file():
        here = here.parent
    for candidate in [here, *here.parents]:
        if (candidate / CONFIG_NAME).is_file():
            return candidate
    # Fall back to the repository this script lives in.
    return Path(__file__).resolve().parents[3]


def _match_any(rel: str, patterns: list[str]) -> bool:
    return any(fnmatch.fnmatchcase(rel, p) for p in patterns)


@dataclass
class Lesson:
    id: str
    title_ru: str
    title_en: str
    level: str
    type: str
    chapter_key: str
    chapter_dir: str
    section_dir: str | None
    number: int

    @property
    def folder(self) -> str:
        return self.chapter_dir + (f"/{self.section_dir}" if self.section_dir else "")

    @property
    def rel_ru(self) -> str:
        return f"{self.folder}/{self.number:02d}-{self.id}.md"

    @property
    def rel_en(self) -> str:
        return self.rel_ru[:-3] + ".en.md"

    def title(self, lang: str) -> str:
        return self.title_ru if lang == "ru" else self.title_en


@dataclass
class Unit:
    """A chapter or a section of a chapter: a folder with README.md."""
    key: str
    dir: str            # path relative to root, e.g. "04-OWNERSHIP-SYSTEM" or "16-SPECIALIZATIONS/backend"
    title_ru: str
    title_en: str
    summary_ru: str
    summary_en: str
    readme_type: str
    lessons: list[Lesson] = field(default_factory=list)
    sections: list["Unit"] = field(default_factory=list)

    @property
    def readme_id(self) -> str:
        return self.dir.lower()

    def title(self, lang: str) -> str:
        return self.title_ru if lang == "ru" else self.title_en

    def summary(self, lang: str) -> str:
        return self.summary_ru if lang == "ru" else self.summary_en

    def all_lessons(self) -> list[Lesson]:
        out = list(self.lessons)
        for s in self.sections:
            out.extend(s.all_lessons())
        return out


@dataclass
class Track:
    key: str
    title_ru: str
    title_en: str
    goal_ru: str
    goal_en: str
    items: list[str]


@dataclass
class Curriculum:
    chapters: list[Unit]
    tracks: list[Track]
    lessons: dict[str, Lesson]
    units_by_dir: dict[str, Unit]

    def unit_for_rel(self, rel: str) -> Unit | None:
        """The deepest chapter/section folder that contains `rel`."""
        parts = rel.split("/")
        for depth in range(len(parts) - 1, 0, -1):
            unit = self.units_by_dir.get("/".join(parts[:depth]))
            if unit:
                return unit
        return None


def _load_curriculum(path: Path) -> Curriculum:
    data = tomllib.loads(path.read_text(encoding="utf-8"))
    chapters: list[Unit] = []
    lessons: dict[str, Lesson] = {}
    units: dict[str, Unit] = {}

    def build_lessons(unit: Unit, raw: list, default_type: str, chapter_key: str, chapter_dir: str, section: str | None):
        for n, item in enumerate(raw, start=1):
            if len(item) not in (4, 5):
                raise ValueError(f"{unit.dir}: запись урока должна иметь 4–5 полей: {item!r}")
            lid, tru, ten, level = item[:4]
            ltype = item[4] if len(item) == 5 else default_type
            if lid in lessons:
                raise ValueError(f"curriculum.toml: id «{lid}» встречается дважды")
            lesson = Lesson(lid, tru, ten, level, ltype, chapter_key, chapter_dir, section, n)
            lessons[lid] = lesson
            unit.lessons.append(lesson)

    for ch in data.get("chapter", []):
        unit = Unit(
            key=ch["key"], dir=ch["dir"], title_ru=ch["title_ru"], title_en=ch["title_en"],
            summary_ru=ch.get("summary_ru", ""), summary_en=ch.get("summary_en", ""),
            readme_type=ch.get("readme_type", "chapter"),
        )
        build_lessons(unit, ch.get("lessons", []), ch.get("type", "lesson"), unit.key, unit.dir, None)
        for sec in ch.get("section", []):
            sunit = Unit(
                key=f"{unit.key}/{sec['dir']}", dir=f"{unit.dir}/{sec['dir']}",
                title_ru=sec["title_ru"], title_en=sec["title_en"],
                summary_ru=sec.get("summary_ru", ""), summary_en=sec.get("summary_en", ""),
                readme_type=sec.get("readme_type", "section"),
            )
            build_lessons(sunit, sec.get("lessons", []), sec.get("type", "lesson"), unit.key, unit.dir, sec["dir"])
            unit.sections.append(sunit)
            units[sunit.dir] = sunit
        chapters.append(unit)
        units[unit.dir] = unit

    tracks = [
        Track(t["key"], t["title_ru"], t["title_en"], t.get("goal_ru", ""), t.get("goal_en", ""), t["items"])
        for t in data.get("track", [])
    ]
    return Curriculum(chapters, tracks, lessons, units)


@dataclass
class Config:
    root: Path
    raw: dict
    phrases: list[dict]
    densities: dict
    terms: list[dict]
    names: list[dict]
    curriculum: Curriculum

    # ---- paths -------------------------------------------------------
    def rel(self, path: Path) -> str:
        return path.resolve().relative_to(self.root).as_posix()

    def is_excluded(self, rel: str) -> bool:
        return _match_any(rel, self.raw["paths"].get("exclude", []))

    def is_generated(self, rel: str) -> bool:
        return _match_any(rel, self.raw["paths"].get("generated", []))

    def is_meta(self, rel: str) -> bool:
        return _match_any(rel, self.raw["paths"].get("meta", []))

    def is_parity_exempt(self, rel: str) -> bool:
        return _match_any(rel, self.raw["paths"].get("parity_exempt", []))

    # ---- settings ----------------------------------------------------
    @property
    def style(self) -> dict:
        return self.raw.get("style", {})

    @property
    def parity(self) -> dict:
        return self.raw.get("parity", {})

    @property
    def code(self) -> dict:
        return self.raw.get("code", {})

    @property
    def meta_schema(self) -> dict:
        return self.raw.get("metadata", {})

    def sections_for(self, doc_type: str, lang: str) -> list[str]:
        return self.raw.get("sections", {}).get(doc_type, {}).get(lang, [])

    def severity_override(self, rule: str) -> str | None:
        return self.raw.get("severity", {}).get(rule)

    @property
    def default_edition(self) -> str:
        return str(self.raw.get("project", {}).get("default_edition", "2021"))


def load(root: Path | None = None) -> Config:
    root = find_root(root)
    raw = tomllib.loads((root / CONFIG_NAME).read_text(encoding="utf-8"))
    data_dir = root / "editorial" / "data"
    style = tomllib.loads((data_dir / "style-rules.toml").read_text(encoding="utf-8"))
    terms = tomllib.loads((data_dir / "terms.toml").read_text(encoding="utf-8"))
    curriculum = _load_curriculum(data_dir / "curriculum.toml")

    phrases = style.get("phrase", [])
    for p in phrases:
        flags = re.IGNORECASE if not p.get("case_sensitive") else 0
        p["_re"] = re.compile(p["pattern"], flags)
    densities = style.get("density", {})
    for d in densities.values():
        for lang in ("ru", "en"):
            d[f"_re_{lang}"] = [re.compile(x, re.IGNORECASE) for x in d.get(lang, [])]

    term_list = terms.get("term", [])
    for t in term_list:
        t["_ru"] = re.compile(t["ru_match"], re.IGNORECASE)
        t["_en"] = re.compile(t["en_match"], re.IGNORECASE)
        t["_forbidden_ru"] = [re.compile(x, re.IGNORECASE) for x in t.get("forbidden_ru", [])]
        t["_forbidden_en"] = [re.compile(x, re.IGNORECASE) for x in t.get("forbidden_en", [])]
    names = terms.get("name", [])
    for n in names:
        n["_wrong"] = [re.compile(x) for x in n.get("wrong", [])]

    return Config(root, raw, phrases, densities, term_list, names, curriculum)
