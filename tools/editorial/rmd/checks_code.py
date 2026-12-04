"""Code checks (COD*): every ```rust block is compiled with the local rustc.

Block attributes follow rustdoc/mdBook conventions:
  ```rust                    compile (type-check only)
  ```rust + ```output        build, run and compare stdout with the output block
  ```rust,no_run             compile only
  ```rust,compile_fail,E0382 must fail to compile with the listed error code(s)
  ```rust,should_panic       build, run and expect a panic (exit code 101)
  ```rust,ignore             skipped; needs <!-- editorial: ignore-reason ... -->
  ```rust,edition2021        override the edition from front matter
Lines starting with "# " are hidden lines (mdBook): compiled, but meant to be
hidden in rendered books.
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from pathlib import Path

from .context import Context
from .markdown import CodeBlock, Document

ERROR_LINE_RE = re.compile(r"^.*?:(\d+):\d+: (error(?:\[E\d{4}\])?: .*)$", re.M)
EXE = ".exe" if os.name == "nt" else ""


@dataclass
class Job:
    doc: Document
    block: CodeBlock
    mode: str                 # check | run | fail | panic
    edition: str
    source: str
    prefix_lines: int
    expected_output: str | None = None
    expected_codes: tuple[str, ...] = ()


def rustc_info() -> tuple[str | None, str]:
    rustc = shutil.which("rustc")
    if not rustc:
        return None, ""
    try:
        ver = subprocess.run([rustc, "--version"], capture_output=True, text=True, timeout=30).stdout.strip()
    except (OSError, subprocess.SubprocessError):
        return None, ""
    return rustc, ver


def prepare_source(code: str) -> tuple[str, int]:
    """Unhide mdBook hidden lines and wrap in fn main() if needed."""
    lines = []
    for ln in code.split("\n"):
        if ln.startswith("# "):
            lines.append(ln[2:])
        elif ln.strip() == "#":
            lines.append("")
        else:
            lines.append(ln)
    src = "\n".join(lines)
    header = ["#![allow(unused)]"]
    if re.search(r"(^|\n)\s*(pub\s+)?(async\s+)?fn\s+main\s*\(", src):
        return "\n".join(header) + "\n" + src + "\n", len(header)
    inner = [ln for ln in lines if ln.lstrip().startswith("#![")]
    rest = [ln if not ln.lstrip().startswith("#![") else "" for ln in lines]
    header = header + inner + ["fn main() {"]
    return "\n".join(header) + "\n" + "\n".join(rest) + "\n}\n", len(header)


def collect_jobs(ctx: Context, doc: Document) -> list[Job]:
    cfg = ctx.cfg
    jobs: list[Job] = []
    edition_default = str((doc.meta or {}).get("edition", cfg.default_edition))
    blocks = doc.code_blocks
    max_line = cfg.code.get("max_line", 100)
    reasons = {c.end_line for c, _ in doc.directives("ignore-reason")}

    for i, b in enumerate(blocks):
        if b.lang not in ("output", "text", ""):
            for k, ln in enumerate(b.code.split("\n"), start=1):
                if len(ln) > max_line:
                    ctx.emit(doc, "COD005", b.line + k, f"{len(ln)} символов (лимит {max_line})")
                    break
        if b.lang == "output":
            if i == 0 or blocks[i - 1].lang != "rust":
                ctx.emit(doc, "COD006", b.line, "блок output не следует за блоком rust")
            continue
        if b.lang != "rust":
            continue
        attrs = [a.lower() for a in b.attrs]
        edition = next((a[len("edition"):] for a in attrs if a.startswith("edition")), edition_default)
        if "ignore" in attrs:
            if not any(b.line - 3 <= r < b.line for r in reasons):
                ctx.emit(doc, "COD004", b.line, "rust,ignore без <!-- editorial: ignore-reason ... -->")
            continue
        src, prefix = prepare_source(b.code)
        codes = tuple(a.upper() for a in b.attrs if re.fullmatch(r"[Ee]\d{4}", a))
        nxt = blocks[i + 1] if i + 1 < len(blocks) else None
        if "compile_fail" in attrs:
            mode = "fail"
        elif "should_panic" in attrs:
            mode = "panic"
        elif nxt is not None and nxt.lang == "output" and "no_run" not in attrs:
            mode = "run"
        else:
            mode = "check"
        expected = nxt.code if mode == "run" else None
        jobs.append(Job(doc, b, mode, edition, src, prefix, expected, codes))
    return jobs


def _cache_key(job: Job, version: str) -> str:
    h = hashlib.sha256()
    for part in (version, job.mode, job.edition, job.source, job.expected_output or "", ",".join(job.expected_codes)):
        h.update(part.encode("utf-8"))
        h.update(b"\0")
    return h.hexdigest()


def _execute(job: Job, rustc: str, timeout: int) -> dict:
    with tempfile.TemporaryDirectory(prefix="rmd-") as tmp:
        tmpdir = Path(tmp)
        src = tmpdir / "main.rs"
        src.write_text(job.source, encoding="utf-8")
        cmd = [rustc, "--edition", job.edition, "--crate-type", "bin", "--crate-name", "snippet",
               "--error-format=short"]
        if job.mode in ("check", "fail"):
            cmd += ["--emit=metadata", "-o", str(tmpdir / "out.rmeta")]
        else:
            cmd += ["-o", str(tmpdir / ("snippet" + EXE))]
        cmd.append(str(src))
        try:
            proc = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8",
                                  errors="replace", timeout=300, cwd=tmp)
        except subprocess.TimeoutExpired:
            return {"status": "compile_error", "errors": [(0, "rustc: превышено время компиляции")]}
        errors = [(int(m.group(1)), m.group(2)) for m in ERROR_LINE_RE.finditer(proc.stderr)]
        if job.mode == "fail":
            if proc.returncode == 0:
                return {"status": "fail_compiled"}
            missing = [c for c in job.expected_codes if f"error[{c}]" not in proc.stderr]
            if missing:
                return {"status": "fail_wrong_code", "missing": missing, "errors": errors[:3]}
            return {"status": "ok"}
        if proc.returncode != 0:
            return {"status": "compile_error", "errors": errors[:5] or [(0, proc.stderr.strip()[:300])]}
        if job.mode == "check":
            return {"status": "ok"}
        try:
            run = subprocess.run([str(tmpdir / ("snippet" + EXE))], capture_output=True, text=True,
                                 encoding="utf-8", errors="replace", timeout=timeout, cwd=tmp)
        except subprocess.TimeoutExpired:
            return {"status": "timeout"}
        if job.mode == "panic":
            return {"status": "ok"} if run.returncode == 101 else {"status": "no_panic", "code": run.returncode}
        out = run.stdout.replace("\r\n", "\n").rstrip()
        exp = (job.expected_output or "").replace("\r\n", "\n").rstrip()
        if run.returncode != 0:
            return {"status": "run_error", "code": run.returncode, "stderr": run.stderr.strip()[:300]}
        if out != exp:
            return {"status": "output_mismatch", "actual": out}
        return {"status": "ok"}


def run_code_checks(ctx: Context, docs: list[Document]) -> dict:
    """Compile all rust blocks of `docs`. Returns statistics for reports."""
    stats = {"rustc": None, "blocks": 0, "ok": 0, "failed": 0, "ignored": 0, "cached": 0,
             "by_mode": {"check": 0, "run": 0, "fail": 0, "panic": 0}}
    jobs: list[Job] = []
    for doc in docs:
        jobs += collect_jobs(ctx, doc)
        stats["ignored"] += sum(1 for b in doc.code_blocks if b.lang == "rust" and "ignore" in [a.lower() for a in b.attrs])
    stats["blocks"] = len(jobs) + stats["ignored"]
    if not jobs:
        return stats
    rustc, version = rustc_info()
    if rustc is None:
        for job in jobs[:1]:
            ctx.emit(job.doc, "COD008", job.block.line, f"rustc не найден, пропущено блоков: {len(jobs)}")
        stats["skipped"] = len(jobs)
        return stats
    stats["rustc"] = version
    cache_dir = ctx.cfg.root / ".editorial-cache" / "code"
    cache_dir.mkdir(parents=True, exist_ok=True)
    timeout = int(ctx.cfg.code.get("run_timeout_seconds", 10))

    def work(job: Job):
        key = _cache_key(job, version)
        path = cache_dir / f"{key}.json"
        if path.exists():
            try:
                return job, json.loads(path.read_text(encoding="utf-8")), True
            except (OSError, json.JSONDecodeError):
                pass
        result = _execute(job, rustc, timeout)
        if result["status"] in ("ok", "compile_error", "fail_compiled", "fail_wrong_code",
                                "output_mismatch", "no_panic", "run_error"):
            path.write_text(json.dumps(result, ensure_ascii=False), encoding="utf-8")
        return job, result, False

    workers = max(1, min(8, (os.cpu_count() or 2)))
    with ThreadPoolExecutor(max_workers=workers) as pool:
        results = list(pool.map(work, jobs))

    for job, res, cached in results:
        stats["by_mode"][job.mode] += 1
        stats["cached"] += int(cached)
        st = res["status"]
        b, doc = job.block, job.doc
        if st == "ok":
            stats["ok"] += 1
            continue
        stats["failed"] += 1
        if st == "compile_error":
            for wline, msg in res.get("errors", []):
                line = b.line + max(1, wline - job.prefix_lines) if wline else b.line
                ctx.emit(doc, "COD001", line, msg)
        elif st == "fail_compiled":
            ctx.emit(doc, "COD002", b.line, "блок compile_fail успешно скомпилировался")
        elif st == "fail_wrong_code":
            got = "; ".join(m for _, m in res.get("errors", [])) or "другая ошибка"
            ctx.emit(doc, "COD002", b.line, f"нет ожидаемой ошибки {', '.join(res['missing'])}; получено: {got}")
        elif st == "output_mismatch":
            actual = res["actual"]
            ctx.emit(doc, "COD003", b.line, "фактический вывод:\n" + "\n".join("        " + ln for ln in actual.split("\n")[:15]))
        elif st == "no_panic":
            ctx.emit(doc, "COD009", b.line, f"программа завершилась с кодом {res.get('code')}")
        elif st == "run_error":
            ctx.emit(doc, "COD001", b.line, f"программа завершилась с кодом {res['code']}: {res.get('stderr', '')}")
        elif st == "timeout":
            ctx.emit(doc, "COD001", b.line, "программа не завершилась за отведённое время")
    return stats


def run_cargo_checks(ctx: Context) -> dict:
    cargo = shutil.which("cargo")
    stats = {"packages": 0, "ok": 0, "failed": 0}
    roots = [ctx.cfg.root / r for r in ctx.cfg.raw["paths"].get("cargo_roots", [])]
    manifests = []
    for r in roots:
        for m in sorted(r.rglob("Cargo.toml")):
            if "target" in m.parts:
                continue
            if any((p / "Cargo.toml").exists() for p in m.parent.parents if r in [p, *p.parents] and p != m.parent):
                continue  # workspace member: tested through the workspace root
            manifests.append(m)
    if not manifests:
        return stats
    if not cargo:
        ctx.emit(None, "COD008", 1, "cargo не найден, пакеты не проверены", rel=ctx.cfg.rel(manifests[0]))
        return stats
    target = ctx.cfg.root / ".editorial-cache" / "cargo-target"
    for m in manifests:
        stats["packages"] += 1
        env = dict(os.environ, CARGO_TARGET_DIR=str(target))
        proc = subprocess.run([cargo, "test", "--quiet", "--offline", "--manifest-path", str(m)],
                              capture_output=True, text=True, encoding="utf-8", errors="replace",
                              env=env, timeout=900)
        if proc.returncode == 0:
            stats["ok"] += 1
        else:
            stats["failed"] += 1
            tail = "\n".join((proc.stdout + proc.stderr).strip().split("\n")[-12:])
            ctx.emit(None, "COD007", 1, "cargo test завершился с ошибкой:\n" + tail, rel=ctx.cfg.rel(m))
    return stats
