---
id: publishing
type: lesson
title: "Publishing to crates.io"
level: intermediate
status: review
prerequisites: [dependencies-and-semver, rustdoc]
edition: 2024
source_hash: "8aff767763a2"
---

# Publishing to crates.io

`cargo publish` packs the crate into a `.crate` archive, checks that it builds from that archive, and uploads it to crates.io. A published version can't be deleted or changed, only yanked. So before the first publish, check the metadata, the archive contents and the version number.

## What you will learn

- Fill in the metadata crates.io requires.
- Check the package contents before uploading.
- Release new versions and yank bad ones.
- Specify the minimum Rust version.

## Metadata

```toml
[package]
name = "timekit"
version = "0.1.0"
edition = "2024"
rust-version = "1.85"
description = "Разбор и форматирование времени суток без выделения памяти"
license = "MIT OR Apache-2.0"
repository = "https://github.com/example/timekit"
readme = "README.md"
keywords = ["time", "parser", "no-std"]
categories = ["date-and-time", "parser-implementations", "no-std"]
include = ["src/**/*", "README.md", "LICENSE-*"]
```

`description` and `license` (or `license-file`) are required. The rest helps people find the crate: `keywords` is up to five words, `categories` come from the list on crates.io. The dual license `MIT OR Apache-2.0` is a Rust ecosystem convention; the language itself and most popular crates use it.

`include` or `exclude` decide what goes into the archive. Without them, everything not ignored by git goes in, including hundreds of megabytes of test data. The crates.io limit is 10 MB per archive.

## Checking before upload

```text
cargo package --list          # which files go into the archive
cargo publish --dry-run       # build from the archive without uploading
cargo login                   # once: a token from crates.io/settings/tokens
cargo publish
```

`--dry-run` catches typical mistakes: a `path` dependency without `version`, a file referenced by `include_str!` but excluded from the archive, uncommitted changes (Cargo refuses to publish a dirty working tree without `--allow-dirty`).

## Versions and yanking

Each publish needs a new version number following the SemVer rules from the dependencies lesson. For an unstable API use `0.x`: going from `0.3` to `0.4` counts as incompatible.

```text
cargo yank --version 0.3.1         # yank
cargo yank --version 0.3.1 --undo  # undo the yank
```

Yanking doesn't delete the version. Projects with a `Cargo.lock` that already records it keep building, but new projects won't select it. It's a tool for versions with a serious bug, not for fixing typos in the README.

If a secret accidentally ended up in a published archive, consider it compromised and revoke the secret itself; removing a version from crates.io is possible only by contacting the site's team.

## rust-version

`rust-version = "1.85"` declares the minimum supported compiler version (MSRV). Cargo with an older rustc refuses to build the crate with a clear message instead of a cryptic compile error. Many projects consider raising the MSRV acceptable in a minor release, but note it in the CHANGELOG.

## Common mistakes

Publishing `1.0.0` as the first version. After `1.0`, every incompatible change requires `2.0`, and in the first months the API changes often.

Not checking `cargo package --list`. `.env` files, database dumps and large fixtures end up in the archive.

Squatting a name with an empty crate "for the future". crates.io policies forbid such name squatting, and empty crates may be handed to others.

## Exercises

1. Run `cargo package --list` for your crate and add `include` so only the needed files stay in the archive.
2. Run `cargo publish --dry-run` and fix every issue.
3. Set `rust-version` and check the build on that version: `cargo +1.85 check`.

## Sources

- [The Cargo Book: Publishing on crates.io](https://doc.rust-lang.org/cargo/reference/publishing.html)
- [The Cargo Book: The Manifest Format](https://doc.rust-lang.org/cargo/reference/manifest.html)
- [The Cargo Book: rust-version](https://doc.rust-lang.org/cargo/reference/rust-version.html)
- [crates.io: Usage Policy](https://crates.io/policies)
