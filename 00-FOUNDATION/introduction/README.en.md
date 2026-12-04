---
id: 00-foundation/introduction
type: guide
title: "About this documentation"
status: review
source_hash: "b2af4daa5ee5"
---

# About this documentation

This documentation teaches Rust from installing the compiler to unsafe code and async, then leads into one applied area: servers, embedded systems, WebAssembly, data processing or games. It assumes you have already written programs in some language. Experience with C or C++ helps in the memory chapters but is not required.

## How the chapters are organized

Chapters 01–15 are sequential: each builds on the previous ones. The specializations in chapter 16 can be read in any order once the common core is done. The reference (17) is where you look up syntax, an attribute or an error code. Exercises, projects and solutions live in chapter 18, and the glossary, notes on language editions and material for moving from other languages are in chapter 19.

If you have a specific goal, such as rewriting a slow part of a Python program, you don't have to read everything. Open the [learning routes](../roadmap/README.en.md): each goal has its own list of chapters and lessons in the right order.

## How a lesson is organized

Every lesson has the same skeleton, so you always know where to look:

- "What you will learn": two to four things you will be able to do afterwards.
- The main part: the explanation with examples. Its sections depend on the topic.
- "Common mistakes": what usually goes wrong and what it looks like in compiler messages.
- "Exercises": tasks to check yourself. Solutions are in `18-PRACTICE/solutions`.
- "Sources": links to the official documentation the lesson relies on.

The top of each file lists the level (beginner, intermediate, advanced), the lessons to read first, and the Rust edition the examples target. Currently that is the 2024 edition.

## Code examples

Every Rust example is compiled when the documentation is checked. When an example shows program output, the check runs the example and compares its output with the text in the lesson. You can copy the examples and run them as they are.

Sometimes an example is meant not to compile: that is how a lesson shows an error the compiler catches. Such examples are marked, and the check makes sure the compiler rejects them with the exact error code the text talks about.

Lines starting with `# ` are scaffolding: the compiler needs them, but mdBook hides them. A plain Markdown viewer shows them; read the example without them.

## Russian and English versions

Every document exists in two languages: `README.md` and `README.en.md`, `01-what-is-rust.md` and `01-what-is-rust.en.md`. The Russian version is the source and the English one is a translation. The check makes sure both versions have the same sections, code examples and terms. If the Russian text changes and the translation does not, the progress report shows it.

## Statuses

The curriculum lists every lesson, but not all of them are written yet. Each lesson's status appears in its chapter's table of contents:

| Status | Meaning |
|---|---|
| planned | The lesson is in the curriculum; no file yet |
| draft | Written, not yet edited |
| in review | Waiting for a second reader |
| done | Edited and checked |

The [coverage matrix](../../quality/coverage-matrix.md) and the [progress report](../../quality/progress.md) summarize the whole documentation.

## Terms

One concept, one word across the documentation. The Russian text gives the English term on first use, because that is what compiler messages say. How the translations were chosen is described under [Terminology](../terminology/README.en.md).
