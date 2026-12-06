---
id: profiles-and-build-config
type: lesson
title: "Build profiles and configuration"
level: intermediate
status: review
prerequisites: [packages-and-crates]
edition: 2024
source_hash: "c3ee161dc470"
---

# Build profiles and configuration

`cargo build` and `cargo build --release` differ not by magic but by profile: a set of compiler parameters. The `dev` profile chooses fast compilation and debug info, `release` chooses optimization. Both can be changed, and you can add your own. The second layer of configuration is the `.cargo/config.toml` file: rustc flags, the linker, command aliases.

## What you will learn

- Know the profile parameters and their defaults.
- Speed up the debug build by optimizing only the dependencies.
- Create a custom profile.
- Use `.cargo/config.toml` and environment variables.

## Default profiles

| Parameter | `dev` | `release` |
|---|---|---|
| `opt-level` | 0 | 3 |
| `debug` | `true` | `false` |
| `debug-assertions` | `true` | `false` |
| `overflow-checks` | `true` | `false` |
| `lto` | `false` | `false` |
| `incremental` | `true` | `false` |
| `codegen-units` | 256 | 16 |
| `panic` | `unwind` | `unwind` |

Tests use `dev` and benchmarks use `release` (through the `test` and `bench` profiles that inherit from them).

An important consequence: a `u8` overflow causes a panic in a debug build, but in release it silently wraps by default. `debug_assert!` doesn't run in release.

```rust
let x: u8 = 250;
let y = x.wrapping_add(10);
let checked = x.checked_add(10);
println!("{y} {checked:?}");
println!("debug_assertions: {}", cfg!(debug_assertions));
```

```output
4 None
debug_assertions: true
```

The check runs examples in the debug configuration, so `debug_assertions` is `true` here. The explicit `wrapping_add` and `checked_add` behave the same in any profile; rely on them when overflow is possible.

## Configuring profiles

```toml
# Debug build: your code unoptimized, dependencies optimized.
[profile.dev.package."*"]
opt-level = 2

# Release for production.
[profile.release]
lto = "thin"
codegen-units = 1
debug = "line-tables-only"   # readable backtraces without full debug info

# Custom profile: release with overflow checks.
[profile.release-checked]
inherits = "release"
overflow-checks = true
debug-assertions = true
```

A custom profile is selected with a flag: `cargo build --profile release-checked`, and the result goes to `target/release-checked/`.

The first block is a common technique for games and numeric programs: in an unoptimized debug build, dependencies like `image` or `nalgebra` run dozens of times slower, while your own code stays easy to debug.

## .cargo/config.toml

The file is looked up in the project folder and up the directory tree, and also in `~/.cargo/config.toml`.

```toml
[alias]
xtask = "run --package xtask --"
ci = "clippy --workspace --all-targets -- -D warnings"

[build]
rustflags = ["-C", "target-cpu=native"]

[target.x86_64-unknown-linux-gnu]
linker = "clang"
rustflags = ["-C", "link-arg=-fuse-ld=lld"]

[env]
APP_ENV = "dev"
```

`target-cpu=native` lets the compiler use every instruction set extension of the current processor. The program may fail to start on another machine, so this isn't done for distributed binaries.

The `RUSTFLAGS` environment variable overrides `build.rustflags`, and `CARGO_PROFILE_RELEASE_LTO=true` overrides a profile parameter. That's handy in CI, but months later nobody remembers why the local build behaves differently.

## Common mistakes

Measuring speed in a debug build. The difference from release can be dozens of times; do all measurements with `--release`.

Setting `panic = "abort"` in a library. A profile is set only by the root package: in dependencies, the profile settings from their `Cargo.toml` are ignored.

Putting `rustflags` in the repository's `.cargo/config.toml` and then being surprised that all dependencies were rebuilt. Changing flags invalidates the whole build cache.

## Exercises

1. Add `[profile.dev.package."*"] opt-level = 2` to a project with a heavy dependency and compare the running time of the debug build.
2. Create a `release-checked` profile and run the tests under it: `cargo test --profile release-checked`.
3. Make a `cargo ci` alias that runs Clippy and the tests.

## Sources

- [The Cargo Book: Profiles](https://doc.rust-lang.org/cargo/reference/profiles.html)
- [The Cargo Book: Configuration](https://doc.rust-lang.org/cargo/reference/config.html)
- [The Cargo Book: Environment Variables](https://doc.rust-lang.org/cargo/reference/environment-variables.html)
