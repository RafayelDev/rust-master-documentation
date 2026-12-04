"""Running all checks over a set of documents."""
from __future__ import annotations

from pathlib import Path

from . import checks_code, checks_doc, checks_lang, checks_style
from .config import Config
from .context import Context
from .rules import Finding

SEV_ORDER = {"error": 0, "warning": 1, "info": 2}


def discover(cfg: Config) -> list[str]:
    out = []
    for p in cfg.root.rglob("*.md"):
        rel = cfg.rel(p)
        if rel.startswith(".") or cfg.is_excluded(rel):
            continue
        out.append(rel)
    return sorted(out)


def normalize_targets(cfg: Config, paths: list[str] | None) -> list[str] | None:
    if not paths:
        return None
    rels: list[str] = []
    for p in paths:
        path = Path(p)
        if not path.is_absolute():
            path = (Path.cwd() / path)
        path = path.resolve()
        if path.is_dir():
            for f in sorted(path.rglob("*.md")):
                rel = cfg.rel(f)
                if not cfg.is_excluded(rel):
                    rels.append(rel)
        elif path.suffix == ".md":
            rels.append(cfg.rel(path))
    return rels


def run_checks(cfg: Config, targets: list[str] | None = None, code: bool = True,
               cargo: bool = False) -> Context:
    ctx = Context(cfg)
    all_rels = discover(cfg)
    target_set = set(targets) if targets is not None else set(all_rels)
    # a document is always checked together with its translation pair
    for rel in list(target_set):
        for pair in (checks_lang.ru_rel_for(rel), checks_lang.en_rel_for(rel)):
            if (cfg.root / pair).is_file() and not cfg.is_excluded(pair):
                target_set.add(pair)

    docs = {rel: ctx.doc(rel) for rel in all_rels}
    for rel in target_set:
        if rel not in docs:
            docs[rel] = ctx.doc(rel)
    checked = [docs[r] for r in sorted(target_set) if docs.get(r) is not None]

    for doc in checked:
        if cfg.is_generated(doc.rel):
            checks_doc.check_links(ctx, doc)
            continue
        checks_doc.check_structure(ctx, doc)
        checks_doc.check_managed(ctx, doc)
        checks_doc.check_links(ctx, doc)
        checks_style.check_style(ctx, doc)
        checks_lang.check_terms(ctx, doc)

    checks_doc.check_duplicate_ids(ctx, [d for d in docs.values() if d is not None], target_set)

    # parity, once per pair
    seen_pairs = set()
    for doc in checked:
        if cfg.is_generated(doc.rel) or cfg.is_parity_exempt(doc.rel):
            continue
        ru_rel = checks_lang.ru_rel_for(doc.rel)
        if ru_rel in seen_pairs:
            continue
        seen_pairs.add(ru_rel)
        en_rel = checks_lang.en_rel_for(doc.rel)
        checks_lang.check_parity(ctx, docs.get(ru_rel) or ctx.doc(ru_rel), docs.get(en_rel) or ctx.doc(en_rel), ru_rel)

    if code:
        ctx.stats["code"] = checks_code.run_code_checks(
            ctx, [d for d in checked if not cfg.is_generated(d.rel)])
    if cargo:
        ctx.stats["cargo"] = checks_code.run_cargo_checks(ctx)

    ctx.stats["documents"] = len(checked)
    ctx.findings.sort(key=lambda f: (f.rel, f.line, SEV_ORDER.get(f.severity, 3), f.rule))
    return ctx


def summarize(findings: list[Finding]) -> dict[str, int]:
    out = {"error": 0, "warning": 0, "info": 0}
    for f in findings:
        out[f.severity] = out.get(f.severity, 0) + 1
    return out
