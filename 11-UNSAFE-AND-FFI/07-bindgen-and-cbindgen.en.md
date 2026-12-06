---
id: bindgen-and-cbindgen
type: lesson
title: "bindgen and cbindgen"
level: advanced
status: review
prerequisites: [ffi-calling-c, ffi-exposing-rust]
edition: 2024
source_hash: "b82a5ac34a96"
---

# bindgen and cbindgen

Declaring hundreds of C functions and structs by hand takes a long time, and every typo in a type is undefined behavior the compiler won't notice. `bindgen` reads a C header file and generates Rust declarations. `cbindgen` does the reverse: it creates a header file for C and C++ from Rust code.

## What you will learn

- Generate bindings to a C library with `bindgen` in `build.rs`.
- Structure crates following the `foo-sys` and `foo` scheme.
- Create a header for your library with `cbindgen`.

## bindgen in a build script

`bindgen` uses libclang, so Clang must be installed on the build machine.

```toml
[build-dependencies]
bindgen = "0.72"
```

<!-- editorial: ignore-reason the build script needs the external bindgen crate and an installed libclang -->
```rust,ignore
// build.rs
use std::env;
use std::path::PathBuf;

fn main() {
    println!("cargo:rustc-link-lib=z");
    println!("cargo:rerun-if-changed=wrapper.h");

    let bindings = bindgen::Builder::default()
        .header("wrapper.h")
        .allowlist_function("compress.*|uncompress.*|zlibVersion")
        .parse_callbacks(Box::new(bindgen::CargoCallbacks::new()))
        .generate()
        .expect("не удалось сгенерировать привязки");

    let out = PathBuf::from(env::var("OUT_DIR").unwrap());
    bindings.write_to_file(out.join("bindings.rs")).unwrap();
}
```

`wrapper.h` contains a single line, `#include <zlib.h>`. The bindings are written to `OUT_DIR` and included in the code:

<!-- editorial: ignore-reason bindings.rs is created by the build script and doesn't exist in the check environment -->
```rust,ignore
#![allow(non_upper_case_globals, non_camel_case_types, non_snake_case)]
include!(concat!(env!("OUT_DIR"), "/bindings.rs"));
```

`allowlist_function` limits generation to the functions you need: without it `bindgen` emits declarations for everything the header pulls in, system types included.

## The foo-sys scheme

The ecosystem separates two responsibilities:

- `foo-sys` contains only the generated `unsafe` declarations and the logic to find or build the library in `build.rs`. Its `Cargo.toml` specifies `links = "foo"` so that Cargo won't allow two copies of the same native library in the dependency graph.
- `foo` depends on `foo-sys` and provides a safe, Rust-style API.

That's how `libz-sys` and `flate2`, `openssl-sys` and `openssl`, `libsqlite3-sys` and `rusqlite` are built. Before writing bindings, check crates.io: a `-sys` crate most likely exists already.

## cbindgen

For the library from the lesson [Exposing a Rust library to C](06-ffi-exposing-rust.en.md) you don't have to write the header by hand:

```text
cargo install cbindgen
cbindgen --lang c --output textstats.h
```

`cbindgen` finds the crate's `extern "C"` functions with `#[unsafe(no_mangle)]` and `#[repr(C)]` types, and declares opaque types like `Counter` as `typedef struct Counter Counter;`. Doc comments carry over to the header. Settings (prefixes, style, include guards) go in `cbindgen.toml`. Generation can also be built into `build.rs` through the `cbindgen` crate.

## Common mistakes

Keeping generated bindings only for your own platform. The sizes of `long`, struct alignment and constant values differ; generate bindings at build time or keep separate files for each target platform.

Generating bindings without an allowlist. You get a file of tens of thousands of lines, and compilation slows down.

Publishing a `-sys` crate without the `links` field. Two versions of the crate linking the same C library lead to symbol conflicts at link time.

## Exercises

1. Generate bindings to `zlib` and call `zlibVersion()`.
2. Write a safe function `fn compress(data: &[u8]) -> Vec<u8>` on top of them.
3. Generate a header for `textstats` with `cbindgen` and compare it with the hand-written one.

## Sources

- [The bindgen User Guide](https://rust-lang.github.io/rust-bindgen/)
- [cbindgen](https://github.com/mozilla/cbindgen)
- [The Cargo Book: The links Manifest Key](https://doc.rust-lang.org/cargo/reference/build-scripts.html#the-links-manifest-key)
- [The Cargo Book: Build Scripts](https://doc.rust-lang.org/cargo/reference/build-scripts.html)
