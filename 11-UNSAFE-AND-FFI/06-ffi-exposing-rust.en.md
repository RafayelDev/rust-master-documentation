---
id: ffi-exposing-rust
type: lesson
title: "Exposing a Rust library to C"
level: advanced
status: review
prerequisites: [ffi-calling-c]
edition: 2024
source_hash: "8594372fc8c6"
---

# Exposing a Rust library to C

The reverse problem: you've written a fast parser in Rust and want to call it from a program in C, C++, Swift or Go. All of these languages can call functions with the C calling convention. So the Rust library must export such functions, build as a `cdylib` or `staticlib`, and pass memory ownership across the boundary carefully.

## What you will learn

- Export functions with `extern "C"` and `#[unsafe(no_mangle)]`.
- Build a dynamic or static library.
- Hand opaque Rust objects to C and free them.
- Report errors without a panic crossing the language boundary.

## The crate type

```toml
[package]
name = "textstats"
version = "0.1.0"
edition = "2024"

[lib]
crate-type = ["cdylib", "staticlib"]
```

`cdylib` produces `libtextstats.so`, `textstats.dll` or `libtextstats.dylib`, `staticlib` produces `libtextstats.a` or `textstats.lib` for static linking.

## Exporting functions

```rust
use std::ffi::{c_char, CStr};

/// Returns the number of words in the string, or -1 if the pointer is null
/// or the string isn't UTF-8.
///
/// # Safety
///
/// `text` is NULL or a pointer to a null-terminated string.
#[unsafe(no_mangle)]
pub unsafe extern "C" fn ts_word_count(text: *const c_char) -> i64 {
    if text.is_null() {
        return -1;
    }
    // SAFETY: the caller guarantees a valid C string.
    let s = unsafe { CStr::from_ptr(text) };
    match s.to_str() {
        Ok(s) => s.split_whitespace().count() as i64,
        Err(_) => -1,
    }
}

let n = unsafe { ts_word_count(c"раз два  три".as_ptr()) };
let bad = unsafe { ts_word_count(std::ptr::null()) };
println!("{n} {bad}");
```

```output
3 -1
```

- `extern "C"` sets the C calling convention.
- `#[unsafe(no_mangle)]` keeps the function name as is so the linker finds `ts_word_count`. In the 2024 edition the attribute is written with `unsafe(...)`: two symbols with the same name in a program are UB, and uniqueness is your responsibility.
- The `ts_` prefix stands in for namespaces, which C doesn't have.
- The `c"..."` literal creates a null-terminated `&CStr` right in the code; here it's needed to call the function from Rust for testing.

On the C side the declaration looks like this: `int64_t ts_word_count(const char *text);`.

## Opaque objects

Complex state is handed to C as a pointer to an opaque type. C stores the pointer and passes it back but never looks inside:

```rust
pub struct Counter {
    words: u64,
    lines: u64,
}

#[unsafe(no_mangle)]
pub extern "C" fn ts_counter_new() -> *mut Counter {
    Box::into_raw(Box::new(Counter { words: 0, lines: 0 }))
}

/// # Safety
/// `c` came from `ts_counter_new` and hasn't been freed; `len` bytes at `data` are readable.
#[unsafe(no_mangle)]
pub unsafe extern "C" fn ts_counter_feed(c: *mut Counter, data: *const u8, len: usize) {
    let (Some(c), false) = (unsafe { c.as_mut() }, data.is_null()) else { return };
    let bytes = unsafe { std::slice::from_raw_parts(data, len) };
    let text = String::from_utf8_lossy(bytes);
    c.words += text.split_whitespace().count() as u64;
    c.lines += text.lines().count() as u64;
}

#[unsafe(no_mangle)]
pub extern "C" fn ts_counter_words(c: *const Counter) -> u64 {
    unsafe { c.as_ref() }.map_or(0, |c| c.words)
}

/// # Safety
/// `c` came from `ts_counter_new` or is NULL; it must not be used after the call.
#[unsafe(no_mangle)]
pub unsafe extern "C" fn ts_counter_free(c: *mut Counter) {
    if !c.is_null() {
        drop(unsafe { Box::from_raw(c) });
    }
}

let c = ts_counter_new();
let chunk = "первая строка\nвторая";
unsafe {
    ts_counter_feed(c, chunk.as_ptr(), chunk.len());
    let more = " ещё";
    ts_counter_feed(c, more.as_ptr(), more.len());
}
println!("{}", ts_counter_words(c));
unsafe { ts_counter_free(c) };
```

```output
4
```

`Box::into_raw` hands ownership to C, `Box::from_raw` brings it back to Rust for destruction. Memory is allocated and freed by one side, Rust, so the allocators don't mix. The C user must call `ts_counter_free` exactly once: that's part of the contract, and it must be written in the header file.

`ts_counter_words` is declared as a safe function even though it dereferences a pointer. That's acceptable only for the example's convenience; in a real library, every function taking pointers should be declared `unsafe extern "C"`.

## Errors and panics

A panic escaping an `extern "C"` aborts the process. If a panic is possible inside, catch it:

<!-- editorial: ignore-reason the snippet shows a handling pattern; the parse_config function isn't defined -->
```rust,ignore
#[unsafe(no_mangle)]
pub extern "C" fn ts_parse(input: *const c_char) -> i32 {
    std::panic::catch_unwind(|| parse_config(input)).unwrap_or(-2)
}
```

Errors are passed as return codes, and details through a separate function like `ts_last_error()` that returns the last error string for the current thread.

## Common mistakes

Returning a `&str` or `String` to C. C doesn't know their representation; return a `*mut c_char` from `CString::into_raw` and export a free function that calls `CString::from_raw`.

Freeing in C with `free()` what Rust allocated. You need an exported free function.

Accepting a Rust `bool`, `char` or enum from C without checking. A value C passes "against the rules" (say, 2 for a `bool`) is UB. Accept integers and validate them.

## Exercises

1. Add a `ts_counter_lines` function and write a `textstats.h` header by hand.
2. Build the library as a `cdylib`, write a C program that uses it, and compile with `-ltextstats`.
3. Implement `ts_last_error` with `thread_local!` and `CString`.

## Sources

- [The Rustonomicon: FFI, Calling Rust code from C](https://doc.rust-lang.org/nomicon/ffi.html#calling-rust-code-from-c)
- [The Rust Reference: Linkage](https://doc.rust-lang.org/reference/linkage.html)
- [The Rust Edition Guide: Unsafe attributes](https://doc.rust-lang.org/edition-guide/rust-2024/unsafe-attributes.html)
- [`Box::into_raw`](https://doc.rust-lang.org/std/boxed/struct.Box.html#method.into_raw)
