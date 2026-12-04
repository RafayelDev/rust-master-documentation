"""Shared state for one checking run."""
from __future__ import annotations

from pathlib import Path

from . import markdown
from .config import Config
from .rules import RULES, Finding


class Context:
    def __init__(self, cfg: Config):
        self.cfg = cfg
        self.findings: list[Finding] = []
        self._docs: dict[str, markdown.Document] = {}
        self.stats: dict = {}

    # ---- documents -------------------------------------------------------
    def doc(self, rel: str) -> markdown.Document | None:
        if rel not in self._docs:
            path = self.cfg.root / rel
            if not path.is_file():
                return None
            try:
                self._docs[rel] = markdown.parse(path, rel)
            except UnicodeDecodeError:
                self._docs[rel] = markdown.parse(path, rel, text="")
                self.emit(self._docs[rel], "STR001", 1, "файл не в кодировке UTF-8")
        return self._docs[rel]

    def doc_at(self, path: Path) -> markdown.Document | None:
        try:
            rel = self.cfg.rel(path)
        except ValueError:
            return None
        return self.doc(rel)

    # ---- findings --------------------------------------------------------
    def emit(self, doc, rule: str, line: int, message: str, suggestion: str = "",
             severity: str | None = None, rel: str | None = None) -> None:
        sev = severity or RULES[rule].severity
        override = self.cfg.severity_override(rule)
        if override == "off":
            return
        if override:
            sev = override
        if doc is not None and doc.is_disabled(rule, line):
            return
        self.findings.append(Finding(rule, sev, rel or doc.rel, line, message, suggestion))
