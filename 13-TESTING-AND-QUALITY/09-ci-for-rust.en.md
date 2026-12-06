---
id: ci-for-rust
type: lesson
title: "CI for a Rust project"
level: intermediate
status: review
prerequisites: [clippy-lints, unit-tests, cargo-features]
edition: 2024
source_hash: "5e3e2f6d4c08"
---

# CI for a Rust project

Continuous integration (CI) runs checks on every commit and pull request: build, tests, formatting, lints. For Rust the set of checks is almost always the same; the details differ: which platforms, which compiler versions, which feature combinations. Below is a working GitHub Actions configuration with an explanation of every step.

## What you will learn

- Put together a set of checks for a Rust project.
- Write a GitHub Actions workflow with a platform matrix.
- Cache the build so CI doesn't compile dependencies from scratch.
- Check the MSRV, features and dependency vulnerabilities.

## The set of checks

| Check | Command | What it catches |
|---|---|---|
| Formatting | `cargo fmt --all --check` | Inconsistent style |
| Lints | `cargo clippy --all-targets --all-features -- -D warnings` | Bugs and unidiomatic code |
| Tests | `cargo test --all-features` | Broken behavior |
| Documentation | `cargo doc --no-deps` with `RUSTDOCFLAGS="-D warnings"` | Broken links in documentation |
| MSRV | `cargo +1.85 check` | Use of newer APIs |
| Features | `cargo check --no-default-features` | Code that builds only with all features |
| Vulnerabilities | `cargo audit` or `cargo deny check` | Dependencies with known vulnerabilities |

The first three run on every pull request. The rest can go into separate jobs so the fast checks report sooner.

## A GitHub Actions workflow

```yaml
# .github/workflows/ci.yml
name: CI

on:
  push:
    branches: [main]
  pull_request:

env:
  CARGO_TERM_COLOR: always

jobs:
  lint:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: dtolnay/rust-toolchain@stable
        with:
          components: rustfmt, clippy
      - uses: Swatinem/rust-cache@v2
      - run: cargo fmt --all --check
      - run: cargo clippy --workspace --all-targets --all-features -- -D warnings

  test:
    strategy:
      fail-fast: false
      matrix:
        os: [ubuntu-latest, windows-latest, macos-latest]
    runs-on: ${{ matrix.os }}
    steps:
      - uses: actions/checkout@v4
      - uses: dtolnay/rust-toolchain@stable
      - uses: Swatinem/rust-cache@v2
      - run: cargo test --workspace --all-features

  msrv:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: dtolnay/rust-toolchain@1.85
      - uses: Swatinem/rust-cache@v2
      - run: cargo check --workspace

  audit:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: EmbarkStudios/cargo-deny-action@v2
```

What matters here:

- `dtolnay/rust-toolchain` installs the given Rust version and components. The version is set in the ref name: `@stable`, `@nightly`, `@1.85`.
- `Swatinem/rust-cache` caches `~/.cargo` and `target/` between runs, keyed by `Cargo.lock`. Without the cache, every job recompiles all dependencies.
- `fail-fast: false` doesn't cancel the other platforms when one fails: you can see exactly where the problem is.
- `-D warnings` turns warnings into errors only in CI, not in the source code, as the lints lesson advises.

## Speed

The first build of a large project in CI takes minutes; a repeat build with the cache takes noticeably less. What else helps:

- `cargo nextest run` instead of `cargo test`: this third-party tool runs each test in its own process and is usually faster on large suites.
- The `lint` job can run before the others so no time is spent on the matrix if formatting is broken: `needs: lint`.
- `CARGO_INCREMENTAL=0` in CI: incremental compilation doesn't help with from-scratch builds and makes the cache bigger.

## The `rust-toolchain.toml` file

So that local development and CI use the same version, it's pinned at the project root:

```toml
# rust-toolchain.toml
[toolchain]
channel = "1.92"
components = ["rustfmt", "clippy"]
```

rustup reads this file automatically: `cargo build` in the project folder downloads the needed version itself. Updating the compiler becomes an ordinary commit that goes through CI.

## Common mistakes

Checking only `ubuntu-latest`. Paths with `\`, line ending differences and file system behavior surface on Windows only once users hit them.

Not caching the build. CI takes several times longer, and developers start skipping checks.

Keeping an application's `Cargo.lock` out of the repository. The CI build picks fresh dependency versions and fails for reasons unrelated to the change.

## Exercises

1. Add the workflow from the lesson to your repository and make sure all jobs pass.
2. Add a job that checks the build with `--no-default-features`.
3. Create `rust-toolchain.toml` and check that `rustup show` in the project folder shows the selected version.

## Sources

- [The Cargo Book: Continuous Integration](https://doc.rust-lang.org/cargo/guide/continuous-integration.html)
- [rustup book: Overrides, the toolchain file](https://rust-lang.github.io/rustup/overrides.html#the-toolchain-file)
- [GitHub Actions documentation](https://docs.github.com/actions)
- [cargo-deny](https://embarkstudios.github.io/cargo-deny/)
