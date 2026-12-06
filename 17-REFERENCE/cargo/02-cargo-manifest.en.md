---
id: cargo-manifest
type: reference
title: "Cargo.toml fields"
status: review
source_hash: "1ce402ee10bf"
---

# Cargo.toml fields

The manifest sections and fields you meet most often. The full list is in the [Cargo reference](https://doc.rust-lang.org/cargo/reference/manifest.html). Explanations are in the lessons ["Packages, crates and modules"](../../12-CARGO-AND-ECOSYSTEM/01-packages-and-crates.en.md) and ["Dependencies and SemVer"](../../12-CARGO-AND-ECOSYSTEM/02-dependencies-and-semver.en.md).

## A full example

```toml
[package]
name = "textstats"
version = "0.3.1"
edition = "2024"
rust-version = "1.85"
description = "Word and line statistics for text files"
license = "MIT OR Apache-2.0"
repository = "https://github.com/example/textstats"
readme = "README.md"
keywords = ["text", "statistics", "cli"]
categories = ["command-line-utilities", "text-processing"]
exclude = ["tests/fixtures/big/*"]

[lib]
name = "textstats"
path = "src/lib.rs"

[[bin]]
name = "tstat"
path = "src/main.rs"

[dependencies]
serde = { version = "1", features = ["derive"] }
memchr = "2.7"
rayon = { version = "1", optional = true }
local-utils = { path = "../local-utils" }
patched = { git = "https://github.com/example/patched", rev = "a1b2c3d" }

[dev-dependencies]
proptest = "1"

[build-dependencies]
cc = "1"

[target.'cfg(windows)'.dependencies]
windows-sys = { version = "0.59", features = ["Win32_System_Console"] }

[features]
default = ["parallel"]
parallel = ["dep:rayon"]

[profile.release]
lto = "thin"
codegen-units = 1
panic = "abort"
strip = "symbols"

[profile.dev.package."*"]
opt-level = 2

[lints.rust]
unsafe_code = "forbid"

[lints.clippy]
pedantic = { level = "warn", priority = -1 }
```

## [package]

| Field | Meaning |
|---|---|
| `name` | The package name: Latin letters, digits, `-`, `_`. In code `-` becomes `_` |
| `version` | A SemVer version: `MAJOR.MINOR.PATCH` |
| `edition` | The language edition: `2015`, `2018`, `2021`, `2024` |
| `rust-version` | The minimum Rust version (MSRV). Cargo refuses to build on an older one |
| `description`, `license`, `repository` | Required for publishing on crates.io (`license` or `license-file`) |
| `readme`, `homepage`, `documentation`, `keywords`, `categories` | Metadata for the crates.io page |
| `include`, `exclude` | Which files go into the published archive |
| `publish = false` | Prevent accidental publishing |
| `build = "build.rs"` | The build script (`build.rs` by default, if the file exists) |
| `links = "z"` | The name of the native library the package links to; only one package in the graph may link it |
| `autobins`, `autoexamples`, `autotests` | Turn off automatic target discovery in `src/bin`, `examples`, `tests` |

## Targets: [lib], [[bin]], [[example]], [[test]], [[bench]]

| Field | Meaning |
|---|---|
| `name` | The target name |
| `path` | The root file |
| `crate-type` | For `[lib]`: `lib`, `rlib`, `cdylib`, `staticlib`, `dylib`, `proc-macro` |
| `proc-macro = true` | A procedural macro library |
| `required-features` | The target builds only if these features are enabled |
| `test`, `doctest`, `bench`, `harness` | Control of the target's tests; `harness = false` for Criterion and custom runners |

## Dependencies

| Form | Meaning |
|---|---|
| `"1.2"` | Same as `"^1.2"`: compatible versions `>=1.2.0, <2.0.0` |
| `"~1.2.3"` | `>=1.2.3, <1.3.0` |
| `"=1.2.3"` | Exactly this version |
| `">=1.2, <1.5"` | An explicit range |
| `{ version, features, default-features = false }` | Choosing the dependency's features |
| `{ optional = true }` | The dependency is enabled only through a feature |
| `{ path = "..." }` | A local directory |
| `{ git = "...", branch / tag / rev }` | A Git repository |
| `{ workspace = true }` | Take the description from `[workspace.dependencies]` |
| `package = "real-name"` | Rename the dependency in code |

Sections: `[dependencies]`, `[dev-dependencies]` (tests, examples, benchmarks), `[build-dependencies]` (`build.rs`), `[target.'cfg(...)'.dependencies]` (only for a platform).

## [features]

| Entry | Meaning |
|---|---|
| `default = ["a"]` | Features enabled by default |
| `a = ["b", "c"]` | Feature `a` enables `b` and `c` |
| `a = ["dep:x"]` | Enables the optional dependency `x` without creating a feature of the same name |
| `a = ["x/feat"]` | Enables feature `feat` of dependency `x` (and `x` itself if it's optional) |
| `a = ["x?/feat"]` | Enables `feat` of `x` only if `x` is already enabled |

## [profile.*]

| Field | `dev` | `release` | Meaning |
|---|---|---|---|
| `opt-level` | `0` | `3` | `0`–`3`, `"s"`, `"z"` (size) |
| `debug` | `true` | `false` | Debug info: `false`, `"line-tables-only"`, `"limited"`, `true` |
| `debug-assertions` | `true` | `false` | `debug_assert!` and checks in std |
| `overflow-checks` | `true` | `false` | Panic on integer overflow |
| `lto` | `false` | `false` | `false`, `"thin"`, `true` (`"fat"`), `"off"` |
| `codegen-units` | `256` | `16` | Fewer means better optimization and slower builds |
| `panic` | `"unwind"` | `"unwind"` | `"abort"` means smaller size, and panics can't be caught |
| `incremental` | `true` | `false` | Incremental compilation |
| `strip` | `"none"` | `"debuginfo"` | `"none"`, `"debuginfo"`, `"symbols"` |

In `release`, debug info is stripped by default as long as `debug` isn't turned on (Cargo 1.77 and later). Custom profiles: `[profile.bench-fast]` with `inherits = "release"`.

## [workspace]

```toml
[workspace]
members = ["crates/*"]
exclude = ["crates/experimental"]
resolver = "3"

[workspace.package]
version = "0.3.1"
edition = "2024"

[workspace.dependencies]
serde = { version = "1", features = ["derive"] }

[workspace.lints.clippy]
unwrap_used = "warn"
```

In a member package: `version.workspace = true`, `serde = { workspace = true }`, `[lints] workspace = true`. More: the lesson ["Workspaces"](../../12-CARGO-AND-ECOSYSTEM/04-workspaces.en.md).

## Other sections

| Section | Purpose |
|---|---|
| `[lints.rust]`, `[lints.clippy]`, `[lints.rustdoc]` | Warning levels for the package |
| `[patch.crates-io]` | Replace a registry crate with a local copy or a Git branch across the whole graph |
| `[badges]` | Deprecated; crates.io no longer shows it |
| `[package.metadata.*]` | Arbitrary data for third-party tools; Cargo ignores it |

## Sources

- [The Cargo Book: The Manifest Format](https://doc.rust-lang.org/cargo/reference/manifest.html)
- [The Cargo Book: Specifying Dependencies](https://doc.rust-lang.org/cargo/reference/specifying-dependencies.html)
- [The Cargo Book: Features](https://doc.rust-lang.org/cargo/reference/features.html)
- [The Cargo Book: Profiles](https://doc.rust-lang.org/cargo/reference/profiles.html)
