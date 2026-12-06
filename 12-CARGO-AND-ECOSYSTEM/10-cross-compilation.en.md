---
id: cross-compilation
type: lesson
title: "Cross-compilation"
level: advanced
status: review
prerequisites: [profiles-and-build-config, build-scripts]
edition: 2024
source_hash: "701013d57388"
---

# Cross-compilation

rustc is a cross-compiler by design: the same compiler generates code for x86_64, ARM, RISC-V and WebAssembly. The difficulties come not from Rust but from the environment: the target needs a standard library, a linker and, if there are C dependencies, a C compiler with the system headers. This lesson shows how to put all of that together.

## What you will learn

- Read target triples and add them with rustup.
- Configure the linker in `.cargo/config.toml`.
- Use `cross` and `cargo-zigbuild` when a C toolchain is needed.
- Write platform-dependent code with `cfg`.

## Target triples

A platform is identified by a triple `architecture-vendor-system[-environment]`:

| Triple | Platform |
|---|---|
| `x86_64-unknown-linux-gnu` | Linux, glibc |
| `x86_64-unknown-linux-musl` | Linux, static build with musl |
| `aarch64-unknown-linux-gnu` | Linux on ARM64 (Raspberry Pi 4, Graviton servers) |
| `x86_64-pc-windows-msvc` | Windows with the MSVC linker |
| `aarch64-apple-darwin` | macOS on Apple Silicon |
| `wasm32-unknown-unknown` | WebAssembly with no system interface |
| `thumbv7em-none-eabihf` | Cortex-M4F microcontrollers, no OS |

```text
rustc -vV | grep host                     # the current machine’s platform
rustup target list --installed
rustup target add aarch64-unknown-linux-gnu
cargo build --release --target aarch64-unknown-linux-gnu
```

The result is in `target/aarch64-unknown-linux-gnu/release/`. `rustup target add` downloads only the precompiled standard library for the target; it doesn't install a linker.

## The linker

Linux on ARM64 needs a linker that understands that format. On Debian and Ubuntu the `gcc-aarch64-linux-gnu` package provides it:

```toml
# .cargo/config.toml
[target.aarch64-unknown-linux-gnu]
linker = "aarch64-linux-gnu-gcc"
```

Targets without C dependencies and with their own linker build right away: `wasm32-unknown-unknown` uses `rust-lld`, which ships with Rust. For `x86_64-unknown-linux-musl` on a Linux machine, `rustup target add` is usually enough, and the result is a static binary that runs on any distribution.

## When there are C dependencies

If the tree contains `openssl-sys`, `ring` or any crate with a `build.rs` using `cc`, you also need a C compiler for the target platform and its system libraries. Two common solutions:

- `cross` is a drop-in replacement for `cargo` that runs the build in a Docker container with a ready toolchain: `cross build --target aarch64-unknown-linux-gnu`.
- `cargo-zigbuild` uses Zig as the C compiler and linker. No Docker is needed, and you can specify the glibc version: `cargo zigbuild --target aarch64-unknown-linux-gnu.2.17`.

A third path is to drop C dependencies: `rustls` instead of OpenSSL often solves most cross-build problems.

Building for macOS from Linux and Windows is limited by the Apple SDK license. CI machines running macOS are the usual answer.

## Platform-specific code

```rust
#[cfg(target_os = "windows")]
fn config_dir() -> &'static str {
    "%APPDATA%"
}

#[cfg(not(target_os = "windows"))]
fn config_dir() -> &'static str {
    "~/.config"
}

println!("ОС: {}", std::env::consts::OS);
println!("архитектура: {}", std::env::consts::ARCH);
println!("указатель: {} бит", usize::BITS);
println!("каталог: {}", config_dir());
```

```text
# Windows x86_64
ОС: windows
архитектура: x86_64
указатель: 64 бит
каталог: %APPDATA%

# Linux x86_64
ОС: linux
архитектура: x86_64
указатель: 64 бит
каталог: ~/.config
```

The output depends on the platform, so two real runs are shown above: on Windows and on Linux (in CI). This example is compiled by the check, but its output isn't compared. What matters is that `#[cfg(...)]` discards the unneeded branch at compile time, and `std::env::consts` reports the platform the program was built for, not the build machine.

## Common mistakes

Checking a cross build only with `cargo check`. It doesn't link, and errors about a missing linker or system library show up only on `cargo build`.

Confusing `HOST` and `TARGET` in `build.rs`: the script runs on the build machine, so `cfg!(target_os)` inside it describes the build machine. Read the target platform from `CARGO_CFG_TARGET_OS`.

Building a binary against a newer glibc than the server has. The program fails with `GLIBC_2.xx not found`. Use musl or `cargo-zigbuild` with an explicit glibc version.

## Exercises

1. Add the `x86_64-unknown-linux-musl` target and build a static binary (on Linux or in WSL).
2. Build the project for `aarch64-unknown-linux-gnu` with `cross` and run it on a Raspberry Pi or in QEMU.
3. Write a function with different implementations for `target_os = "linux"` and `target_os = "windows"` and check both by building with `--target`.

## Sources

- [The rustc book: Platform Support](https://doc.rust-lang.org/rustc/platform-support.html)
- [The Cargo Book: Configuration, target](https://doc.rust-lang.org/cargo/reference/config.html#target)
- [The Rust Reference: Conditional compilation](https://doc.rust-lang.org/reference/conditional-compilation.html)
- [rustup book: Cross-compilation](https://rust-lang.github.io/rustup/cross-compilation.html)
