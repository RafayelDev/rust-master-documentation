# Rust Master Documentation

Bilingual (Russian and English) documentation for learning Rust: from installing the compiler to unsafe code, async and specializations such as embedded systems and WebAssembly. Every chapter answers two questions: how it works, and why your task needs it.

<!-- editorial: disable-next-line LNK003 — language switch link -->
Русская версия: [README.md](README.md).

## Where to start

If you are still deciding whether you need Rust, start with chapter [01. Introduction](01-INTRODUCTION/README.en.md). If you have already chosen the language, open the [learning routes](00-FOUNDATION/roadmap/README.en.md): they list chapter sequences for different goals, such as speeding up an existing Python program, writing a server or writing microcontroller firmware.

How the lessons are organized and how to use them is described in [00-FOUNDATION/introduction](00-FOUNDATION/introduction/README.en.md).

## Chapters

The table is built from the curriculum. "Written" is the number of lessons that already have a file (in any status); the status of each lesson is shown in the chapter's table of contents and in the [coverage matrix](quality/coverage-matrix.md).

<!-- editorial:begin chapters -->
| Chapter | Planned | Written |
|---|---|---|
| [00. Foundation](00-FOUNDATION/README.en.md) | 0 | 0 |
| [01. Introduction](01-INTRODUCTION/README.en.md) | 4 | 4 |
| [02. Development environment](02-DEVELOPMENT-ENVIRONMENT/README.en.md) | 7 | 7 |
| [03. Rust fundamentals](03-RUST-FUNDAMENTALS/README.en.md) | 9 | 9 |
| [04. The ownership system](04-OWNERSHIP-SYSTEM/README.en.md) | 10 | 10 |
| [05. Data structures](05-DATA-STRUCTURES/README.en.md) | 12 | 12 |
| [06. Error handling](06-ERROR-HANDLING/README.en.md) | 6 | 6 |
| [07. Generics and traits](07-GENERICS-AND-TRAITS/README.en.md) | 12 | 12 |
| [08. Advanced features](08-ADVANCED-FEATURES/README.en.md) | 10 | 10 |
| [09. Memory and internals](09-MEMORY-AND-INTERNALS/README.en.md) | 7 | 7 |
| [10. Concurrency and async](10-CONCURRENCY-AND-ASYNC/README.en.md) | 11 | 11 |
| [11. Unsafe code and FFI](11-UNSAFE-AND-FFI/README.en.md) | 8 | 8 |
| [12. Cargo and the ecosystem](12-CARGO-AND-ECOSYSTEM/README.en.md) | 10 | 10 |
| [13. Testing and quality](13-TESTING-AND-QUALITY/README.en.md) | 9 | 9 |
| [14. Performance](14-PERFORMANCE/README.en.md) | 8 | 8 |
| [15. Software architecture](15-SOFTWARE-ARCHITECTURE/README.en.md) | 7 | 7 |
| [16. Specializations](16-SPECIALIZATIONS/README.en.md) | 27 | 27 |
| [17. Reference](17-REFERENCE/README.en.md) | 9 | 9 |
| [18. Practice](18-PRACTICE/README.en.md) | 16 | 16 |
| [19. Appendices](19-APPENDICES/README.en.md) | 7 | 7 |
<!-- editorial:end chapters -->

## How the project is organized

| Folder | Contents |
|---|---|
| `00-FOUNDATION` … `19-APPENDICES` | Lessons, reference, practice and appendices |
| `templates/` | Templates for lessons, chapters, projects and exercises |
| `editorial/` | The [editorial standard](editorial/STYLE-GUIDE.en.md), rules, term dictionary, curriculum |
| `tools/editorial/` | The checking and report tool |
| `quality/` | Reports: coverage, progress, code audit, terminology |
| `sources/` | [Official sources](sources/official-sources.md) the lessons rely on |

Every Rust example is compiled during the check, and the program output shown in the text is compared with the real one. The workflow for authors is in [CONTRIBUTING.en.md](CONTRIBUTING.en.md).
