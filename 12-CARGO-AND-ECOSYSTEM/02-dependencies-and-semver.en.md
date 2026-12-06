---
id: dependencies-and-semver
type: lesson
title: "Dependencies and SemVer"
level: beginner
status: review
prerequisites: [packages-and-crates]
edition: 2024
source_hash: "a0d95e76e893"
---

# Dependencies and SemVer

The line `serde = "1.0"` in `Cargo.toml` doesn't mean "version 1.0" but "any version compatible with 1.0, that is from 1.0.0 up to but not including 2.0.0". Cargo picks a specific version, records it in `Cargo.lock`, and uses the same one on the next build. To rely on this with confidence, you need to understand semantic versioning and how Cargo interprets it.

## What you will learn

- Read version requirements: `"1.2"`, `"~1.2"`, `"=1.2.3"`, `">=1, <3"`.
- Understand what counts as a compatible change in Rust.
- Work with `Cargo.lock`: when to keep it in the repository and how to update it.
- Add dependencies from git, by path, and for development only.

## Version requirements

| Requirement | Allowed versions |
|---|---|
| `"1.2.3"` or `"^1.2.3"` | `>=1.2.3, <2.0.0` |
| `"1.2"` | `>=1.2.0, <2.0.0` |
| `"0.4.7"` | `>=0.4.7, <0.5.0` |
| `"0.0.3"` | only `0.0.3` |
| `"~1.2.3"` | `>=1.2.3, <1.3.0` |
| `"=1.2.3"` | only `1.2.3` |
| `">=1.4, <3"` | an explicit range |

For `0.x` versions, only versions with the same second number are compatible: `0.4` and `0.5` are incompatible. That's how the ecosystem lives until an API stabilizes.

## What a breaking change is

SemVer requires bumping the major version for any change that may break a user's build. In Rust there are more such changes than it seems. Examples: removing a public item, adding a field to a public struct without `#[non_exhaustive]`, adding a variant to a public enum, a new required trait method, raising the minimum Rust version in some projects. The Cargo reference has a detailed list. The `cargo-semver-checks` tool helps check this automatically.

## Cargo.lock

`Cargo.lock` pins the exact versions of the whole dependency tree. The rule:

- for applications and services, keep `Cargo.lock` in the repository: the build is reproducible;
- for libraries you can keep it too (the current Cargo documentation advises this), but library users don't see it: their build picks versions from the requirements in `Cargo.toml`.

```text
cargo update              # update everything within the requirements
cargo update -p serde     # update one dependency
cargo tree                # the dependency tree
cargo tree -d             # dependencies present in several versions
```

## Kinds of dependencies

```toml
[dependencies]
serde = { version = "1", features = ["derive"] }
regex = { version = "1.10", default-features = false, features = ["std"] }
my-utils = { path = "../my-utils" }
parser = { git = "https://github.com/example/parser", tag = "v0.3.0" }

[dev-dependencies]
proptest = "1"

[build-dependencies]
cc = "1"

[target.'cfg(windows)'.dependencies]
windows-sys = { version = "0.59", features = ["Win32_Foundation"] }
```

- `dev-dependencies` are needed only by tests, examples and benchmarks.
- `build-dependencies` are needed only by `build.rs`.
- Dependencies under `target.'cfg(...)'` are added only on matching platforms.
- `path` and `git` are convenient during development, but a crate with such dependencies can't be published on crates.io without a `version`.

It's easier to add dependencies with `cargo add serde --features derive`, which picks the current version and writes it to `Cargo.toml`.

## One dependency in two versions

If `a` requires `rand = "0.8"` and `b` requires `rand = "0.9"`, Cargo includes both versions. The program builds, but the types from them differ: `rand 0.8::Rng` and `rand 0.9::Rng` are two different traits. The error looks strange: "expected `StdRng`, found `StdRng`". `cargo tree -d` shows where the duplicates come from.

## Common mistakes

Specifying `"*"` as the version. crates.io won't accept such a crate, and the build becomes unpredictable.

Pinning an exact version (`"=1.2.3"`) in a library. Users won't be able to update the dependency even for a security fix.

Not updating `Cargo.lock` for months. Bug and vulnerability fixes pass you by; a regular `cargo update` and a `cargo audit` check solve this.

## Exercises

1. Run `cargo tree -d` in your project and find a dependency that appears in two versions.
2. Explain whether `0.4.12` satisfies the requirement `"0.4.7"`, and what about `0.5.0`?
3. Move `proptest` from `dependencies` to `dev-dependencies` and check that `cargo build --release` no longer builds it.

## Sources

- [The Cargo Book: Specifying Dependencies](https://doc.rust-lang.org/cargo/reference/specifying-dependencies.html)
- [The Cargo Book: SemVer Compatibility](https://doc.rust-lang.org/cargo/reference/semver.html)
- [The Cargo Book: Cargo.toml vs Cargo.lock](https://doc.rust-lang.org/cargo/guide/cargo-toml-vs-cargo-lock.html)
- [Semantic Versioning 2.0.0](https://semver.org/)
