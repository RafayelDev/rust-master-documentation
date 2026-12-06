---
id: debugging
type: lesson
title: "Debugging: debuggers, dbg! and logging"
level: intermediate
status: review
prerequisites: [first-project]
edition: 2024
source_hash: "53ce9aca9cef"
---

# Debugging: debuggers, dbg! and logging

A strict compiler cuts off many bugs, but not logic bugs: a program can compile and compute the wrong answer. Rust has three tools for finding them: the `dbg!` macro for quick questions, a debugger for stepping through execution, and logging for programs that run for a long time or not on your machine.

## What you will learn

- Print values with `dbg!` and the `{:?}` and `{:#?}` formats.
- Get a stack backtrace on a panic.
- Run a program under a debugger from the editor.
- Add logging with the `log` and `env_logger` crates.

## dbg! and Debug

`dbg!` prints the file, line, expression and its value to standard error, and then returns the value. So it can be put in the middle of an expression without changing the logic:

```rust
#[derive(Debug)]
struct Point {
    x: i32,
    y: i32,
}

let p = Point { x: 3, y: -1 };
let scaled = dbg!(p.x * 10);
dbg!(&p);
println!("{scaled} {}", p.y);
```

```output
30 -1
```

Only the line `30 -1` went to standard output. `dbg!` wrote to standard error:

```console
[src/main.rs:9:18] p.x * 10 = 30
[src/main.rs:10:5] &p = Point {
    x: 3,
    y: -1,
}
```

For a value to be printed with `dbg!` or `{:?}`, its type has to implement the `Debug` trait; for your own types `#[derive(Debug)]` is enough. The `{:#?}` format prints the same with indentation, like `dbg!`. Pass a reference to `dbg!` (`dbg!(&p)`) if you need the value afterwards: otherwise the macro moves it.

`dbg!` is a temporary tool. Remove it before committing; Clippy's `dbg_macro` lint helps find forgotten ones.

## A stack backtrace on panic

When a program panics, Rust prints the message and the location:

```console
thread 'main' panicked at src/main.rs:3:18:
index out of bounds: the len is 0 but the index is 0
note: run with `RUST_BACKTRACE=1` environment variable to display a backtrace
```

`src/main.rs:3:18` points to the indexing, but doesn't say who called the function. The `RUST_BACKTRACE=1` environment variable adds a stack backtrace:

```console
$ RUST_BACKTRACE=1 cargo run
...
stack backtrace:
   ...
   4: alloc::vec::impl$15::index<i32,usize,alloc::alloc::Global>
   5: hello::main
             at ./src/main.rs:3
```

Look for the first lines from your own crate (`hello::main`); the lines above are standard library internals. In PowerShell the variable is set like this: `$env:RUST_BACKTRACE=1`.

## A debugger

A debug build (`cargo build`) contains debug info and can run under a debugger: set breakpoints, step through code, inspect variable values.

- VS Code: the CodeLLDB extension (Linux, macOS, Windows) or Microsoft's C/C++ extension (Windows with MSVC). The Debug button that rust-analyzer adds above `fn main` starts the debugger with no setup.
- RustRover: a built-in debugger.
- Terminal: `rust-gdb` and `rust-lldb` are wrappers over gdb and lldb that ship with Rust and show `Vec`, `String` and `Option` in readable form.

In an optimized build variables are often optimized out and not visible. If you need to debug release, add `[profile.release] debug = true` to `Cargo.toml`.

## Logging

A debugger doesn't fit long-running programs: the bug happens once a day on a server. Here you need logging. The standard approach is the `log` facade in the code and the `env_logger` implementation in `main`:

<!-- editorial: ignore-reason needs the external crates log and env_logger -->
```rust,ignore
use log::{debug, info, warn};

fn load(path: &str) -> usize {
    debug!("читаю {path}");
    let n = 42;
    if n > 40 {
        warn!("файл {path} больше ожидаемого: {n} строк");
    }
    n
}

fn main() {
    env_logger::init();
    info!("старт");
    load("data.txt");
}
```

The level is chosen with an environment variable, without rebuilding: `RUST_LOG=debug cargo run` shows everything, `RUST_LOG=warn` only warnings and errors. Libraries write to `log`, and the application decides where and in which format to output. Async services use `tracing` instead of `log`; it has its own lesson, Logging and tracing with tracing, in the backend section of chapter 16.

## Common mistakes

Writing `dbg!(p)` for a value used afterwards. `dbg!` takes ownership, and the next line fails with E0382. Write `dbg!(&p)`.

Looking for `dbg!` output in the file stdout was redirected to. `dbg!` and `eprintln!` write to stderr, `println!` writes to stdout. `cargo run > out.txt` leaves the debug output on the screen.

Debugging an optimized build and wondering why breakpoints jump around. The optimizer reorders and removes code. Debug the `dev` profile.

## Exercises

1. Insert `dbg!` into the chain `let total: i32 = v.iter().map(|x| x * 2).sum();` so that you see every intermediate value of `x * 2`.
2. Cause a panic by indexing past the end of a vector inside a function called from `main`. Find the line with your function in the backtrace.
3. Add `log` and `env_logger`, write messages at three levels and run the program with `RUST_LOG=info` and `RUST_LOG=debug`.

## Sources

- [`std::dbg!`](https://doc.rust-lang.org/std/macro.dbg.html)
- [`std::fmt`: Debug formatting](https://doc.rust-lang.org/std/fmt/index.html)
- [`std::backtrace`](https://doc.rust-lang.org/std/backtrace/index.html)
- [The rustc book: Debugging](https://doc.rust-lang.org/rustc/codegen-options/index.html#debuginfo)
