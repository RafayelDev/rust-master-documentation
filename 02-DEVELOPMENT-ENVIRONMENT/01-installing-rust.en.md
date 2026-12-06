---
id: installing-rust
type: lesson
title: "Installing Rust with rustup"
level: beginner
status: review
prerequisites: []
edition: 2024
source_hash: "8be21f863078"
---

# Installing Rust with rustup

Rust is installed with rustup, a program that downloads the compiler, Cargo and the standard library and later updates them. Rust packages in Linux distribution repositories often lag several versions behind, so use rustup for learning and for work.

## What you will learn

- Install Rust on Linux, macOS and Windows.
- Check that the compiler and Cargo are available in the terminal.
- Update Rust and uninstall it.

## Linux and macOS

Run the command from [rustup.rs](https://rustup.rs/) in a terminal:

```console
$ curl --proto '=https' --tlsv1.2 -sSf https://sh.rustup.rs | sh
```

The installer asks about settings; the default option is fine. Rust is installed into your home directory: tools go to `~/.cargo/bin`, toolchains to `~/.rustup`. Administrator rights are not needed.

The compiler needs a linker. On macOS you get one with `xcode-select --install`. On Linux install the package with a C compiler: `build-essential` on Debian and Ubuntu, `gcc` on Fedora.

## Windows

Download `rustup-init.exe` from [rustup.rs](https://rustup.rs/) and run it. The default toolchain on Windows is `x86_64-pc-windows-msvc`, and it needs the linker from the Microsoft C++ Build Tools. If they are missing, the installer offers to install Visual Studio Build Tools with the Desktop development with C++ workload.

The alternative is the `x86_64-pc-windows-gnu` toolchain, which uses the MinGW linker. Pick it only if the project must build with GCC; Windows libraries and most instructions assume MSVC.

## Checking the installation

Open a new terminal so it picks up the updated `PATH`, and run:

```console
$ rustc --version
rustc 1.100.1 (20ddd0171 2026-11-25)
$ cargo --version
cargo 1.100.1 (3acc79c0c 2026-11-05)
```

Your version numbers will differ. If the terminal says the command is not found, check that `~/.cargo/bin` (on Windows `%USERPROFILE%\.cargo\bin`) is in `PATH`.

`rustup show` prints the installed toolchains and the active one:

```console
$ rustup show
Default host: x86_64-pc-windows-msvc
rustup home:  C:\Users\user\.rustup

installed toolchains
--------------------
stable-x86_64-pc-windows-msvc (active, default)
```

## Updating and uninstalling

`rustup update` downloads a new stable version when it comes out, that is, every six weeks. Updating is safe: Rust promises compatibility within the 1.x versions, as the lesson [How Rust evolves](../01-INTRODUCTION/03-how-rust-is-developed.en.md) explains.

`rustup self uninstall` removes rustup, all toolchains and the `~/.cargo` and `~/.rustup` directories. Programs installed with `cargo install` are removed too, because they live in `~/.cargo/bin`.

## Offline documentation

Along with the compiler rustup installs a local copy of the documentation: the book The Rust Programming Language, the standard library docs and the reference. `rustup doc` opens it in a browser, `rustup doc --std` goes straight to the standard library. More in the lesson [Documentation: rustup doc, docs.rs, `cargo doc`](07-reading-documentation.en.md).

## Common mistakes

Installing Rust from the distribution's package manager and then also with rustup. `PATH` ends up with two `cargo` binaries of different versions, and which one runs depends on the order of directories. Remove the system package and use rustup.

Getting `linker 'link.exe' not found` on Windows. It means the Build Tools with the C++ workload are not installed. Install them and open a new terminal.

Running the installer with `sudo` on Linux. Rust then ends up in root's home directory, and your normal user doesn't see it. Install as your own user.

## Exercises

1. Install Rust and run `rustc --version`, `cargo --version` and `rustup show`. Write down your platform (Default host).
2. Run `rustup update`. What does the command print when there are no updates?
3. Find the directory where `cargo` lives with `which cargo` (on Windows `where cargo`).

## Sources

- [The Rust Programming Language, 1.1. Installation](https://doc.rust-lang.org/book/ch01-01-installation.html)
- [The rustup book](https://rust-lang.github.io/rustup/)
- [rustup.rs](https://rustup.rs/)
