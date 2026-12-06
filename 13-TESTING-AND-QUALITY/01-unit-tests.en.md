---
id: unit-tests
type: lesson
title: "Unit tests"
level: beginner
status: review
prerequisites: [functions, modules-and-paths, panic]
edition: 2024
source_hash: "8dd4fa4211ce"
---

# Unit tests

A test in Rust is a function with the `#[test]` attribute. `cargo test` builds a separate test binary that runs all such functions instead of `main`, each in its own thread. A test fails if it panics. Unit tests are written in the same file as the code, so they can see private functions.

## What you will learn

- Write tests in a `#[cfg(test)]` module.
- Check results with the `assert!`, `assert_eq!` and `assert_ne!` macros.
- Test for a panic and return `Result` from a test.
- Run individual tests, skip slow ones and see their output.

## A module with tests

```rust
/// Turns a title into a URL segment: "Hello, World!" -> "hello-world".
pub fn slugify(title: &str) -> String {
    let mut out = String::new();
    let mut dash = false;
    for c in title.chars() {
        if c.is_alphanumeric() {
            out.extend(c.to_lowercase());
            dash = false;
        } else if !dash && !out.is_empty() {
            out.push('-');
            dash = true;
        }
    }
    if out.ends_with('-') {
        out.pop();
    }
    out
}

fn main() {
    println!("{}", slugify("Hello, World!"));
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn lowercases_and_joins_words() {
        assert_eq!(slugify("Hello, World!"), "hello-world");
    }

    #[test]
    fn collapses_separators() {
        assert_eq!(slugify("a  --  b"), "a-b");
    }

    #[test]
    fn keeps_cyrillic() {
        assert_eq!(slugify("Привет, Rust"), "привет-rust");
    }

    #[test]
    fn empty_input_gives_empty_slug() {
        assert!(slugify("!!!").is_empty());
    }

    #[test]
    #[should_panic(expected = "index out of bounds")]
    fn indexing_past_end_panics() {
        let v: Vec<u8> = Vec::new();
        let _ = v[0];
    }

    #[test]
    #[ignore = "долгий тест, запускайте с --ignored"]
    fn huge_input() {
        let s = "ab ".repeat(10_000_000);
        assert!(slugify(&s).len() > 0);
    }
}
```

```output
hello-world
```

`#[cfg(test)]` compiles the module only under `cargo test`: a normal build contains no tests, and their dependencies don't end up in the binary. `use super::*` gives the test module everything from its parent, including private items.

The test binary's output for this file:

```text
running 6 tests
test tests::huge_input ... ignored, долгий тест, запускайте с --ignored
test tests::collapses_separators ... ok
test tests::empty_input_gives_empty_slug ... ok
test tests::keeps_cyrillic ... ok
test tests::lowercases_and_joins_words ... ok
test tests::indexing_past_end_panics - should panic ... ok

test result: ok. 5 passed; 0 failed; 1 ignored; 0 measured; 0 filtered out; finished in 0.00s
```

The order of the lines changes from run to run: the tests run in parallel.

## A failure message

If `collapses_separators` expected `"a--b"`, the test would fail like this:

```text
---- tests::collapses_separators stdout ----

thread 'tests::collapses_separators' (18992) panicked at slug_fail.rs:35:9:
assertion `left == right` failed
  left: "a-b"
 right: "a--b"
```

`assert_eq!` prints both values with `Debug`, so the compared types must implement `Debug` and `PartialEq`. A third argument adds an explanation: `assert_eq!(got, want, "вход: {input:?}")`. It's especially useful when the checks run in a loop over a table of cases.

## A test that returns Result

Inside a test you can use `?` if the test returns `Result`:

```rust
fn parse_port(s: &str) -> Result<u16, std::num::ParseIntError> {
    s.trim().parse()
}

#[test]
fn parses_port_with_spaces() -> Result<(), std::num::ParseIntError> {
    assert_eq!(parse_port(" 8080 ")?, 8080);
    Ok(())
}

fn main() {
    println!("{:?}", parse_port("8080"));
}
```

```output
Ok(8080)
```

An `Err` from such a test counts as a failure. Such a test can't be combined with `#[should_panic]`.

## Controlling the run

```text
cargo test                         # all tests
cargo test slugify                 # tests whose name contains "slugify"
cargo test -- --ignored            # only those marked #[ignore]
cargo test -- --nocapture          # show println! output from tests
cargo test -- --test-threads=1     # one at a time
cargo test --lib                   # only the library unit tests
```

Arguments after `--` go to the test binary, not to Cargo. By default, `println!` output from passing tests is hidden; output from failing ones is shown.

## Common mistakes

Tests that depend on each other through a shared file or global state. They pass one at a time and fail together, because they run in parallel. Use temporary directories with unique names or separate state per test.

`#[should_panic]` without `expected`. The test passes on any panic, including a completely different bug. Specify part of the message.

Testing private details that change with every refactoring. A unit test is handy for a complex internal function, but check the main behavior through the public API.

## Exercises

1. Write a function `is_palindrome(&str) -> bool` that ignores case and spaces, plus five tests for it, including an empty string and Cyrillic text.
2. Make one test fail and read the `assert_eq!` message. Add a third argument with an explanation.
3. Rewrite a test that uses `unwrap()` into a test that returns `Result`.

## Sources

- [The Rust Programming Language, 11.1. How to Write Tests](https://doc.rust-lang.org/book/ch11-01-writing-tests.html)
- [The Rust Programming Language, 11.2. Controlling How Tests Are Run](https://doc.rust-lang.org/book/ch11-02-running-tests.html)
- [The Rust Reference: Testing attributes](https://doc.rust-lang.org/reference/attributes/testing.html)
