---
id: 00-foundation/terminology
type: guide
title: "Terminology"
status: review
source_hash: "e64249f1cfc5"
---

# Terminology

Most Rust concepts have several Russian renderings: book translations, jargon, word-for-word calques. The Russian version of this documentation picks one and sticks to it everywhere. The full list is in the [term table](term-table.md), definitions are in the [glossary](../../19-APPENDICES/glossary/README.en.md). Both pages are generated from the dictionary `editorial/data/terms.toml`, and the documentation check compares every lesson against it.

The English version uses the standard English terms from the Rust documentation. This page explains the Russian choices, so that both versions describe the same concepts.

## How a translation is chosen

We take the word a Russian-speaking developer would say to a colleague and be understood without explanation. If an established Russian word exists, we use it: ownership, borrowing, heap and slice all have one. If a transliteration has taken root in conversation and the Russian alternative sounds artificial, we use the transliteration: trait and crate are written as transliterations.

Jargon formed by bending the English word, such as the slang forms of lifetime and mutability, stays out. It makes sense only to readers who already know the English term and explains nothing to a newcomer, while proper Russian names for these concepts exist.

## The English term next to the Russian one

On first use in a Russian lesson, the English term follows in parentheses, as in "анализатор заимствований (borrow checker)". The compiler, the standard library documentation and almost every online discussion are in English, and readers should recognize the term when they meet it there. Later in the same lesson the parentheses are dropped.

Names from code (keywords, types, macros) are never translated and are written as code: `unsafe`, `Option<T>`, `println!`. The concept gets a translation, the identifier does not: unsafe code is translated, the `unsafe` block is not.

## Disputed choices

Here the choice is not obvious, and the rejected variant appears in other Russian material.

| Concept | Russian choice | Rejected | Why |
|---|---|---|---|
| trait | transliteration | a native word from one book translation | The native word is in one translation of the book but almost never heard in developer conversation |
| crate | transliteration | the literal word for "box" | The literal translation misleads: it gives no hint that a crate is a unit of compilation |
| toolchain | a Russian phrase meaning "set of tools" | transliteration | The Russian phrase describes the concept precisely and is not too long |
| generic | "generalized type" | transliteration | Jargon; the Russian word carries the meaning |
| statement | the word for "instruction" | the word for "operator" | In Rust an operator is `+`, `*`, `==`; mixing the two makes the chapter on expressions hard to read |

## Words with two meanings

Some Russian words translate two different English concepts. Where confusion is possible, the Russian text disambiguates:

- The word for reference also means hyperlink. Lessons about Rust references use a separate word for web links.
- The word for thread also means stream. A stream gets the English word in parentheses on first mention.
- The word used for pattern in pattern matching is not used for design patterns, which are a different concept.

## Changing a term

A term decision changes in one place, `editorial/data/terms.toml`: change `ru`, move the old variant to `forbidden_ru` and record the reason in `note`. Then run `python tools/editorial/cli.py check`: it shows every place where the old variant remains. A term change goes into `CHANGELOG.md`, because it affects every reader.
