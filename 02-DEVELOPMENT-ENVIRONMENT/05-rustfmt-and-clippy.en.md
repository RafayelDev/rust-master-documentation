---
id: rustfmt-and-clippy
type: lesson
title: "rustfmt and Clippy"
level: beginner
status: review
prerequisites: [first-project, toolchains-and-components]
edition: 2024
source_hash: "8c042f81a332"
---

# rustfmt and Clippy

Rust projects don't argue about brace placement: rustfmt formats the code, and its style is accepted almost everywhere. Clippy is a collection of hundreds of extra checks (lints) that find bugs, redundant code and places where a more idiomatic form exists. Both tools are rustup components: `rustup component add rustfmt clippy`.

## What you will learn

- Format a project and check formatting in CI.
- Run Clippy, read a warning and decide whether to fix it or turn it off.
- Configure lint levels for the whole project in `Cargo.toml`.

## rustfmt

`cargo fmt` formats every file of the package in place. `cargo fmt --check` changes nothing; it prints the diff and exits with an error if the code is not formatted. This is the command that goes into CI.

Settings live in `rustfmt.toml` at the project root. Most projects do without it or change one or two options:

```toml
max_width = 100
edition = "2024"
```

If a fragment has to stay as it is, such as a hand-aligned table of numbers, mark it with an attribute:

```rust
#[rustfmt::skip]
const KERNEL: [[i32; 3]; 3] = [
    [ 0, -1,  0],
    [-1,  4, -1],
    [ 0, -1,  0],
];
println!("{}", KERNEL[1][1]);
```

```output
4
```

## Clippy

`cargo clippy` compiles the project and applies the Clippy lints to it. Here is a function Clippy has two remarks about:

```rust
fn describe(items: &Vec<String>) -> String {
    if items.len() == 0 {
        return String::from("пусто");
    }
    items.join(", ")
}

println!("{}", describe(&vec!["a".to_string(), "b".to_string()]));
```

```output
a, b
```

The code compiles and works. Clippy points out:

- `clippy::ptr_arg`: the `&Vec<String>` parameter is better written as `&[String]`. A slice accepts a vector, an array and part of a vector.
- `clippy::len_zero`: instead of `items.len() == 0` write `items.is_empty()`.

Every warning links to the lint's description in the [Clippy lints list](https://rust-lang.github.io/rust-clippy/master/index.html), with an explanation of why it is bad and an example. Clippy can fix some warnings by itself: `cargo clippy --fix`.

Lints are split into groups. Enabled by default are `correctness` (almost certainly a bug), `suspicious`, `style`, `complexity` and `perf`. The `pedantic`, `nursery` and `restriction` groups are off: their lints are stricter or more debatable, and you enable them selectively.

## Lint levels in Cargo.toml

Lint levels for the whole package are set in the `[lints]` table:

```toml
[lints.rust]
unsafe_code = "forbid"

[lints.clippy]
pedantic = { level = "warn", priority = -1 }
module_name_repetitions = "allow"
```

`priority = -1` on the group lets a single lint from that group be overridden by a line below it. In a workspace the table is written once under `[workspace.lints]`, and packages set `lints.workspace = true`.

A lint can be turned off in one place with an attribute. Always give the reason: in six months nobody will remember why it is there.

```rust
#[allow(clippy::too_many_arguments, reason = "повторяет сигнатуру функции из C API")]
fn draw(x: i32, y: i32, w: i32, h: i32, r: u8, g: u8, b: u8, a: u8) -> i32 {
    x + y + w + h + i32::from(r) + i32::from(g) + i32::from(b) + i32::from(a)
}
println!("{}", draw(1, 1, 1, 1, 1, 1, 1, 1));
```

```output
8
```

The `reason` field is supported in `allow`, `warn`, `deny` and `expect` attributes since Rust 1.81. The `#[expect(...)]` attribute from the same release works like `allow`, but itself warns when the lint no longer fires, so stale exceptions don't pile up.

## Common mistakes

Disabling a lint for the whole crate (`#![allow(clippy::...)]`) to avoid dealing with one spot. Disable it at the level of a function or an expression.

Enabling the whole `restriction` group. Its lints contradict each other; for example, some require an explicit `return` and others forbid it. Pick individual lints.

Not running `cargo fmt --check` in CI. Unformatted code then lands in the repository, and the next commit that goes through `cargo fmt` mixes formatting with real changes.

## Exercises

1. Break the formatting of a file (extra spaces, everything on one line) and run `cargo fmt --check`, then `cargo fmt`.
2. Fix the `describe` function according to both Clippy warnings. Check that `cargo clippy` reports nothing else.
3. Enable the `pedantic` group in `Cargo.toml` and run Clippy on your project. Which warnings would you fix and which would you turn off?

## Sources

- [rustfmt: Configuring Rustfmt](https://rust-lang.github.io/rustfmt/)
- [Clippy documentation](https://doc.rust-lang.org/clippy/)
- [Clippy lints list](https://rust-lang.github.io/rust-clippy/master/index.html)
- [The Cargo Book: lints](https://doc.rust-lang.org/cargo/reference/manifest.html#the-lints-section)
