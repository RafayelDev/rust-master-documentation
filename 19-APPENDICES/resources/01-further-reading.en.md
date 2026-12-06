---
id: further-reading
type: guide
title: "Further reading"
status: review
source_hash: "11545876e15a"
---

# Further reading

Here are the books, courses and sites worth opening after this documentation or alongside it. The list is short on purpose: one or two proven books per topic beat twenty links. Free materials are marked; paid books list their publisher so they're easy to find.

## If you're just starting

- [The Rust Programming Language](https://doc.rust-lang.org/book/) ("the Book"), free. The official textbook that almost every lesson in this documentation links to. Read it front to back if you prefer a single line of explanation.
- [Rust by Example](https://doc.rust-lang.org/rust-by-example/), free. The same topics as short runnable examples.
- [Rustlings](https://github.com/rust-lang/rustlings), free. Small exercises you have to get compiling. They fit well alongside chapters 3–7.
- [Comprehensive Rust](https://google.github.io/comprehensive-rust/), free. Google's course for engineers who already know another language; designed for several days of classes.
- [Exercism, the Rust track](https://exercism.org/tracks/rust), free. Exercises with automated checks and the option of feedback from a mentor.

## References to keep open

- [The Rust Reference](https://doc.rust-lang.org/reference/): the exact semantics of the language, for when the textbook isn't enough.
- [Standard library documentation](https://doc.rust-lang.org/std/), with search and the source code of every function.
- [The Cargo Book](https://doc.rust-lang.org/cargo/): everything about `Cargo.toml`, profiles and workspaces.
- [docs.rs](https://docs.rs/): the documentation of any published crate; [lib.rs](https://lib.rs/): a catalog of crates by category, handy for choosing between alternatives.
- The [error code index](https://doc.rust-lang.org/error_codes/) and the [Clippy lint list](https://rust-lang.github.io/rust-clippy/).

## Deeper into the language

- Jon Gjengset, "Rust for Rustaceans", No Starch Press. A book for people who already write Rust: API design, lifetimes, `unsafe`, macros, testing. The best follow-up after chapters 7–9.
- Jim Blandy, Jason Orendorff, Leonora Tindall, "Programming Rust", O'Reilly. A detailed textbook with an emphasis on how everything sits in memory; useful for people coming from C and C++.
- David Drysdale, [Effective Rust](https://effective-rust.com/), with a free online version. A set of items in the spirit of "Effective C++": types, traits, dependencies, tooling.
- [Learn Rust With Entirely Too Many Linked Lists](https://rust-unofficial.github.io/too-many-lists/), free. Several linked list implementations, each of which runs into a new ownership rule. A surprisingly good way to understand borrowing and `unsafe`.
- [The Rustonomicon](https://doc.rust-lang.org/nomicon/), free. The official guide to unsafe code: what exactly you promise the compiler inside `unsafe`.
- [The Little Book of Rust Macros](https://veykril.github.io/tlborm/), free. Declarative macros in more depth than chapter 8.
- [Rust Design Patterns](https://rust-unofficial.github.io/patterns/), free. Idioms and anti-patterns.

## Concurrency and async

- Mara Bos, [Rust Atomics and Locks](https://marabos.nl/atomics/), O'Reilly; free to read online. Atomics, memory ordering, and how mutexes and channels work inside. A continuation of the lesson ["Atomics and memory ordering"](../../10-CONCURRENCY-AND-ASYNC/06-atomics-and-memory-ordering.en.md).
- [Asynchronous Programming in Rust](https://rust-lang.github.io/async-book/), free. How `Future`, executors and `Pin` work.
- [Tokio tutorial](https://tokio.rs/tokio/tutorial), free. Builds a Redis-style client and server step by step.

## Performance

- Nicholas Nethercote, [The Rust Performance Book](https://nnethercote.github.io/perf-book/), free. A short practical reference: profiling, allocations, hashing, build settings.

## By area

- Backend development: Luca Palmieri, "Zero To Production In Rust": a web service from the first commit to deployment, with tests and observability.
- Command line: Ken Youens-Clark, "Command-Line Rust", O'Reilly: clones of classic Unix utilities, with tests.
- Embedded systems: [The Embedded Rust Book](https://docs.rust-embedded.org/book/) and the [Embassy book](https://embassy.dev/book/), free.
- WebAssembly: [Rust and WebAssembly](https://rustwasm.github.io/docs/book/) and the [wasm-bindgen guide](https://rustwasm.github.io/docs/wasm-bindgen/), free.
- Python integration: the [PyO3 user guide](https://pyo3.rs/), free.
- Fuzzing: the [Rust Fuzz Book](https://rust-fuzz.github.io/book/), free.
- Compiler internals: the [Rust Compiler Development Guide](https://rustc-dev-guide.rust-lang.org/), free, if you want to understand what `rustc` does or contribute to it.

## Keeping up with the language

- The [Rust blog](https://blog.rust-lang.org/): an announcement for every release (every six weeks) with the list of changes.
- [Release notes](https://doc.rust-lang.org/releases.html): the full list of changes by version.
- [This Week in Rust](https://this-week-in-rust.org/): a weekly digest of articles, new crates and accepted RFCs.
- The [Rust users forum](https://users.rust-lang.org/): questions at any level; answers come quickly and in detail.
- The [Rust Playground](https://play.rust-lang.org/): run an example in the browser and share a link to it in a question.
