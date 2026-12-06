---
id: rustc-flags
type: reference
title: "rustc flags"
status: review
source_hash: "393844153aae"
---

# rustc flags

The compiler flags you need in practice. You usually don't call `rustc` directly: Cargo passes it flags from the profile, and you add your own through `RUSTFLAGS` or `.cargo/config.toml`. The full list: `rustc --help`, `rustc -C help`, `rustc -W help`. `-Z` flags work only on nightly.

## Basics

| Flag | Meaning |
|---|---|
| `--edition 2024` | The language edition |
| `--crate-type bin\|lib\|rlib\|cdylib\|staticlib\|proc-macro` | The output type |
| `--crate-name name` | The crate name |
| `-o file`, `--out-dir directory` | Where to write the output |
| `-O` | Same as `-C opt-level=3` |
| `-g` | Same as `-C debuginfo=2` |
| `--test` | Build an executable with the tests |
| `--target triple` | The target platform: `x86_64-unknown-linux-gnu`, `aarch64-apple-darwin`, `wasm32-unknown-unknown` |
| `--cfg name`, `--cfg 'feature="x"'` | Enable a condition for `#[cfg(...)]` |
| `-L path`, `-l name` | A library search path and a library to link |
| `--extern name=path` | Pull in an external crate (this is how Cargo does it) |
| `--explain E0382` | A detailed explanation of an error code |

## Code generation: -C

| Flag | Meaning |
|---|---|
| `-C opt-level=0\|1\|2\|3\|s\|z` | The optimization level; `s` and `z` optimize for size |
| `-C debuginfo=0\|line-tables-only\|limited\|2` | Debug info |
| `-C target-cpu=native` | Use every instruction of the build machine's CPU. The program may fail to start on older CPUs |
| `-C target-feature=+avx2,+fma` | Enable individual instruction set extensions |
| `-C lto=fat\|thin\|off` | Link-time optimization |
| `-C codegen-units=N` | How many pieces to split the crate into for code generation |
| `-C panic=abort\|unwind` | The panic strategy |
| `-C overflow-checks=on\|off` | Integer overflow checks |
| `-C debug-assertions=on\|off` | `debug_assert!` and `cfg(debug_assertions)` |
| `-C strip=none\|debuginfo\|symbols` | What to strip from the executable |
| `-C linker=path`, `-C link-arg=...` | The linker and arguments for it |
| `-C relocation-model=pic\|static` | Position-independent code |
| `-C force-frame-pointers=yes` | Frame pointers for profilers |
| `-C instrument-coverage` | Instrumentation for code coverage |
| `-C profile-generate`, `-C profile-use=file` | Profile-guided optimization (PGO) |
| `-C incremental=directory` | Incremental compilation |

## Printing information: --print and --emit

| Flag | What it prints |
|---|---|
| `--print cfg` | `cfg` values for the current target: `target_os`, `target_arch`, `target_feature` and others |
| `--print target-list` | Every supported target platform |
| `--print target-cpus`, `--print target-features` | CPUs and extensions for `-C target-cpu` and `-C target-feature` |
| `--print sysroot` | The standard library directory of the current toolchain |
| `--emit asm` | Assembly (`.s`) |
| `--emit llvm-ir` | LLVM intermediate code (`.ll`) |
| `--emit mir` | MIR, Rust's intermediate representation |
| `--emit metadata` | Metadata only (this is what `cargo check` does) |

For example, `rustc --print cfg` on 64-bit Windows with MSVC prints, among other things:

```text
debug_assertions
panic="unwind"
target_arch="x86_64"
target_env="msvc"
target_family="windows"
target_os="windows"
target_pointer_width="64"
windows
```

## Warnings and lints

| Flag | Meaning |
|---|---|
| `-W name`, `-A name`, `-D name`, `-F name` | The lint level: warn, allow, deny, forbid |
| `-D warnings` | Treat every warning as an error |
| `--cap-lints warn` | Don't raise the level above the given one (Cargo builds dependencies this way) |
| `-W help` | The list of every compiler lint |

## Passing flags through Cargo

| Method | Example | Applies to |
|---|---|---|
| Environment variable | `RUSTFLAGS="-C target-cpu=native" cargo build --release` | All crates, including dependencies |
| `.cargo/config.toml` | `[build] rustflags = ["-C", "target-cpu=native"]` | All crates in this directory and below |
| Only for a target | `[target.x86_64-unknown-linux-gnu] rustflags = [...]` | Builds for that target |
| Only your crate | `cargo rustc --release -- -C target-cpu=native` | Only the current package |
| Profile | `[profile.release] opt-level = 3` in `Cargo.toml` | The main code generation parameters |

Changing `RUSTFLAGS` rebuilds every dependency. For parameters the profile has (`opt-level`, `lto`, `panic`, `codegen-units`), use the profile, not flags.

## Sources

- [The rustc book: Command-line Arguments](https://doc.rust-lang.org/rustc/command-line-arguments.html)
- [The rustc book: Codegen Options](https://doc.rust-lang.org/rustc/codegen-options/index.html)
- [The Cargo Book: Configuration](https://doc.rust-lang.org/cargo/reference/config.html)
