---
id: rustdoc
type: lesson
title: "Documenting with rustdoc"
level: beginner
status: review
prerequisites: [comments-and-doc-comments, packages-and-crates]
edition: 2024
source_hash: "9d1746585fa2"
---

# Documenting with rustdoc

`cargo doc --open` builds HTML documentation from the `///` and `//!` comments in the code and opens it in a browser. It's the same format as on docs.rs: every published crate gets its documentation there automatically. Code examples in the comments are also compiled and run as tests, so the documentation doesn't fall behind the code.

## What you will learn

- Write documentation for a crate, a module and a function.
- Use the standard sections: Examples, Errors, Panics, Safety.
- Link to types with intra-doc links.
- Hide setup lines in examples and check that documentation is complete.

## A function comment

```rust
/// Parses a string like `"12:30"` into minutes since midnight.
///
/// Hours from 0 to 23, minutes from 0 to 59. To parse durations,
/// use [`parse_duration`].
///
/// # Errors
///
/// Returns [`TimeError::Format`] if the string has no `:`,
/// and [`TimeError::Range`] if the hours or minutes are out of range.
///
/// # Examples
///
/// ```
/// # use timekit::{parse_hhmm, TimeError};
/// assert_eq!(parse_hhmm("12:30"), Ok(750));
/// assert_eq!(parse_hhmm("25:00"), Err(TimeError::Range));
/// ```
pub fn parse_hhmm(s: &str) -> Result<u32, TimeError> {
    let (h, m) = s.split_once(':').ok_or(TimeError::Format)?;
    let h: u32 = h.parse().map_err(|_| TimeError::Format)?;
    let m: u32 = m.parse().map_err(|_| TimeError::Format)?;
    if h > 23 || m > 59 {
        return Err(TimeError::Range);
    }
    Ok(h * 60 + m)
}

/// Parses a duration like `"1h30m"`.
pub fn parse_duration(_s: &str) -> Option<u32> {
    None
}

/// A time parsing error.
#[derive(Debug, PartialEq)]
pub enum TimeError {
    /// The string is not in `HH:MM` format.
    Format,
    /// The value is out of the allowed range.
    Range,
}

fn main() {
    println!("{:?}", parse_hhmm("12:30"));
}
```

```output
Ok(750)
```

The first line of the comment shows up in lists and search, so it should be a complete sentence. Then come details and sections with `#` headings. Their names are established across the ecosystem and are written in English even in documentation in another language: that's how tools and readers find them.

| Section | When it's needed |
|---|---|
| `# Examples` | Almost always |
| `# Errors` | The function returns `Result` |
| `# Panics` | The function can panic |
| `# Safety` | The function is `unsafe`: which conditions the caller must uphold |

## Links and hidden lines

A link in square brackets with a path in backticks, like ``[`TimeError::Format`]``, is an intra-doc link. rustdoc finds the item itself and checks that it exists; a broken link produces a `rustdoc::broken_intra_doc_links` warning.

Example lines starting with `# ` are compiled but not shown to the reader. Usually this hides `use` lines and data setup. An example with `?` must return `Result`, and a hidden wrapper does that:

```text
/// ```
/// # fn main() -> Result<(), Box<dyn std::error::Error>> {
/// let n: u32 = "42".parse()?;
/// # Ok(())
/// # }
/// ```
```

## Crate and module documentation

`//!` documents the item it's inside: at the top of `lib.rs`, the whole crate. That's where you write why the crate exists, a short example and an overview of the modules. It's convenient to keep the text in the README and include it: `#![doc = include_str!("../README.md")]`, and then the README examples are checked too.

A lint checks that documentation is complete:

<!-- editorial: ignore-reason an inner crate attribute only makes sense at the top of lib.rs -->

```rust,ignore
#![warn(missing_docs)]
```

With it, every public item without a comment produces a warning.

## Useful flags

```text
cargo doc --open                 # build and open
cargo doc --no-deps              # without dependency docs
cargo test --doc                 # only the documentation examples
cargo doc --document-private-items
```

To show feature-gated items in the documentation, docs.rs reads `[package.metadata.docs.rs]` in `Cargo.toml`, for example `all-features = true`.

## Common mistakes

Restating the signature: "Takes a `&str` and returns a `Result`". The reader sees that already. Write what the types don't show: the input format, edge cases, cost.

Marking an example `ignore` because the data setup is awkward. Hide the setup with `# ` lines, and the example stays checked.

Leaving links like `[TimeError]` to items that were later renamed. Enable `#![deny(rustdoc::broken_intra_doc_links)]` and run `cargo doc` in CI.

## Exercises

1. Add `#![warn(missing_docs)]` to your crate and fix all the warnings.
2. For a function returning `Result`, write `# Errors` and `# Examples` sections with an example that uses `?`.
3. Include the README in the crate documentation with `include_str!` and run `cargo test --doc`.

## Sources

- [The rustdoc book](https://doc.rust-lang.org/rustdoc/)
- [The rustdoc book: Documentation tests](https://doc.rust-lang.org/rustdoc/write-documentation/documentation-tests.html)
- [The rustdoc book: Linking to items by name](https://doc.rust-lang.org/rustdoc/write-documentation/linking-to-items-by-name.html)
- [Rust API Guidelines: Documentation](https://rust-lang.github.io/api-guidelines/documentation.html)
