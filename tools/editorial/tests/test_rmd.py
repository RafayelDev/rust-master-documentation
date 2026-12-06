"""Tests for the editorial checker.

Each test builds a small repository in a temporary folder with the real
editorial.toml and editorial/data/*, writes documents with known problems
and asserts which rules fire. Run:

    python -m unittest discover -s tools/editorial/tests -v
"""
from __future__ import annotations

import shutil
import sys
import tempfile
import textwrap
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
TOOL = HERE.parent
REPO = TOOL.parents[1]
sys.path.insert(0, str(TOOL))

from rmd import authoring, config, managed, markdown, runner  # noqa: E402
from rmd.checks_code import prepare_source, rustc_info  # noqa: E402

LESSON_DIR = "04-OWNERSHIP-SYSTEM"
LESSON_RU = f"{LESSON_DIR}/02-ownership-rules.md"
LESSON_EN = f"{LESSON_DIR}/02-ownership-rules.en.md"

GOOD_RU = """\
---
id: ownership-rules
type: lesson
title: Правила владения
level: beginner
status: draft
prerequisites: []
edition: 2024
---

# Правила владения

## Что вы узнаете

- Как владение (ownership) управляет памятью.

## Основная часть

У каждого значения есть владелец (owner). Область видимости (scope) заканчивается
закрывающей скобкой. Когда владелец выходит из области видимости, значение освобождается.

```rust
let s = String::from("hi");
println!("{s}");
```

```output
hi
```

## Типичные ошибки

Попытка использовать переменную после перемещения.

## Упражнения

1. Перепишите пример.

## Источники

- [The Rust Book](https://doc.rust-lang.org/book/)
"""

GOOD_EN = """\
---
id: ownership-rules
type: lesson
title: Ownership rules
level: beginner
status: draft
prerequisites: []
edition: 2024
source_hash: HASH
---

# Ownership rules

## What you will learn

- How ownership manages memory.

## Main part

Every value has an owner. A scope ends at the closing brace. When the owner
goes out of scope, the value is dropped.

```rust
let s = String::from("hi");
println!("{s}");
```

```output
hi
```

## Common mistakes

Using a variable after a move.

## Exercises

1. Rewrite the example.

## Sources

- [The Rust Book](https://doc.rust-lang.org/book/)
"""


class RepoTest(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="rmd-test-"))
        shutil.copy(REPO / "editorial.toml", self.tmp / "editorial.toml")
        shutil.copytree(REPO / "editorial" / "data", self.tmp / "editorial" / "data")
        shutil.copytree(REPO / "templates", self.tmp / "templates")
        (self.tmp / LESSON_DIR).mkdir(parents=True)

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    # helpers
    def write(self, rel: str, text: str) -> None:
        p = self.tmp / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(textwrap.dedent(text), encoding="utf-8")

    def cfg(self):
        return config.load(self.tmp)

    def check(self, rels=None, code=False):
        cfg = self.cfg()
        return runner.run_checks(cfg, rels, code=code)

    def rules(self, ctx, rel=None) -> list[str]:
        return [f.rule for f in ctx.findings if rel is None or f.rel == rel]

    def write_pair(self, ru=GOOD_RU, en=GOOD_EN, sync_hash=True):
        self.write(LESSON_RU, ru)
        self.write(LESSON_EN, en)
        if sync_hash:
            authoring.mark_translated(self.cfg(), LESSON_EN)


