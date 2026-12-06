---
id: how-rust-is-developed
type: lesson
title: "How Rust evolves: releases, editions, RFCs"
level: beginner
status: review
prerequisites: [what-is-rust]
edition: 2024
source_hash: "9870ea53fc27"
---

# How Rust evolves: releases, editions, RFCs

A new Rust version ships every six weeks, and code that compiled yesterday has to compile today. This lesson explains how the language changes without breaking existing programs and where to look for what changed.

## What you will learn

- Explain the difference between the stable, beta and nightly channels.
- Understand what an edition is and why crates of different editions work together.
- Find which compiler version stabilized a feature you need.
- Read an RFC and follow a feature from proposal to stable release.

## The release train

Rust ships on a train model. Every night a nightly build is made from the main branch. Every six weeks the current nightly becomes beta, and the previous beta becomes stable. Bugs found in beta are fixed during those six weeks; no new features are added there.

The compiler version is shown by `rustc --version`:

```console
$ rustc --version
rustc 1.100.1 (20ddd0171 2026-11-25)
```

Stable versions are numbered 1.x.y. The first digit has not changed since 2015: the Rust team promises backward compatibility within 1.x. If code compiles on one stable version, it will compile on the following ones. Exceptions are possible only for bugs in the compiler itself and for security problems, and they are announced in the release notes.

Unstable features are available only on nightly and are enabled with the `#![feature(...)]` attribute. On stable that attribute is error E0554. This is why libraries that want to work for everyone use only stable features.

## Editions

Backward compatibility gets in the way of syntax changes: a new keyword breaks code where that word was a variable name. Such changes go into editions: 2015, 2018, 2021 and 2024. The edition is chosen per crate in `Cargo.toml`:

```toml
[package]
name = "app"
version = "0.1.0"
edition = "2024"
```

A 2024 edition crate can depend on a 2015 edition crate and vice versa: the edition only affects how the compiler parses that crate's source, and after parsing all crates are lowered to the same internal representation. So the ecosystem does not split.

An example change: in the 2018 edition `async` and `await` became keywords. In a 2015 edition crate a variable can be named `async`; in 2018 it cannot. To refer to such a name from a newer edition, use the raw identifier `r#async`:

```rust
fn r#match(x: i32) -> bool {
    x > 0
}

println!("{}", r#match(5));
```

```output
true
```

Moving to a new edition is almost automatic: `cargo fix --edition` rewrites the code where needed, and then you change the `edition` field. What changed in each edition is listed in the appendix [Editions](../19-APPENDICES/editions/README.en.md).

## RFCs

Large changes to the language, the standard library and Cargo go through an RFC (Request for Comments). It is a document in the [rust-lang/rfcs](https://github.com/rust-lang/rfcs) repository: motivation, detailed design, drawbacks, alternatives and open questions. The discussion is public; the team responsible for the area makes the decision.

After an RFC is accepted, the feature is implemented behind a `#![feature(...)]` flag on nightly. A tracking issue is opened for it on GitHub. When the implementation has been tested in practice, the team votes on stabilization, and the feature lands in the next nightly and reaches stable 6–12 weeks later.

Small library changes (a new method on `Vec`, for example) follow a lighter process without a full RFC.

## Where to see what changed

- [The Rust blog](https://blog.rust-lang.org/) announces every stable release with the main changes.
- [RELEASES.md](https://github.com/rust-lang/rust/blob/master/RELEASES.md) is the full list of changes by version.
- In the standard library documentation every method shows, on the right, the version where it became stable, for example `1.80.0`.

If a library sets `rust-version = "1.75"` in `Cargo.toml`, that is its minimum supported Rust version (MSRV). Cargo refuses to build it with an older compiler and explains why.

## Common mistakes

Enabling a `#![feature(...)]` from an example on the internet and getting E0554 on stable. Check whether the feature is stabilized: often it is already in stable under another name or with slightly different syntax. If not, decide whether you are ready to depend on nightly.

Confusing the compiler version with the edition. The 2021 edition does not mean Rust from 2021: a recent compiler builds code of every edition, and new standard library methods are available in all of them.

Skipping future incompatibility warnings. Cargo prints them at the end of a build when a dependency uses something that will soon become an error. Update the dependency while it is still a warning, not an error.

## Exercises

1. Run `rustc --version` and find your version in [RELEASES.md](https://github.com/rust-lang/rust/blob/master/RELEASES.md). Write down two changes that concern the standard library.
2. Open the documentation for [`Option::is_some_and`](https://doc.rust-lang.org/std/option/enum.Option.html#method.is_some_and) and find the version it is stable since.
3. Create a crate with `edition = "2015"` and a variable `let async = 1;`. Build it, then change the edition to 2021. Which error does the compiler report?

## Sources

- [The Rust Programming Language, Appendix G: How Rust is Made and Nightly Rust](https://doc.rust-lang.org/book/appendix-07-nightly-rust.html)
- [The Rust Edition Guide](https://doc.rust-lang.org/edition-guide/)
- [The Rust RFC Book](https://rust-lang.github.io/rfcs/)
