---
id: first-project
type: lesson
title: "Your first Cargo project"
level: beginner
status: review
prerequisites: [installing-rust]
edition: 2024
source_hash: "c14445679331"
---

# Your first Cargo project

Cargo is Rust's build system and package manager. It creates a project, downloads dependencies, calls the compiler, runs tests and runs the program. You almost never need to call `rustc` directly.

## What you will learn

- Create a project with `cargo new` and explain what each file is for.
- Build and run a program in debug and optimized modes.
- Choose between `cargo check`, `cargo build` and `cargo run`.

## Creating a project

```console
$ cargo new hello
    Creating binary (application) `hello` package
note: see more `Cargo.toml` keys and their definitions at https://doc.rust-lang.org/cargo/reference/manifest.html
```

Cargo created the `hello` directory:

```text
hello/
├── .gitignore
├── Cargo.toml
└── src/
    └── main.rs
```

Cargo also initialized a Git repository; the `--vcs none` flag turns that off. `Cargo.toml` is the package manifest:

```toml
[package]
name = "hello"
version = "0.1.0"
edition = "2024"

[dependencies]
```

`name` and `version` describe the package, `edition` selects the language edition. `[dependencies]` lists external crates; they are covered in the lesson Dependencies and SemVer in the chapter [Cargo and the ecosystem](../12-CARGO-AND-ECOSYSTEM/README.en.md).

`src/main.rs` contains the entry point:

```rust
fn main() {
    println!("Hello, world!");
}
```

```output
Hello, world!
```

`fn main` is the function where execution starts. `println!` with an exclamation mark is a macro, not a function: it checks the format string at compile time.

## Building and running

```console
$ cargo run
   Compiling hello v0.1.0 (/home/user/hello)
    Finished `dev` profile [unoptimized + debuginfo] target(s) in 0.56s
     Running `target/debug/hello`
Hello, world!
```

`cargo run` builds the project if the sources changed and runs the program. The executable is in `target/debug/`. Running again without changes skips compilation.

Three commands you will use all the time:

| Command | What it does | When you need it |
|---|---|---|
| `cargo check` | checks types and borrows, produces no executable | after every edit: the fastest feedback |
| `cargo build` | builds the executable into `target/debug/` | when you need the file itself |
| `cargo run` | builds and runs | to see the result |

Arguments for the program go after `--`: `cargo run -- input.txt`. Everything before `--` goes to Cargo, everything after it goes to your program.

## Debug and optimized builds

By default Cargo builds the `dev` profile: no optimizations, with debug info and with integer overflow checks. It compiles quickly, but the program runs slowly, sometimes dozens of times slower than an optimized one.

```console
$ cargo build --release
   Compiling hello v0.1.0 (/home/user/hello)
    Finished `release` profile [optimized] target(s) in 0.40s
```

The `release` profile turns on optimizations and puts the result into `target/release/`. Measuring a program's speed only makes sense with it. Profile settings are covered in the lesson Build profiles and configuration in chapter 12.

## Cargo.lock and target

After the first build, `Cargo.lock` and the `target` directory appear. `Cargo.lock` pins the exact versions of all dependencies so the build is reproducible on any machine. For programs it is committed to Git. `target` holds compilation output; it is already listed in `.gitignore`, and `cargo clean` removes it.

## Common mistakes

Running `rustc main.rs` in a project with dependencies. `rustc` knows nothing about `Cargo.toml` and won't find external crates. Use `cargo build` and `cargo run`.

Measuring speed in a debug build. The numbers will be off by a large factor. Run `cargo run --release`.

Passing program arguments without `--`. Cargo takes `cargo run input.txt` as its own argument and reports an error.

## Exercises

1. Create a project `greeter` and change the program to print your name.
2. Run `cargo check`, `cargo build` and `cargo build --release` and compare the contents of `target/debug` and `target/release`.
3. Read a command-line argument with `std::env::args().nth(1)` and print it. Run the program with `cargo run -- World`.

## Sources

- [The Rust Programming Language, 1.3. Hello, Cargo!](https://doc.rust-lang.org/book/ch01-03-hello-cargo.html)
- [The Cargo Book: First Steps with Cargo](https://doc.rust-lang.org/cargo/getting-started/first-steps.html)
- [The Cargo Book: Cargo.toml vs Cargo.lock](https://doc.rust-lang.org/cargo/guide/cargo-toml-vs-cargo-lock.html)