class MarkdownTests(unittest.TestCase):
    def test_front_matter(self):
        meta, err, idx = markdown.parse_front_matter(
            ["---", "id: x", "prerequisites: [a, b]", "edition: 2024", 'title: "A: B"', "---", "# T"])
        self.assertIsNone(err)
        self.assertEqual(meta["prerequisites"], ["a", "b"])
        self.assertEqual(meta["edition"], 2024)
        self.assertEqual(meta["title"], "A: B")
        self.assertEqual(idx, 6)

    def test_cyrillic_slug(self):
        seen = {}
        self.assertEqual(markdown.slugify("Что вы узнаете", seen), "что-вы-узнаете")
        self.assertEqual(markdown.slugify("`Vec<T>` и срезы", seen), "vect-и-срезы")
        self.assertEqual(markdown.slugify("Что вы узнаете", seen), "что-вы-узнаете-1")

    def test_code_and_comments_excluded_from_prose(self):
        doc = markdown.parse(Path("x.md"), "x.md", "# T\n\nТекст `очень` код.\n\n<!-- очень -->\n\n```rust\n// очень\n```\n")
        text = " ".join(b.text for b in doc.prose_blocks())
        self.assertNotIn("очень", text)
        self.assertEqual(len(doc.code_blocks), 1)

    def test_heading_keeps_hash_inside_word(self):
        doc = markdown.parse(Path("x.md"), "x.md", "# Java и C#\n\n## Раздел ##\n")
        self.assertEqual([h.text for h in doc.headings], ["Java и C#", "Раздел"])

    def test_sentence_split_keeps_abbreviations(self):
        parts = [s for _, s in markdown.split_sentences("Это т. е. пример. Второе предложение.")]
        self.assertEqual(len(parts), 2)

    def test_prepare_source_wraps_main_and_unhides(self):
        src, prefix = prepare_source("# let x = 1;\nprintln!(\"{x}\");")
        self.assertIn("fn main() {", src)
        self.assertIn("let x = 1;", src)
        self.assertEqual(src.split("\n")[prefix], "let x = 1;")


class StructureTests(RepoTest):
    def test_clean_pair_has_no_errors_or_warnings(self):
        self.write_pair()
        ctx = self.check()
        bad = [f"{f.rule} {f.rel}:{f.line} {f.message}" for f in ctx.findings if f.severity != "info"]
        self.assertEqual(bad, [])

    def test_missing_section_and_wrong_title(self):
        self.write_pair(ru=GOOD_RU.replace("## Типичные ошибки", "## Ошибки").replace("# Правила владения\n", "# Владение\n"))
        rules = self.rules(self.check([LESSON_RU]), LESSON_RU)
        self.assertIn("STR005", rules)
        self.assertIn("STR003", rules)

    def test_bad_metadata_and_unknown_prerequisite(self):
        self.write_pair(ru=GOOD_RU.replace("level: beginner", "level: expert").replace("prerequisites: []", "prerequisites: [nope]"))
        rules = self.rules(self.check([LESSON_RU]), LESSON_RU)
        self.assertIn("STR002", rules)
        self.assertIn("STR011", rules)

    def test_placeholder_is_error_outside_draft(self):
        text = GOOD_RU.replace("status: draft", "status: review").replace("Перепишите пример.", "TODO")
        self.write_pair(ru=text)
        found = [f for f in self.check([LESSON_RU]).findings if f.rule == "STR012"]
        self.assertTrue(found and found[0].severity == "error")

    def test_fence_without_language(self):
        self.write_pair(ru=GOOD_RU.replace("```output", "```"))
        self.assertIn("STR007", self.rules(self.check([LESSON_RU]), LESSON_RU))

    def test_file_name_must_match_curriculum(self):
        self.write(f"{LESSON_DIR}/05-ownership-rules.md", GOOD_RU)
        rules = self.rules(self.check([f"{LESSON_DIR}/05-ownership-rules.md"]))
        self.assertIn("STR008", rules)

    def test_done_requires_review_date(self):
        self.write_pair(ru=GOOD_RU.replace("status: draft", "status: done"))
        self.assertIn("STR014", self.rules(self.check([LESSON_RU]), LESSON_RU))


