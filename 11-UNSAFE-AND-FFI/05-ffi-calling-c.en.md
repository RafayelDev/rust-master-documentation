---
id: ffi-calling-c
type: lesson
title: "Calling C from Rust"
level: advanced
status: review
prerequisites: [raw-pointers, memory-layout]
edition: 2024
source_hash: "bf096b98b62e"
---

# Calling C from Rust

A huge amount of useful code is written in C: SQLite, zlib, OpenSSL, drivers, system APIs. Rust calls such functions directly, without an intermediate layer: you declare the signature in an `extern "C"` block and link the library. The difficulty isn't the call itself but agreeing on types, strings, memory ownership and errors between the two languages.

## What you will learn

- Declare external functions in an `unsafe extern "C"` block.
- Pass numbers, strings (`CString`, `CStr`), slices and callbacks.
- Link a library with the `#[link]` attribute or a build script.
- Wrap C calls in a safe API.

## A first call

```rust
use std::ffi::{c_char, c_int, CStr, CString};

unsafe extern "C" {
    safe fn abs(x: c_int) -> c_int;
    fn strlen(s: *const c_char) -> usize;
}

println!("{}", abs(-42));

let s = CString::new("привет").unwrap();
let len = unsafe { strlen(s.as_ptr()) };
println!("{len}");

let back: &CStr = s.as_c_str();
println!("{:?}", back.to_str());
```

```output
42
12
Ok("привет")
```

`abs` and `strlen` are in the C standard library, which Rust links anyway, so `#[link]` wasn't needed. We marked `abs` as `safe fn`: it's correct for any `c_int`, and it can be called without `unsafe`. `strlen` requires a pointer to a string with a terminating null byte; passing anything else is UB, so the call stays `unsafe`.

Rust strings aren't null-terminated and may contain null bytes inside. `CString::new` adds the terminating zero and returns an error if a zero already occurs in the string. The reverse conversion is `CStr::from_ptr` for a pointer received from C. `strlen` returned 12 because it counts bytes, and Cyrillic in UTF-8 takes two bytes per letter.

## Types

| C | Rust |
|---|---|
| `int`, `long`, `char` | `c_int`, `c_long`, `c_char` from `std::ffi` |
| `int32_t`, `uint8_t` | `i32`, `u8` |
| `size_t` | `usize` |
| `const char*` | `*const c_char` |
| `T*` | `*mut T` or `*const T` |
| `struct` | `#[repr(C)] struct` |
| function pointer | `extern "C" fn(...)` or `Option<extern "C" fn(...)>` if it can be NULL |

The size of `int` and `long` depends on the platform (`long` is 4 bytes on 64-bit Windows and 8 on Linux), so use the types from `std::ffi` rather than guessing `i32`/`i64`.

## A callback

`qsort` takes a pointer to a comparison function. A Rust function with `extern "C"` fits directly:

```rust
use std::ffi::{c_int, c_void};

unsafe extern "C" {
    fn qsort(base: *mut c_void, n: usize, size: usize, cmp: extern "C" fn(*const c_void, *const c_void) -> c_int);
}

extern "C" fn by_value(a: *const c_void, b: *const c_void) -> c_int {
    // SAFETY: qsort passes pointers to elements of our i32 array.
    let (a, b) = unsafe { (*(a as *const i32), *(b as *const i32)) };
    a.cmp(&b) as c_int
}

let mut data = [5i32, -1, 3, 0];
// SAFETY: the pointer, length and element size match the data array.
unsafe { qsort(data.as_mut_ptr().cast(), data.len(), size_of::<i32>(), by_value) };
println!("{data:?}");
```

```output
[-1, 0, 3, 5]
```

A panic must not escape an `extern "C"` function through C code. In Rust 2024 such an attempt aborts the process. If a callback can panic, wrap its body in `std::panic::catch_unwind`.

## Linking your own library

<!-- editorial: ignore-reason the example needs the external libsqlite3 library, which isn't available in the check environment -->
```rust,ignore
use std::ffi::{c_char, CStr};

#[link(name = "sqlite3")]
unsafe extern "C" {
    fn sqlite3_libversion() -> *const c_char;
}

fn sqlite_version() -> String {
    // SAFETY: the function returns a pointer to a static null-terminated string.
    unsafe { CStr::from_ptr(sqlite3_libversion()) }.to_string_lossy().into_owned()
}
```

`#[link(name = "sqlite3")]` asks the linker to link `libsqlite3`. The library path and building C sources are usually set up in `build.rs` (lesson [Build scripts](../12-CARGO-AND-ECOSYSTEM/06-build-scripts.en.md)), and popular libraries already have `*-sys` crates that do this for you.

## A safe wrapper

External code is called in one module, and functions with Rust types are exposed outward: `&str` instead of `*const c_char`, `Result` instead of an error code, a struct with `Drop` instead of an `open`/`close` pair. The user calls the `sqlite_version` wrapper above without `unsafe`, and that's correct: all preconditions are met inside.

## Common mistakes

Passing C a pointer to a temporary string: `strlen(CString::new("x").unwrap().as_ptr())`. The temporary is dropped at the end of the statement, and C gets a dangling pointer if it stores it. Keep the `CString` in a variable while C uses the pointer.

Freeing in Rust memory allocated in C (or vice versa). The allocators differ; free on the same side that allocated.

Declaring a signature from memory instead of from the header file. A mistake in an argument type won't be caught by the compiler, and the program will read garbage. For large APIs use `bindgen` (lesson [bindgen and cbindgen](07-bindgen-and-cbindgen.en.md)).

## Exercises

1. Call `atoi` from the C standard library and compare the result with `str::parse` for the strings `"42"`, `"42abc"`, `"abc"`.
2. Declare a `#[repr(C)] struct` with two `c_int` fields and a C function that takes a pointer to it, using `cc` and `build.rs`.
3. Wrap `qsort` in a safe generic function `fn c_sort<T: Ord>(v: &mut [T])` and explain why it's harder than it looks.

## Sources

- [The Rust Programming Language, 20.1. Using extern Functions to Call External Code](https://doc.rust-lang.org/book/ch20-01-unsafe-rust.html#using-extern-functions-to-call-external-code)
- [The Rustonomicon: FFI](https://doc.rust-lang.org/nomicon/ffi.html)
- [`std::ffi`](https://doc.rust-lang.org/std/ffi/index.html)
- [The Rust Reference: External blocks](https://doc.rust-lang.org/reference/items/external-blocks.html)
