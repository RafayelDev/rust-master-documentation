---
id: toolchains-and-components
type: lesson
title: "Toolchains and components: stable, beta, nightly"
level: beginner
status: review
prerequisites: [installing-rust]
edition: 2024
source_hash: "a7ac98d46800"
---

# Toolchains and components: stable, beta, nightly

A toolchain is the compiler, Cargo and the standard library of one version for one platform. rustup keeps several toolchains side by side and picks the right one for each project. That way one project builds on stable while another builds on nightly or on a specific older version.

## What you will learn

- Install nightly or a specific version and switch between toolchains.
- Pin the compiler version for a project with a `rust-toolchain.toml` file.
- Add components (rustfmt, Clippy, std sources) and target platforms.

## Installing and choosing a toolchain

```console
$ rustup toolchain install nightly
$ rustup toolchain install 1.80.0
$ rustup toolchain list
stable-x86_64-pc-windows-msvc (default)
nightly-x86_64-pc-windows-msvc
1.80.0-x86_64-pc-windows-msvc
```

A toolchain can be chosen for a single command with `+`:

```console
$ cargo +nightly build
$ cargo +1.80.0 check
```

This is handy for checking whether a library builds on its minimum supported Rust version (MSRV). To change the default toolchain, run `rustup default nightly`. For one directory there is `rustup override set nightly`; the binding is stored in rustup's settings on your machine and does not go into the repository.

## rust-toolchain.toml

To make every developer and CI build the project with one version, put a `rust-toolchain.toml` file at the project root:

```toml
[toolchain]
channel = "1.85.0"
components = ["rustfmt", "clippy"]
targets = ["wasm32-unknown-unknown"]
```

When the directory has such a file, rustup installs the listed toolchain on the first `cargo` call and uses it. The order of precedence is: `cargo +toolchain`, then the `RUSTUP_TOOLCHAIN` variable, then `override`, then `rust-toolchain.toml`, then the default toolchain.

Pin the version in applications where reproducibility matters. Libraries usually don't pin it; they state the minimum version in `Cargo.toml` with the `rust-version` field.

## Components

A component is a part of a toolchain that can be installed separately. A minimal install contains only `rustc`, `cargo` and `rust-std`:

```console
$ rustup component list --installed
cargo-x86_64-pc-windows-msvc
rust-std-x86_64-pc-windows-msvc
rustc-x86_64-pc-windows-msvc
```

Components you will often need:

| Component | What for |
|---|---|
| `rustfmt` | code formatting, `cargo fmt` |
| `clippy` | extra checks, `cargo clippy` |
| `rust-src` | standard library sources for rust-analyzer and for building std |
| `rust-analyzer` | the language server for editors that don't download it themselves |
| `llvm-tools` | coverage profiling and working with object files |
| `miri` (nightly) | an interpreter for finding undefined behavior |

Install them with `rustup component add rustfmt clippy`.

## Target platforms

To build a program for another platform you need the standard library for that platform:

```console
$ rustup target add wasm32-unknown-unknown
$ cargo build --target wasm32-unknown-unknown
```

Some platforms also need their own linker. The lesson Cross-compilation in the chapter [Cargo and the ecosystem](../12-CARGO-AND-ECOSYSTEM/README.en.md) covers this.

## Nightly: when you need it

Nightly is needed for unstable features (`#![feature(...)]`), for Miri and for some compiler flags such as `-Z`. For everyday development stable is enough. If you need a nightly feature, pin a specific date such as `nightly-2026-11-01`: nightly changes every day, and a build that passes today may fail tomorrow.

## Common mistakes

Running `rustup default nightly` for one experiment and forgetting about it. A month later code that works for you doesn't build for colleagues on stable. Use `cargo +nightly` for one-off commands.

Getting `error: 'cargo-clippy' is not installed` and deciding Clippy has to be downloaded separately. It is one command: `rustup component add clippy`.

Pinning a version in `rust-toolchain.toml` and never updating it. A year later the project builds with an old compiler while new dependency versions require a newer one. Update the pinned version together with the dependencies.

## Exercises

1. Install the `rustfmt` and `clippy` components and check them with `rustup component list --installed`.
2. Create `rust-toolchain.toml` with `channel = "stable"` and run `rustup show` in the project directory. What changed in the active because line?
3. Build a project with `cargo +1.80.0 check`. If the project uses newer features, which error does the old compiler report?

## Sources

- [The rustup book: Toolchains](https://rust-lang.github.io/rustup/concepts/toolchains.html)
- [The rustup book: Overrides](https://rust-lang.github.io/rustup/overrides.html)
- [The rustup book: Components](https://rust-lang.github.io/rustup/concepts/components.html)
