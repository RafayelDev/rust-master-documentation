# Editorial standard

This document describes how to write and translate Rust Master Documentation. It is for authors, translators, reviewers and Claude. Some rules are checked by the `tools/editorial/cli.py` script; those carry a code in parentheses, such as (STY003). A person checks the rest during review, using the checklist at the end.

The full list of automated rules and thresholds is in [RULES.md](RULES.md). The workflow for a chapter is in [CONTRIBUTING.en.md](../CONTRIBUTING.en.md).

## The reader

We write for someone who has programmed in at least one language and knows what a variable, a function and a loop are. We do not assume knowledge of C, C++ or memory internals. Comparisons with other languages help, but the text must make sense without them.

Readers arrive with a task. One wants to rewrite a slow Python module, another wants to build a server, a third wants firmware for a microcontroller. So every lesson answers "why do I need this" in its first paragraph, and the routes in [00-FOUNDATION/roadmap](../00-FOUNDATION/roadmap/README.en.md) show which chapters serve which goal.

## Voice and tone

Write calmly and precisely, like an experienced colleague explaining something at the next desk. Instructions use the imperative: "Create a project", "Run the tests". Explanations use plain statements: "The compiler rejects the program because…". Address the reader as "you".

Do not judge difficulty for the reader. Words like `it's simple`, `obviously` and `easy` sting the person who got stuck (STY001). No exclamation marks (STY014) and no selling the language: instead of `incredibly fast`, show a measurement with a link (STY016).

Sentence length should vary. A short sentence lands a conclusion. A long one ties a cause to its effect. When every sentence has the same length the text sounds mechanical (STY007); a sentence over 40 words is hard to hold in your head (STY003).

## Lesson structure

Every lesson starts with front matter and an H1 that matches `title` (STR001–STR003). The sections follow in this order (STR005):

1. An opening paragraph without a heading: the reader's task, or an example that does not work.
2. `## What you will learn`: 2–5 skills the reader can check.
3. Content sections named after what they cover.
4. `## Common mistakes`: the code, the compiler message, the fix and the reason.
5. `## Exercises`: tasks from easy to hard.
6. `## Sources`: the official material the lesson relies on.

Inside the content sections, go from concrete to general: example, explanation, consequence. Readers do not remember an abstract rule without an example.

There is no "Conclusion" or "Summary" section that retells the lesson. A lesson ends with its sources, and repetition is the job of the exercises. The topic decides the length: if a lesson runs past 4,000 words, split it in two.

Empty sections and placeholders never reach the reader (STR006, STR012). Template hints `<!-- hint: ... -->` are removed before the `review` status.

## Code examples

Every `rust` block is compiled during the check (COD001). An example should be minimal: only what one idea needs. Hide setup lines that distract from the point with the `# ` prefix, as mdBook does; the check still compiles them.

Show program output in a separate `output` block right after the code. The check runs the program and compares the output (COD003), so the output you show is always real:

```rust
fn main() {
    let total: u32 = (1..=4).sum();
    println!("{total}");
}
```

```output
10
```

Mark code that must not compile with the expected error code: `rust,compile_fail,E0382`. The check makes sure the error is exactly that one (COD002). Quote the compiler message in a `text` block, trimmed to the lines the text explains.

The code is identical in the Russian and English versions (PAR003). Variable names, function names and string literals are in English; only comments are translated. Names from the problem domain beat abstract ones: `order_total` says more than `foo`.

The compiler cannot build an example that uses an external crate without Cargo. Mark such a block `rust,ignore` and put a comment with the reason before it (COD004):

```text
<!-- editorial: ignore-reason needs the tokio crate -->
```

If the example matters, it belongs in a Cargo package under `18-PRACTICE/code-examples`, which `check --cargo` builds and tests (COD007). Code lines stay within 100 characters, as in rustfmt (COD005).

## Terminology

The term dictionary is `editorial/data/terms.toml`. It generates the [term table](../00-FOUNDATION/terminology/term-table.md) and the [glossary](../19-APPENDICES/glossary/README.en.md). One concept, one word across the documentation: if the dictionary picks one Russian word for trait, the competing translation never appears (TRM001).

In the English version the English term is the native one. The Russian version introduces it in parentheses on first use, as in "заимствование (borrowing)"; the English version needs no equivalent, but must use the same concepts as the original (TRM003).

Type names, functions, commands and file names are code: `String`, `cargo build`, `Cargo.toml`. Proper names are spelled consistently (TRM004): Rust, Cargo, Clippy, WebAssembly or Wasm, GitHub.

