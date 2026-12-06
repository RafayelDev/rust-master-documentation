---
id: workspaces
type: lesson
title: "Workspaces"
level: intermediate
status: review
prerequisites: [packages-and-crates, dependencies-and-semver]
edition: 2024
source_hash: "241fb755730d"
---

# Workspaces

A workspace groups several packages with a shared `Cargo.lock` and a shared `target/` folder. A dependency used by five crates is built once, and `cargo test` at the root checks everything at once. Almost all large Rust projects are organized this way: `rustc` itself, Tokio, Bevy.

## What you will learn

- Create a workspace with several packages.
- Inherit dependency versions and metadata from the root.
- Run commands for one package or for all of them.
- Decide when to split a project into crates.

## Structure

```text
shop/
├── Cargo.toml          # workspace root
├── Cargo.lock          # one for the whole workspace
├── target/             # one build folder
└── crates/
    ├── shop-core/      # domain logic, no I/O
    ├── shop-db/        # storage, depends on shop-core
    └── shop-api/       # HTTP server, depends on both
```

The root `Cargo.toml`:

```toml
[workspace]
resolver = "3"
members = ["crates/*"]

[workspace.package]
edition = "2024"
license = "MIT OR Apache-2.0"
rust-version = "1.85"

[workspace.dependencies]
serde = { version = "1", features = ["derive"] }
tokio = { version = "1", features = ["rt-multi-thread", "macros"] }
shop-core = { path = "crates/shop-core" }

[workspace.lints.rust]
unsafe_code = "forbid"
```

`crates/shop-db/Cargo.toml` inherits the settings:

```toml
[package]
name = "shop-db"
version = "0.1.0"
edition.workspace = true
license.workspace = true

[dependencies]
shop-core.workspace = true
serde.workspace = true

[lints]
workspace = true
```

The `serde` version is written in one place. A package can add features on top of the inherited ones: `serde = { workspace = true, features = ["rc"] }`.

## Commands

```text
cargo build                     # all packages (or default-members)
cargo test -p shop-core         # one package
cargo run -p shop-api           # an executable from a specific package
cargo test --workspace          # all, even if the root is itself a package
cargo check --workspace --exclude shop-api
```

If the root `Cargo.toml` also has a `[package]`, it's called the root package, and commands without `-p` apply to it. `default-members = ["crates/shop-api"]` sets the packages for commands without flags.

## Why split into crates

Splitting into crates makes sense when the boundary already exists in the architecture:

- Visibility. `pub(crate)` hides details inside the crate, and `shop-api` physically can't reach into the internals of `shop-db`.
- Build speed. A crate is the unit of compilation. A change in `shop-api` doesn't recompile `shop-core`, and independent crates build in parallel.
- Dependencies. `shop-core` without Tokio and database drivers is easier to test and reuse.

The flip side: each new crate adds a `Cargo.toml`, a public API and linking time. Five crates of a hundred lines each are worse than one of five hundred.

## Common mistakes

Specifying dependency versions in each package separately. Six months later `serde` shows up with three different requirements, and `cargo update` behaves unpredictably. Keep versions in `[workspace.dependencies]`.

Creating a cyclic dependency between crates. Cargo won't allow it; usually it's a sign that a shared type should move into a third crate.

Forgetting `resolver`. In a workspace it's set at the root. For edition 2024 the default is resolver 3, but in a virtual workspace (no `[package]`) you have to specify it explicitly, otherwise Cargo prints a warning.

## Exercises

1. Split your project into a `-core` crate and a binary crate in one workspace.
2. Move all shared dependencies into `[workspace.dependencies]`.
3. Change a file in the binary crate and see in the `cargo build` output which crates were recompiled.

## Sources

- [The Cargo Book: Workspaces](https://doc.rust-lang.org/cargo/reference/workspaces.html)
- [The Rust Programming Language, 14.3. Cargo Workspaces](https://doc.rust-lang.org/book/ch14-03-cargo-workspaces.html)
- [The Cargo Book: Dependency Resolution](https://doc.rust-lang.org/cargo/reference/resolver.html)
