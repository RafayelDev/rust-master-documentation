---
id: wasm-basics
type: lesson
title: "WebAssembly basics"
level: intermediate
status: review
prerequisites: [cross-compilation, raw-pointers, ffi-exposing-rust]
edition: 2024
source_hash: "01a52f820df7"
---

# WebAssembly basics

WebAssembly (Wasm) is a portable bytecode format. Browsers, Node.js and standalone runtimes like Wasmtime and Wasmer execute it. Rust compiles to Wasm without an extra runtime: the output is a module with your functions and a linear memory, often tens of kilobytes. In this lesson you'll build a module by hand, without helper libraries, and see what actually crosses the boundary between Wasm and JavaScript.

## What you will learn

- Choose a Wasm target.
- Export functions from a module and call them from JavaScript.
- Pass strings through linear memory.
- Understand what `wasm-bindgen` does for you.

## Targets

| Target | What for |
|---|---|
| `wasm32-unknown-unknown` | The browser and any environment without a system interface. `std` exists, but files, time and threads don't work |
| `wasm32-wasip1` | WASI preview 1: files, environment variables, standard input and output through Wasmtime and similar runtimes |
| `wasm32-wasip2` | WASI 0.2 and the component model |
| `wasm32-unknown-emscripten` | Compatibility with C/C++ code built with Emscripten |

The target is installed as usual:

```text
rustup target add wasm32-unknown-unknown
cargo build --release --target wasm32-unknown-unknown
```

The library's `Cargo.toml` needs the `cdylib` crate type, otherwise the linker won't produce a `.wasm` module:

```toml
[lib]
crate-type = ["cdylib"]
```

## Only numbers cross the boundary

A Wasm function takes and returns only `i32`, `i64`, `f32`, `f64` (plus reference types, which Rust rarely uses directly). There are no strings, slices or structs at the boundary. There's the module's linear memory: a big byte array that JavaScript sees as an `ArrayBuffer`. A string is passed like this: JavaScript asks the module for a buffer, copies the UTF-8 bytes into it, and passes the address and the length.

Here's a library that can be built for Wasm. The same functions are called from `main` here so the example runs on an ordinary computer: the `extern "C"` ABI is the same on both platforms.

```rust
/// JS calls this to get space in the module memory.
#[unsafe(no_mangle)]
pub extern "C" fn buf_alloc(len: usize) -> *mut u8 {
    Box::into_raw(vec![0u8; len].into_boxed_slice()).cast::<u8>()
}

/// # Safety
/// `ptr` and `len` must come from a single `buf_alloc` call.
#[unsafe(no_mangle)]
pub unsafe extern "C" fn buf_free(ptr: *mut u8, len: usize) {
    unsafe { drop(Box::from_raw(std::ptr::slice_from_raw_parts_mut(ptr, len))) }
}

/// # Safety
/// `ptr` must point to `len` initialized bytes.
#[unsafe(no_mangle)]
pub unsafe extern "C" fn count_words(ptr: *const u8, len: usize) -> u32 {
    let bytes = unsafe { std::slice::from_raw_parts(ptr, len) };
    match std::str::from_utf8(bytes) {
        Ok(text) => text.split_whitespace().count() as u32,
        Err(_) => u32::MAX, // invalid UTF-8: signal the error with a number
    }
}

fn main() {
    // This is how JavaScript calls these functions: only addresses and lengths.
    let text = "Wasm видит только числа";
    let ptr = buf_alloc(text.len());
    unsafe {
        std::ptr::copy_nonoverlapping(text.as_ptr(), ptr, text.len());
        println!("байтов: {}, слов: {}", text.len(), count_words(ptr, text.len()));
        buf_free(ptr, text.len());
    }
}
```

```output
байтов: 39, слов: 4
```

The string has 23 characters but 39 bytes: Cyrillic letters take two bytes each in UTF-8. JavaScript must pass exactly the length in bytes. `TextEncoder` gives it, and `string.length` won't do for this.

## Calling from JavaScript

```javascript
const { instance } = await WebAssembly.instantiateStreaming(fetch("words.wasm"));
const { memory, buf_alloc, buf_free, count_words } = instance.exports;

const bytes = new TextEncoder().encode("Wasm видит только числа");
const ptr = buf_alloc(bytes.length);
new Uint8Array(memory.buffer, ptr, bytes.length).set(bytes);
console.log(count_words(ptr, bytes.length)); // 4
buf_free(ptr, bytes.length);
```

The module's memory is exported under the name `memory`. If Rust code allocates and the module grows its linear memory, the old `memory.buffer` becomes invalid. That's why the `Uint8Array` view is created anew after every call that might allocate.

You write this code for every function that takes a string. For returned strings, structs, closures and exceptions there's even more of it. That's exactly what `wasm-bindgen` generates, which is the topic of the next lesson.

## Module size

For the browser, size matters: the module is downloaded on every page load without a cache. The settings from the binary size lesson help (`opt-level = "z"`, `lto = true`, `codegen-units = 1`, `panic = "abort"`), as does the `wasm-opt` tool from the Binaryen suite. Formatting (`format!`, `{:?}`) and panics with messages are frequent sources of extra kilobytes.

## Common mistakes

Passing Wasm the string length in JavaScript characters instead of the UTF-8 byte length. For ASCII-only text the bug is invisible, and on Cyrillic the function gets a truncated string.

Saving `new Uint8Array(memory.buffer)` in a variable and using it after calls that allocate. After memory grows the old buffer is detached, and writing to it does nothing.

Forgetting `crate-type = ["cdylib"]`. The build passes, but there's no `.wasm` file with exports.

## Exercises

1. Add a `to_upper(ptr, len) -> u64` function that returns a new string: the address in the low 32 bits, the length in the high ones. Free it from JavaScript.
2. Build the example for `wasm32-unknown-unknown` and look at the module's exports through `WebAssembly.Module.exports` in Node.js.
3. Compare the module size with the default `release` profile and with the settings from the size section.

## Sources

- [Rust and WebAssembly](https://rustwasm.github.io/docs/book/)
- [The rustc book: wasm32-unknown-unknown](https://doc.rust-lang.org/rustc/platform-support/wasm32-unknown-unknown.html)
- [MDN: WebAssembly](https://developer.mozilla.org/en-US/docs/WebAssembly)
- [WebAssembly specification](https://webassembly.github.io/spec/core/)