class StyleTests(RepoTest):
    def test_cliche_phrases(self):
        self.write_pair(ru=GOOD_RU.replace("Попытка использовать", "Важно отметить, что в современном мире попытка использовать"))
        msgs = [f.message for f in self.check([LESSON_RU]).findings if f.rule == "STY001"]
        self.assertEqual(len(msgs), 2)

    def test_english_cliche(self):
        self.write_pair(en=GOOD_EN.replace("Using a variable", "Let's dive into using a variable"))
        self.assertIn("STY001", self.rules(self.check([LESSON_EN]), LESSON_EN))

    def test_long_sentence(self):
        long = "Это предложение " + " ".join(["слово"] * 40) + "."
        self.write_pair(ru=GOOD_RU.replace("Попытка использовать переменную после перемещения.", long))
        self.assertIn("STY003", self.rules(self.check([LESSON_RU]), LESSON_RU))

    def test_mixed_script_word(self):
        self.write_pair(ru=GOOD_RU.replace("Попытка", "Пoпытка"))  # Latin "o"
        self.assertIn("STY015", self.rules(self.check([LESSON_RU]), LESSON_RU))

    def test_typography(self):
        self.write_pair(ru=GOOD_RU.replace("Попытка использовать", 'Ошибка - "попытка" использовать'))
        found = [f for f in self.check([LESSON_RU]).findings if f.rule == "STY011"]
        self.assertEqual(len(found), 2)

    def test_repeated_phrase(self):
        rep = " ".join(["Значение освобождается когда владелец выходит наружу."] * 3)
        self.write_pair(ru=GOOD_RU.replace("Попытка использовать переменную после перемещения.", rep))
        rules = self.rules(self.check([LESSON_RU]), LESSON_RU)
        self.assertIn("STY005", rules)
        self.assertIn("STY006", rules)

    def test_performance_claim_needs_source(self):
        self.write_pair(ru=GOOD_RU.replace("Попытка использовать переменную после перемещения.",
                                           "Программа стала в 10 раз быстрее."))
        self.assertIn("STY016", self.rules(self.check([LESSON_RU]), LESSON_RU))

    def test_disable_next_line(self):
        text = GOOD_RU.replace("Попытка использовать", "<!-- editorial: disable-next-line STY001 -->\nВажно отметить, что попытка использовать")
        self.write_pair(ru=text)
        self.assertNotIn("STY001", self.rules(self.check([LESSON_RU]), LESSON_RU))

    def test_bureaucratese_ignores_data_noun(self):
        # «данный» (this) is bureaucratese; «данные» (data) is a normal word.
        regs = self.cfg().densities["bureaucratese"]["_re_ru"]
        def hits(text):
            return sum(len(r.findall(text)) for r in regs)
        self.assertEqual(hits("в данном случае данный метод"), 2)
        self.assertEqual(hits("обработка данных: данные лежат в куче, работа с данными"), 0)

    def test_generated_block_skipped_by_style(self):
        rep = "\n".join(f"{i}. Важно отметить, что урок в плане (в плане)" for i in range(1, 4))
        managed = f"<!-- editorial:begin track:core -->\n{rep}\n<!-- editorial:end track:core -->\n"
        self.write_pair(ru=GOOD_RU.replace("## Типичные ошибки", managed + "\n## Типичные ошибки"))
        ctx = self.check([LESSON_RU])
        rules = self.rules(ctx, LESSON_RU)
        self.assertNotIn("STY001", rules)
        self.assertNotIn("STY005", rules)

    def test_title_case_heading_en(self):
        self.write_pair(en=GOOD_EN.replace("## Main part", "## Working With Owned Values"))
        self.assertIn("STY018", self.rules(self.check([LESSON_EN]), LESSON_EN))