Before introducing a new term, look it up with `cli.py term <word>`. If it is missing, add it to `terms.toml` with its forbidden variants and a definition. After that, `cli.py check` shows where an old variant is already in use.

## Russian

Bureaucratic Russian makes the text heavier for no gain (STY010). The Russian guide lists the replacements:

| Instead of | Write |
|---|---|
| `является` | «—» or «это» |
| `данный` | «этот» |
| `осуществляет проверку` | «проверяет» |
| `в рамках` | «в», «внутри», «при» |
| `посредством` | «через», «с помощью» |

Typography (STY011): an em dash with spaces around it, guillemets `« »` as quotes, low-high quotes `„ “` inside them. A hyphen with spaces around it is a typo. Write the letter `ё`.

Numbers in prose: 10 000 with a space between groups, 2,5 with a decimal comma. Inside code, numbers follow Rust syntax.

List items that are full sentences start with a capital letter and end with a period. Fragments start lowercase and have no period.

## English

The English version uses American spelling, like the official Rust documentation: behavior, color, optimize. Headings use sentence case: capitalize only the first word and proper names (STY018). Address the reader as "you"; contractions such as "it's" and "you'll" are fine.

In English, an em dash does not replace commas and periods. If dashes show up in every paragraph, rebuild the sentences (STY012).

## Translation

The source language is Russian. The English version sits next to it: `name.md` and `name.en.md`. A translation carries the meaning rather than the word order, but matches the original in structure: the same headings (PAR002), the same code (PAR003), links to the same lessons (PAR004) and the same metadata (PAR005).

When the Russian version changes, the translation goes out of date (PAR006). To update it:

1. `cli.py translation-diff file.md` shows what changed since the last translation.
2. Apply those changes to `file.en.md`.
3. `cli.py mark-translated file.en.md` records the new checksum and a snapshot of the original.

Crate, type and function names are not translated. Where the Russian version links to a Russian translation of an external resource, the English version links to the original.

## What to avoid

These habits make text padded or machine-sounding. The "Check" column says whether the script catches the pattern or a reviewer has to.

| Pattern | Example | What to do | Check |
|---|---|---|---|
| Empty opener | `In today's world…` | Start with the task or the code | STY001 |
| Announcement instead of content | `In this lesson we will look at…` | Start with the material | STY001 |
| Delayed point | `It's worth noting that X` | Write X | STY001 |
| Retelling at the end | `In conclusion…` | End on the last fact | STY001 |
| Intensifiers | `very`, `really` | Delete, or show the fact | STY002 |
| A hedge in every sentence | `might`, `generally` | Keep one where it is real | STY009 |
| Arguing with a straw man | `It isn't just X, it's Y` | Say it is Y | STY001 |
| Question, then answer | `Why does this matter? Because…` | A statement | STY017 |
| Identical openers | three sentences in a row start with "This" | Rebuild them | STY008 |
| Repetition | the same phrase three times | Keep one | STY005, STY006 |
| Bold everywhere | every other word is bold | Bold a term where it is defined | STY013 |
| Triplets for rhythm | "fast, reliable and safe" | Keep as many items as there really are | review |
| A metaphor that runs through the lesson | code as a garden, start to finish | Say it plainly | review |
| Marketing adjectives | `powerful tool` | Show what the tool does | STY001 |

Thresholds of the automated rules are heuristics. They point at a likely problem; the text should not be bent to fit them. If a rule fires on good text, disable it for one block and give the reason next to it:

```text
<!-- editorial: disable-next-line STY003 — build steps listed in one sentence on purpose -->
```

## How it is checked

| Level | Meaning |
|---|---|
| error | Blocks the `review` and `done` statuses. `check` exits with code 1. |
| warning | Fix it, or disable it with a reason, before `done`. |
| info | Advice. Look and decide. |

The check runs with `cli.py check`, automatically after every file edit through the Claude Code hook, and in CI on every push.

## Reviewer checklist

The script does not check meaning. Before the `done` status, a reviewer goes through this list and puts the date in the `reviewed` field:

1. Technical statements are correct for the declared edition and the current stable Rust.
2. Every performance claim is backed by a measurement or a link.
3. The lesson answers "why" in its first paragraph.
4. Examples go from simple to complex, and each builds on the one before.
5. "Common mistakes" lists mistakes beginners actually make.
6. The exercises test the skills listed in "What you will learn".
7. The text has no triplets for rhythm, running metaphors or other patterns from the table above that the script cannot catch.
8. The English version reads as text written in English, not as a word-for-word rendering.
