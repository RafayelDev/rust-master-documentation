---
id: wasi
type: lesson
title: "WASI and Wasm outside the browser"
level: advanced
status: review
prerequisites: [wasm-basics, files-and-processes, plugin-architecture]
edition: 2024
source_hash: "cd6e82c65821"
---

# WASI and Wasm outside the browser

WASI (WebAssembly System Interface) is a standard set of system functions for Wasm: files, clocks, random numbers, environment variables, standard input and output. With it an ordinary Rust command-line program builds into a `.wasm` and runs in Wasmtime on any OS and processor. The runtime gives the module only the permissions you explicitly allowed. Plugins, cloud functions and sandboxed execution of third-party code are built on this.

## What you will learn

- Build a command-line program for WASI and run it in Wasmtime.
- Understand the WASI permission model.
- Describe a component's interface in WIT.
- Embed Wasm modules in your own program.

## An ordinary program, a different target

WASI needs no special code: `std` works. A utility that reads standard input and writes to standard output moves over unchanged. It helps to separate the logic from the data source, so you can check it on your computer too:

```rust
use std::io::{self, BufRead, Write};

/// The core of the utility: reads lines, prints matches, returns their count.
fn filter(input: impl BufRead, mut out: impl Write, needle: &str) -> io::Result<usize> {
    let mut found = 0;
    for line in input.lines() {
        let line = line?;
        if line.contains(needle) {
            writeln!(out, "{line}")?;
            found += 1;
        }
    }
    Ok(found)
}

fn main() -> io::Result<()> {
    // In the real utility: filter(io::stdin().lock(), io::stdout().lock(), &needle)
    let log = "INFO старт\nERROR диск полон\nINFO запрос\nERROR таймаут\n";
    let n = filter(io::Cursor::new(log), io::stdout().lock(), "ERROR")?;
    println!("найдено: {n}");
    Ok(())
}
```

```output
ERROR диск полон
ERROR таймаут
найдено: 2
```

Building and running:

```text
rustup target add wasm32-wasip1
cargo build --release --target wasm32-wasip1
wasmtime run target/wasm32-wasip1/release/logfilter.wasm ERROR < app.log
```

The `wasm32-wasip1` target used to be called `wasm32-wasi`. The old name was removed in Rust 1.84, and you'll still see it in older articles.

## Permissions are granted explicitly

A WASI module can't see the host file system until you open a directory to it:

```text
wasmtime run --dir=./data logfilter.wasm
wasmtime run --dir=./data::/input logfilter.wasm
```

The first command gives access to `./data` under the same name; the second mounts it inside the module as `/input`. Trying to open `/etc/passwd` returns a `std::io::Error`, not the file's contents. Networking, environment variables and arguments are also passed only explicitly (`--env`, flags after the module name). This is capability-based security: code has no permissions by default, and they're granted one by one.

## The component model and WIT

WASI 0.2 (the `wasm32-wasip2` target) is built on the component model. A component describes its interface in the WIT language, with real types: strings, lists, records, variants, `result`. Numbers and addresses in linear memory, as in the basics lesson, are no longer needed. A Rust component can be called from a host in Python, Go or JavaScript if they support the component model.

```text
// wit/words.wit
package example:text;

interface words {
    count: func(text: string) -> u32;
}

world counter {
    export words;
}
```

<!-- editorial: ignore-reason needs the wit-bindgen crate and the wit/words.wit file; builds for the wasm32-wasip2 target -->

```rust,ignore
wit_bindgen::generate!({ world: "counter", path: "wit" });

struct Component;

impl exports::example::text::words::Guest for Component {
    fn count(text: String) -> u32 {
        text.split_whitespace().count() as u32
    }
}

export!(Component);
```

The `generate!` macro reads the WIT file and creates a `Guest` trait with Rust signatures: `string` became `String`, `u32` stayed `u32`. Build with `cargo build --target wasm32-wasip2`.

## Wasm inside your program

The `wasmtime` crate lets a Rust program run modules and components. Plugin systems work this way: a user writes a plugin in any language and compiles it to Wasm, and the host loads it into a sandbox with limited memory and execution time. A failure in the plugin doesn't bring down the host, and the plugin gets file and network access only through functions the host passed to it. This is a variant of the architecture from the plugin lesson, with the boundary drawn at the machine-code level rather than at traits.

<!-- editorial: ignore-reason needs the wasmtime crate and a counter.wasm file built from the example above for wasm32-wasip2 -->

```rust,ignore
use wasmtime::component::{Component, Linker};
use wasmtime::{Engine, Store};

wasmtime::component::bindgen!({ world: "counter", path: "wit" });

fn main() -> wasmtime::Result<()> {
    let engine = Engine::default();
    let component = Component::from_file(&engine, "counter.wasm")?;
    let linker = Linker::new(&engine);
    let mut store = Store::new(&engine, ());
    let counter = Counter::instantiate(&mut store, &component, &linker)?;
    let n = counter.example_text_words().call_count(&mut store, "раз два три")?;
    println!("{n}");
    Ok(())
}
```

The names of the generated methods (`example_text_words`, `call_count`) come from the package and interface in the WIT file. If the module imports WASI functions (files, clocks), you add them to the `linker` through `wasmtime_wasi`.

## Common mistakes

Expecting a module to access files without `--dir`. The error looks like an ordinary "file not found" or "permission denied", and the cause isn't obvious.

Using threads. On `wasm32-wasip1`, `std::thread::spawn` returns an error. For multithreading there's a separate `wasm32-wasip1-threads` target with limited support in runtimes.

Mixing up WASI preview 1 and 0.2. They're different interfaces: a module for `wasip1` and a component for `wasip2` run differently, and tools support them to different degrees. Check what your runtime supports.

## Exercises

1. Build the utility from the example for `wasm32-wasip1` and run it in Wasmtime with a log file on standard input.
2. Make the utility read a file from a path given as an argument, and look at the error when running without `--dir`.
3. Add a `top(text: string, n: u32) -> list<string>` function to the WIT interface and implement it in the component.

## Sources

- [WASI.dev](https://wasi.dev/)
- [The rustc book: wasm32-wasip1](https://doc.rust-lang.org/rustc/platform-support/wasm32-wasip1.html)
- [The rustc book: wasm32-wasip2](https://doc.rust-lang.org/rustc/platform-support/wasm32-wasip2.html)
- [The WebAssembly Component Model](https://component-model.bytecodealliance.org/)
- [wasmtime crate documentation](https://docs.rs/wasmtime)