class TermTests(RepoTest):
    def test_forbidden_variants(self):
        self.write_pair(ru=GOOD_RU.replace("Попытка использовать", "Лайфтайм и мутабельная попытка использовать"))
        found = [f for f in self.check([LESSON_RU]).findings if f.rule == "TRM001"]
        self.assertEqual(len(found), 2)

    def test_multiword_term_introduction(self):
        text = GOOD_RU.replace("Попытка использовать переменную после перемещения.",
                               "Для этого есть небезопасный код (unsafe code).")
        self.write_pair(ru=text)
        msgs = [f.message for f in self.check([LESSON_RU]).findings if f.rule == "TRM002"]
        self.assertFalse(any("небезопасн" in m for m in msgs), msgs)

    def test_proper_names(self):
        self.write_pair(ru=GOOD_RU.replace("Попытка использовать", "В rust и cargo попытка использовать"))
        found = [f for f in self.check([LESSON_RU]).findings if f.rule == "TRM004"]
        self.assertEqual(len(found), 2)

    def test_term_introduction(self):
        self.write_pair(ru=GOOD_RU.replace("владение (ownership)", "владение"))
        self.assertIn("TRM002", self.rules(self.check([LESSON_RU]), LESSON_RU))

    def test_term_parity(self):
        self.write_pair(ru=GOOD_RU.replace("Попытка использовать", "Затенение и попытка использовать"))
        self.assertIn("TRM003", self.rules(self.check([LESSON_RU])))

    def test_parallel_openers_ignore_inline_code(self):
        text = GOOD_RU.replace("Попытка использовать переменную после перемещения.",
                               "`insert` добавляет запись. `get` читает запись. `remove` удаляет запись.")
        self.write_pair(ru=text)
        self.assertNotIn("STY008", self.rules(self.check([LESSON_RU]), LESSON_RU))

    def test_term_parity_ignores_link_labels(self):
        link = "См. [The Rust Reference: Statements](https://doc.rust-lang.org/reference/statements.html)."
        self.write_pair(ru=GOOD_RU.replace("Попытка использовать", link + " Попытка использовать"),
                        en=GOOD_EN.replace("Using a variable", link + " Using a variable"))
        msgs = [f.message for f in self.check([LESSON_RU]).findings if f.rule == "TRM003"]
        self.assertFalse(any("statement" in m for m in msgs), msgs)


class ParityTests(RepoTest):
    def test_heading_mismatch(self):
        self.write_pair(en=GOOD_EN.replace("## Main part\n", "## Main part\n\n### Extra\n\nText.\n"))
        self.assertIn("PAR002", self.rules(self.check([LESSON_RU])))

    def test_code_differs_beyond_comments(self):
        en = GOOD_EN.replace('let s = String::from("hi");', 'let s = String::from("hi"); // a comment')
        self.write_pair(en=en)
        self.assertNotIn("PAR003", self.rules(self.check([LESSON_RU])))
        self.write_pair(en=GOOD_EN.replace('"hi"', '"hello"'))
        self.assertIn("PAR003", self.rules(self.check([LESSON_RU])))

    def test_outdated_translation_and_diff(self):
        self.write_pair()
        self.write(LESSON_RU, GOOD_RU.replace("Перепишите пример.", "Перепишите пример иначе."))
        ctx = self.check([LESSON_RU])
        self.assertIn("PAR006", self.rules(ctx))
        diff = authoring.translation_diff(self.cfg(), LESSON_RU)
        self.assertIn("+1. Перепишите пример иначе.", diff)

    def test_managed_block_change_keeps_translation_fresh(self):
        block = "<!-- editorial:begin track:core -->\n{}\n<!-- editorial:end track:core -->\n"
        ru = GOOD_RU.replace("## Типичные ошибки", block.format("1. old") + "\n## Типичные ошибки")
        en = GOOD_EN.replace("## Common mistakes", block.format("1. old") + "\n## Common mistakes")
        self.write_pair(ru=ru, en=en)
        self.write(LESSON_RU, ru.replace("1. old", "1. regenerated"))
        self.assertNotIn("PAR006", self.rules(self.check([LESSON_RU]), LESSON_EN))

    def test_source_hash_written_as_string(self):
        self.write_pair()
        text = (self.tmp / LESSON_EN).read_text(encoding="utf-8")
        self.assertRegex(text, r'\nsource_hash: "[0-9a-f]{12}"\n')
        meta, _, _ = markdown.parse_front_matter('---\nsource_hash: "036461567562"\n---\n'.splitlines())
        self.assertEqual(meta["source_hash"], "036461567562")

    def test_missing_translation(self):
        self.write(LESSON_RU, GOOD_RU)
        found = [f for f in self.check([LESSON_RU]).findings if f.rule == "PAR001"]
        self.assertEqual(found[0].severity, "info")   # draft

    def test_metadata_mismatch(self):
        self.write_pair(en=GOOD_EN.replace("level: beginner", "level: intermediate"))
        self.assertIn("PAR005", self.rules(self.check([LESSON_RU])))


