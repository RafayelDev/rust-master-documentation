---
id: doc-tests
type: lesson
title: "Doc tests"
level: beginner
status: review
prerequisites: [rustdoc, integration-tests]
edition: 2024
source_hash: "f4e02cfec16f"
---

# Doc tests

Every code block in a `///` or `//!` comment is a test. `cargo test` extracts such blocks, wraps them in `fn main`, and compiles them as a separate program that uses your crate. A documentation example that stops compiling after an API change breaks the test build, and outdated documentation doesn't make it into a release.

## What you will learn

- Write examples that double as tests.
- Use block attributes: `should_panic`, `no_run`, `compile_fail`, `ignore`.
- Hide data setup and understand what the user sees.
- Tell the job of a doc test apart from the job of a unit test.

## An example

The same `textstats` crate as in the integration tests lesson, now with documentation:

```rust
//! Simple text statistics.

/// Statistics for a text.
#[derive(Debug, PartialEq)]
pub struct Stats {
    pub lines: usize,
    pub words: usize,
    pub chars: usize,
}

/// Counts lines, words and characters.
///
/// Characters are counted as `char`, not bytes.
///
/// ```
/// let s = textstats::count("привет мир\nещё строка");
/// assert_eq!(s.lines, 2);
/// assert_eq!(s.words, 4);
/// assert_eq!(s.chars, 21);
/// ```
pub fn count(text: &str) -> Stats {
    Stats {
        lines: text.lines().count(),
        words: text.split_whitespace().count(),
        chars: text.chars().count(),
    }
}

/// Returns the `n` most frequent words.
///
/// # Panics
///
/// Panics if `n == 0`:
///
/// ```should_panic
/// textstats::top_words("a b", 0);
/// ```
pub fn top_words(text: &str, n: usize) -> Vec<(String, usize)> {
    assert!(n > 0, "n должно быть больше нуля");
    let mut map = std::collections::HashMap::new();
    for w in text.split_whitespace() {
        *map.entry(w.to_lowercase()).or_insert(0) += 1;
    }
    let mut v: Vec<_> = map.into_iter().collect();
    v.sort_by(|a, b| b.1.cmp(&a.1).then(a.0.cmp(&b.0)));
    v.truncate(n);
    v
}
```

The `Doc-tests` section of the `cargo test` output:

```text
   Doc-tests textstats

running 2 tests
test src\lib.rs - top_words (line 35) - should panic ... ok
test src\lib.rs - count (line 15) ... ok

test result: ok. 2 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.01s

all doctests ran in 0.78s; merged doctests compilation took 0.55s
```

A test is named after the file, the item and the line where the block starts. The last line appeared with the 2024 edition: rustdoc merges doc tests into one binary so it doesn't have to link each one separately, which noticeably speeds up large suites.

The example works with the crate from the outside, so it writes `textstats::count`, not `count`. Private functions aren't visible from a doc test.

## Block attributes

| Attribute | Behavior |
|---|---|
| no attribute | Compiled and run |
| `should_panic` | Must panic |
| `no_run` | Only compiled: network, files, an infinite loop |
| `compile_fail` | Must fail to compile |
| `ignore` | Not compiled at all; best avoided |
| `text` | Not Rust, not checked |

`compile_fail` is handy to pin down a type guarantee: for example, that a value can't be used after its ownership has been moved. The error code can be specified only on nightly, so on stable Rust the test passes on any compile error, including a typo. Keep such examples short.

## Hidden lines and ?

Lines starting with `# ` are compiled but not shown in the HTML. If an example uses `?`, it has to be wrapped in a function that returns `Result`:

```text
/// ```
/// # use std::error::Error;
/// # fn main() -> Result<(), Box<dyn Error>> {
/// let stats = textstats::count(&std::fs::read_to_string("notes.txt")?);
/// println!("{} слов", stats.words);
/// # Ok(())
/// # }
/// ```
```

This example reads a file that doesn't exist during testing, so in practice it gets `no_run`.

For brevity rustdoc understands another variant too: if the last line of the block is `Ok::<(), Box<dyn Error>>(())`, the `main` wrapper can be omitted.

## Doc tests and unit tests

A documentation example shows the user how to call a function and checks that the call works. Keep edge cases, tables of inputs and error checks in unit tests: nobody reads twenty `assert_eq!` lines in documentation.

```text
cargo test --doc              # only doc tests
cargo test --doc count        # doc tests whose name contains "count"
```

Doc tests run only for library crates. Examples in a binary crate's `main.rs` aren't checked.

## Common mistakes

Marking an example `ignore` because it doesn't compile. Usually a `use` or some data setup is missing; add them as hidden lines.

Writing `unwrap()` in examples for users. It gets copied into production code. Use `?` with a hidden wrapper.

Expecting doc tests to run on a binary crate. Move the code into `lib.rs`.

## Exercises

1. Add an `# Examples` section to a function in your project and run `cargo test --doc`.
2. Write a doc test with `compile_fail` showing that your type can't be cloned.
3. Rewrite an example that uses `unwrap()` to use `?` with a hidden `main` wrapper.

## Sources

- [The rustdoc book: Documentation tests](https://doc.rust-lang.org/rustdoc/write-documentation/documentation-tests.html)
- [The Rust Programming Language, 14.2. Publishing a Crate: Documentation Comments as Tests](https://doc.rust-lang.org/book/ch14-02-publishing-to-crates-io.html#documentation-comments-as-tests)
- [Rust Edition Guide: Rustdoc combined tests](https://doc.rust-lang.org/edition-guide/rust-2024/rustdoc-doctests.html)
