---
id: integration-tests
type: lesson
title: "Integration tests"
level: beginner
status: review
prerequisites: [unit-tests, packages-and-crates]
edition: 2024
source_hash: "8b167cf51aee"
---

# Integration tests

Files in the `tests/` folder next to `src/` are integration tests. Cargo compiles each such file as a separate crate that uses your library the same way an outside user would: only the public API is visible. Where a unit test checks a function from the inside, an integration test checks that the public parts add up to a working scenario.

## What you will learn

- Create integration tests in `tests/`.
- Share common code between test files.
- Use test data from files.
- Test executables, not just the library.

## An example package

The `textstats` library counts lines, words and the most frequent words:

```text
textstats/
├── Cargo.toml
├── src/
│   └── lib.rs
└── tests/
    ├── api.rs            # a separate test crate
    ├── common/
    │   └── mod.rs        # shared code, not a test crate
    └── data/
        └── sample.txt
```

`src/lib.rs` (without documentation, which the next lesson covers):

```rust
#[derive(Debug, PartialEq)]
pub struct Stats {
    pub lines: usize,
    pub words: usize,
    pub chars: usize,
}

pub fn count(text: &str) -> Stats {
    Stats {
        lines: text.lines().count(),
        words: text.split_whitespace().count(),
        chars: text.chars().count(),
    }
}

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

`tests/common/mod.rs`:

<!-- editorial: ignore-reason the CARGO_MANIFEST_DIR variable is set only when building through Cargo -->

```rust,ignore
use std::path::PathBuf;

/// Path to a file in tests/data.
pub fn fixture(name: &str) -> PathBuf {
    PathBuf::from(env!("CARGO_MANIFEST_DIR")).join("tests/data").join(name)
}
```

`tests/api.rs`:

<!-- editorial: ignore-reason the test crate uses the textstats library, which doesn't exist when a single block is checked -->

```rust,ignore
mod common;

use textstats::{count, top_words, Stats};

#[test]
fn counts_fixture_file() {
    let text = std::fs::read_to_string(common::fixture("sample.txt")).unwrap();
    assert_eq!(count(&text), Stats { lines: 3, words: 6, chars: 25 });
}

#[test]
fn top_words_are_sorted_by_frequency() {
    let text = std::fs::read_to_string(common::fixture("sample.txt")).unwrap();
    let top = top_words(&text, 2);
    assert_eq!(top, vec![("три".to_string(), 3), ("два".to_string(), 2)]);
}
```

The contents of `tests/data/sample.txt` are three lines: "один два три", "два три", "три".

The output of `cargo test` (binary paths shortened):

```text
     Running unittests src\lib.rs (target\debug\...\textstats-4472f325edc6024e.exe)

running 0 tests

test result: ok. 0 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.00s

     Running tests\api.rs (target\debug\...\api-184bad6754436d15.exe)

running 2 tests
test counts_fixture_file ... ok
test top_words_are_sorted_by_frequency ... ok

test result: ok. 2 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.00s
```

Cargo runs, in turn, the library's unit tests, each file from `tests/`, and the documentation tests. Each group is a separate binary.

## Why common/mod.rs and not common.rs

Every `.rs` file directly in `tests/` becomes a test crate. A `tests/common.rs` file would show up in the output as a separate group with zero tests. Files in subfolders don't count as crates, so shared code goes into `tests/common/mod.rs` and is included with `mod common;` in each test file that needs it.

## Paths and data

`env!("CARGO_MANIFEST_DIR")` is the folder with the package's `Cargo.toml` at compile time. Paths built from it work from any current directory, while a relative path `"tests/data/sample.txt"` depends on where `cargo test` was started.

If a test creates files, write them to a temporary directory: the `tempfile` crate creates a unique folder and deletes it when the object goes out of scope. That way parallel tests don't interfere with each other.

## Testing an executable

For a package with `src/main.rs`, Cargo sets the `CARGO_BIN_EXE_<name>` variable in integration tests with the path to the built binary:

<!-- editorial: ignore-reason the CARGO_BIN_EXE_textstats variable exists only in integration tests of a package with an executable -->

```rust,ignore
use std::process::Command;

#[test]
fn prints_usage_without_args() {
    let out = Command::new(env!("CARGO_BIN_EXE_textstats")).output().unwrap();
    assert!(!out.status.success());
    assert!(String::from_utf8_lossy(&out.stderr).contains("usage"));
}
```

For more convenient output checks there are the `assert_cmd` and `snapbox` crates.

## Common mistakes

Trying to write integration tests for a package with only `main.rs`. A test crate can't import functions from a binary crate; move the logic into `lib.rs`.

Putting shared code in `tests/common.rs`. An extra "running 0 tests" group appears in the output, and unused functions produce warnings in every test crate.

Creating many small files in `tests/`. Each file is linked separately, and on a large project this noticeably slows down `cargo test`. A single `tests/integration/main.rs` with modules is often more convenient.

## Exercises

1. Create the package from the example, add a third test for an empty file, and run `cargo test --test api`.
2. Move `fixture` into `tests/common.rs` and see how the output changes.
3. Add a `src/main.rs` that prints the statistics of the file given in the arguments, and a test using `CARGO_BIN_EXE_textstats`.

## Sources

- [The Rust Programming Language, 11.3. Test Organization](https://doc.rust-lang.org/book/ch11-03-test-organization.html)
- [The Cargo Book: Cargo Targets, Integration tests](https://doc.rust-lang.org/cargo/reference/cargo-targets.html#integration-tests)
- [The Cargo Book: Environment variables Cargo sets for crates](https://doc.rust-lang.org/cargo/reference/environment-variables.html#environment-variables-cargo-sets-for-crates)