class LinkTests(RepoTest):
    def test_missing_file_and_anchor(self):
        extra = "\nСм. [урок](01-stack-and-heap.md) и [раздел](#нет-такого).\n"
        self.write_pair(ru=GOOD_RU.replace("## Типичные ошибки", extra + "\n## Типичные ошибки"))
        rules = self.rules(self.check([LESSON_RU]), LESSON_RU)
        self.assertIn("LNK001", rules)
        self.assertIn("LNK002", rules)

    def test_existing_anchor(self):
        extra = "\nСм. [цели](#что-вы-узнаете).\n"
        self.write_pair(ru=GOOD_RU.replace("## Типичные ошибки", extra + "\n## Типичные ошибки"))
        self.assertNotIn("LNK002", self.rules(self.check([LESSON_RU]), LESSON_RU))


class ManagedBlockTests(RepoTest):
    def test_sync_updates_lesson_table(self):
        readme = f"{LESSON_DIR}/README.md"
        self.write(readme, "# X\n\n<!-- editorial:begin lessons -->\n<!-- editorial:end lessons -->\n")
        self.write_pair()
        cfg = self.cfg()
        text = (self.tmp / readme).read_text(encoding="utf-8")
        new, changed = managed.sync_text(cfg, readme, text)
        self.assertEqual(changed, ["lessons"])
        self.assertIn("[Правила владения](02-ownership-rules.md)", new)
        self.assertIn("| 1 | Стек и куча | начальный | в плане |", new)


class ScaffoldTests(RepoTest):
    def test_new_creates_pair_that_passes_structure(self):
        cfg = self.cfg()
        created = authoring.new_document(cfg, "slices")
        self.assertEqual(len(created), 2)
        ctx = self.check([f"{LESSON_DIR}/05-slices.md"])
        errors = [f for f in ctx.findings if f.severity == "error"]
        self.assertEqual(errors, [], [f"{f.rule} {f.message}" for f in errors])


@unittest.skipUnless(rustc_info()[0], "rustc не установлен")
class CodeTests(RepoTest):
    def run_code(self, ru: str):
        self.write_pair(ru=ru, en=GOOD_EN, sync_hash=False)
        return self.rules(runner.run_checks(self.cfg(), [LESSON_RU], code=True), LESSON_RU)

    def test_good_code_and_output(self):
        self.assertFalse([r for r in self.run_code(GOOD_RU) if r.startswith("COD")])

    def test_compile_error(self):
        self.assertIn("COD001", self.run_code(GOOD_RU.replace('println!("{s}");', 'println!("{t}");')))

    def test_output_mismatch(self):
        self.assertIn("COD003", self.run_code(GOOD_RU.replace("```output\nhi", "```output\nbye")))

    def test_compile_fail_with_code(self):
        block = "```rust,compile_fail,E0382\nlet a = String::new();\nlet b = a;\nprintln!(\"{a}\");\n```\n"
        rules = self.run_code(GOOD_RU.replace("## Типичные ошибки\n", "## Типичные ошибки\n\n" + block))
        self.assertNotIn("COD002", rules)
        wrong = block.replace("E0382", "E0499")
        rules = self.run_code(GOOD_RU.replace("## Типичные ошибки\n", "## Типичные ошибки\n\n" + wrong))
        self.assertIn("COD002", rules)

    def test_should_panic(self):
        block = "```rust,should_panic\nlet v: Vec<i32> = Vec::new();\nlet _ = v[3];\n```\n"
        rules = self.run_code(GOOD_RU.replace("## Типичные ошибки\n", "## Типичные ошибки\n\n" + block))
        self.assertNotIn("COD009", rules)

    def test_ignore_needs_reason(self):
        block = "```rust,ignore\nuse tokio;\n```\n"
        self.assertIn("COD004", self.run_code(GOOD_RU.replace("## Типичные ошибки\n", "## Типичные ошибки\n\n" + block)))
        with_reason = "<!-- editorial: ignore-reason нужен крейт tokio -->\n" + block
        self.assertNotIn("COD004", self.run_code(GOOD_RU.replace("## Типичные ошибки\n", "## Типичные ошибки\n\n" + with_reason)))


if __name__ == "__main__":
    unittest.main()
