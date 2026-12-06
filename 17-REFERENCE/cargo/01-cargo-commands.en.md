---
id: cargo-commands
type: reference
title: "Cargo commands"
status: review
source_hash: "e9db3e61bd4c"
---

# Cargo commands

The Cargo commands you meet in everyday work, with their useful flags. Help for any command: `cargo help <command>` or `cargo <command> --help`. For the concepts themselves, see the chapter ["Cargo and the ecosystem"](../../12-CARGO-AND-ECOSYSTEM/README.en.md).

## Project

| Command | What it does |
|---|---|
| `cargo new name` | A new package with an executable in a new directory. `--lib` for a library |
| `cargo init` | The same in the current directory |
| `cargo add serde --features derive` | Add a dependency to `Cargo.toml`. `--dev`, `--build` for other sections |
| `cargo remove serde` | Remove a dependency |
| `cargo update` | Update `Cargo.lock` within the versions in `Cargo.toml`. `-p name` for one crate only |
| `cargo tree` | The dependency tree. `-d` shows duplicate versions, `-i name` who pulls in a crate, `-e features` features |
| `cargo metadata --format-version 1` | A JSON description of the package and dependencies for tools |

## Building and running

| Command | What it does |
|---|---|
| `cargo check` | Type-check without generating code. The fastest feedback |
| `cargo build` | Build into `target/debug`. `--release` builds with optimizations into `target/release` |
| `cargo run -- arguments` | Build and run. Everything after `--` goes to the program |
| `cargo run --bin name`, `--example name` | Run a specific executable or example |
| `cargo clean` | Delete `target`. `-p name` removes only one package's artifacts |

Common build flags:

| Flag | Meaning |
|---|---|
| `--release` | The `release` profile |
| `--profile name` | A custom profile from `[profile.name]` |
| `--target triple` | Cross-compilation, for example `wasm32-unknown-unknown` |
| `--features a,b`, `--all-features`, `--no-default-features` | Package features |
| `-p name`, `--workspace` | A package in the workspace or all packages |
| `--locked` | Fail if `Cargo.lock` would need to change. For CI |
| `--offline` | Don't touch the network; use only what's downloaded |
| `-j N` | The number of parallel compilation jobs |
| `--timings` | An HTML report of each crate's build time |
| `-v`, `-vv` | Show `rustc` commands and build script output |

## Tests and quality

| Command | What it does |
|---|---|
| `cargo test` | Unit tests, integration tests and doc tests |
| `cargo test name` | Only tests whose names contain the substring |
| `cargo test -- --nocapture` | Show test output. `--test-threads=1` runs them one at a time |
| `cargo test --doc`, `--lib`, `--test file` | Only one kind of test |
| `cargo bench` | Benchmarks (with Criterion, or the built-in ones on nightly) |
| `cargo fmt` | Format the code. `--check` only checks |
| `cargo clippy` | The linter. `-- -D warnings` treats warnings as errors |
| `cargo fix` | Apply the compiler's automatic fixes. `--edition` when moving to a new edition |
| `cargo doc --open` | Build documentation and open it in the browser. `--no-deps` for your own code only |

## Publishing and installing

| Command | What it does |
|---|---|
| `cargo login` | Save a crates.io token |
| `cargo package --list` | Show the files that will go into the archive |
| `cargo publish --dry-run` | Check publishing without uploading |
| `cargo publish` | Publish to crates.io |
| `cargo yank --version 1.2.3` | Yank a version: new projects can't select it |
| `cargo install ripgrep` | Install a program from crates.io into `~/.cargo/bin`. `--locked` uses the author's `Cargo.lock` |
| `cargo install --path .` | Install from a local directory |
| `cargo uninstall name` | Remove an installed program |

## Popular extensions

You can add `cargo xxx` commands: Cargo looks for a `cargo-xxx` program in `PATH`. Install them with `cargo install`.

| Command | Crate | What it does |
|---|---|---|
| `cargo audit` | `cargo-audit` | Checks dependencies against the RustSec database |
| `cargo deny check` | `cargo-deny` | Vulnerabilities, licenses, banned crates |
| `cargo nextest run` | `cargo-nextest` | A faster test runner |
| `cargo llvm-cov` | `cargo-llvm-cov` | Code coverage |
| `cargo fuzz` | `cargo-fuzz` | Fuzzing with libFuzzer |
| `cargo expand` | `cargo-expand` | Shows code after macro expansion |
| `cargo watch -x check` | `cargo-watch` | Reruns a command when files change |
| `cargo outdated` | `cargo-outdated` | Dependencies with newer versions available |
| `cargo udeps` | `cargo-udeps` | Unused dependencies |
| `cargo bloat` | `cargo-bloat` | What takes up space in the executable |

## Sources

- [The Cargo Book: Cargo Commands](https://doc.rust-lang.org/cargo/commands/index.html)
- [The Cargo Book: Third-party subcommands](https://doc.rust-lang.org/cargo/reference/external-tools.html#custom-subcommands)
