---
id: clippy-lints
type: lesson
title: "Clippy lints and project rules"
level: intermediate
status: review
prerequisites: [rustfmt-and-clippy, workspaces]
edition: 2024
source_hash: "d70d6d96e501"
---

# Clippy lints and project rules

In the tools lesson, Clippy ran with its default settings. In a real project that's not enough: you need to decide which lint groups to enable, where to keep the settings, how to allow exceptions, and how to keep warnings from piling up. This lesson is about turning lints into team rules.

## What you will learn

- Tell Clippy's lint groups apart and pick the ones you need.
- Configure lints in `Cargo.toml` for a package and a workspace.
- Write exceptions with `#[expect]` and a reason.
- Use compiler lints together with Clippy.

## Lint groups

| Group | Default level | What it contains |
|---|---|---|
| `clippy::correctness` | deny | Almost certainly a bug |
| `clippy::suspicious` | warn | Most likely a bug |
| `clippy::style` | warn | Unidiomatic code |
| `clippy::complexity` | warn | Code that can be simplified |
| `clippy::perf` | warn | Unnecessary work |
| `clippy::pedantic` | allow | Strict rules, false positives happen |
| `clippy::restriction` | allow | Bans for special projects; enable one at a time |
| `clippy::nursery` | allow | New lints still being worked on |
| `clippy::cargo` | allow | `Cargo.toml` metadata |

The `restriction` group is never enabled as a whole: it contains mutually exclusive rules. Individual lints are taken from it, for example `clippy::unwrap_used` for service code or `clippy::print_stdout` for a library.

## Configuration in Cargo.toml

```toml
[workspace.lints.rust]
unsafe_code = "forbid"
missing_docs = "warn"
unused_must_use = "deny"

[workspace.lints.clippy]
pedantic = { level = "warn", priority = -1 }
module_name_repetitions = "allow"
must_use_candidate = "allow"
unwrap_used = "warn"
dbg_macro = "warn"
```

`priority = -1` applies the group before individual lints, so `module_name_repetitions = "allow"` overrides `pedantic`. In each workspace package the settings are included with the line `lints.workspace = true`.

Thresholds are set in `clippy.toml` at the root: for example, `too-many-arguments-threshold = 8` or `msrv = "1.85"`, so that Clippy doesn't suggest APIs newer than the minimum version.

## Exceptions with a reason

```rust
#![deny(unused_must_use)]

#[must_use = "результат проверки нужно обработать"]
fn validate(port: u16) -> Result<u16, String> {
    if port < 1024 { Err(format!("порт {port} зарезервирован")) } else { Ok(port) }
}

#[expect(clippy::needless_range_loop, reason = "индекс нужен для сообщения об ошибке")]
fn first_negative(v: &[i32]) -> Option<usize> {
    for i in 0..v.len() {
        if v[i] < 0 {
            return Some(i);
        }
    }
    None
}

fn main() {
    let _ = validate(80);
    println!("{:?}", validate(8080));
    println!("{:?}", first_negative(&[3, 1, -4]));
}
```

```output
Ok(8080)
Some(2)
```

`#[expect(...)]` (stable since Rust 1.81) differs from `#[allow(...)]` in that it reports when the lint stops firing: the exception won't outlive a fix to the code. The `reason` parameter explains to a future reader why it's needed. The `clippy::allow_attributes_without_reason` lint makes a reason mandatory.

Clippy lint attributes are written with the `clippy::` prefix. The compiler without Clippy skips them, so the example above builds with plain `rustc`.

## Compiler lints

Clippy doesn't replace `rustc` warnings, it complements them. Useful compiler lints that are off by default or worth tightening:

- `unused_must_use = "deny"` turns an ignored `Result` into an error. If you remove `let _ =` in the example above, the build stops with ``unused `Result` that must be used``.
- `unsafe_code = "forbid"` bans `unsafe` in the whole crate; `forbid` can't be lifted by an attribute further down in the code.
- `unreachable_pub` flags a `pub` that isn't actually visible outside the crate.
- `missing_debug_implementations` flags a public type without `Debug`.

## How not to drown in warnings

Enabling `pedantic` in an old project for everything at once gets you a thousand warnings nobody will fix. A working approach:

1. Enable the lint at `warn` and fix the existing places, or suppress them selectively with `#[expect]`.
2. In CI, run `cargo clippy --all-targets --all-features -- -D warnings`: new warnings fail the check.
3. When updating the compiler, deal with new warnings right away instead of postponing them.

`cargo clippy --fix` fixes some issues automatically; afterwards, review the changes and run the tests.

## Common mistakes

Writing `#![allow(clippy::all)]` to "remove the noise". Along with the noise go the `correctness` lints, which find real bugs.

Putting `#![deny(warnings)]` in a library's source code. A new compiler version adds a warning, and the crate stops building for users. Tighten warnings with a flag in CI, not in the code.

Suppressing a lint without a reason. A year later nobody remembers why there's an `allow`, and everyone is afraid to remove it.

## Exercises

1. Enable `pedantic` in your project, run `cargo clippy`, and pick three lints you'll turn off, with a justification.
2. Replace all `#[allow(...)]` in the project with `#[expect(..., reason = "...")]` and see which ones are no longer needed.
3. Add `unwrap_used = "warn"` and rewrite the places it finds to use error handling or `expect` with a clear message.

## Sources

- [Clippy Documentation](https://doc.rust-lang.org/clippy/)
- [Clippy Lints list](https://rust-lang.github.io/rust-clippy/master/index.html)
- [The Cargo Book: lints](https://doc.rust-lang.org/cargo/reference/manifest.html#the-lints-section)
- [The Rust Reference: Lint check attributes](https://doc.rust-lang.org/reference/attributes/diagnostics.html#lint-check-attributes)
- [The rustc book: Lints](https://doc.rust-lang.org/rustc/lints/index.html)
