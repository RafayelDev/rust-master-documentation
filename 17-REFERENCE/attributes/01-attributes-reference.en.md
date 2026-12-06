---
id: attributes-reference
type: reference
title: "Attributes"
status: review
source_hash: "5baca5cf8dde"
---

# Attributes

An attribute is metadata attached to an item of code. `#[attribute]` applies to the next item; `#![attribute]` applies to the item it sits inside (at the top of `lib.rs` or `main.rs`, to the whole crate). This page collects the built-in attributes and the most common attributes from popular crates.

## Example

```rust
#![allow(clippy::needless_return)] // crate level: only at the top of the file

use std::fmt;

#[derive(Debug, Clone, Copy, PartialEq, Eq, Hash, Default)]
#[repr(u8)]
enum Level {
    #[default]
    Info = 1,
    Warn = 2,
}

#[must_use = "результат проверки нужно обработать"]
fn validate(x: i32) -> Result<i32, String> {
    if x >= 0 { Ok(x) } else { Err(format!("{x} < 0")) }
}

#[inline]
fn double(x: i32) -> i32 {
    x * 2
}

#[deprecated(since = "0.4.0", note = "используйте double")]
#[allow(dead_code)]
fn twice(x: i32) -> i32 {
    double(x)
}

#[cfg(target_pointer_width = "64")]
const WORD: &str = "64 бита";
#[cfg(not(target_pointer_width = "64"))]
const WORD: &str = "не 64 бита";

struct Celsius(f64);

impl fmt::Display for Celsius {
    fn fmt(&self, f: &mut fmt::Formatter) -> fmt::Result {
        write!(f, "{:.1} °C", self.0)
    }
}

#[expect(unused_variables, reason = "пример ожидаемого предупреждения")]
fn main() {
    let unused = 1;
    println!("{:?} {} {}", Level::default(), Level::Warn as u8, size_of::<Level>());
    println!("{:?} {}", validate(-1), double(21));
    println!("{} {}", WORD.len() > 0, Celsius(21.456));
}
```

```output
Info 2 1
Err("-1 < 0") 42
true 21.5 °C
```

## Code generation: derive

| Attribute | What it adds |
|---|---|
| `#[derive(Debug)]` | Printing with `{:?}` |
| `#[derive(Clone, Copy)]` | Copying; `Copy` requires `Clone` |
| `#[derive(PartialEq, Eq, PartialOrd, Ord)]` | Comparison by fields in declaration order |
| `#[derive(Hash)]` | Hashing for `HashMap` and `HashSet` |
| `#[derive(Default)]` | `Default::default()`; for enums the variant is marked with `#[default]` |
| `#[derive(Serialize, Deserialize)]` | From `serde`; configured with `#[serde(...)]` |

## Conditional compilation

| Attribute | Meaning |
|---|---|
| `#[cfg(test)]` | Only under `cargo test` |
| `#[cfg(debug_assertions)]` | Only in debug builds |
| `#[cfg(feature = "x")]` | Only when the Cargo feature is enabled |
| `#[cfg(target_os = "linux")]`, `#[cfg(unix)]`, `#[cfg(windows)]` | For a platform |
| `#[cfg(all(a, b))]`, `#[cfg(any(a, b))]`, `#[cfg(not(a))]` | Combinations of conditions |
| `#[cfg_attr(condition, attribute)]` | Apply the attribute only if the condition holds |

In expressions the `cfg!(...)` macro checks a condition: it returns a `bool`, but both code paths are compiled.

## Warnings and diagnostics

| Attribute | Meaning |
|---|---|
| `#[allow(lint)]`, `#[warn(lint)]`, `#[deny(lint)]`, `#[forbid(lint)]` | The warning level for the item |
| `#[expect(lint, reason = "...")]` | Like `allow`, but warns if the expected warning doesn't occur (Rust 1.81) |
| `#[must_use]` | Warn if a function's result or a value of the type is discarded |
| `#[deprecated(since = "...", note = "...")]` | Warn on use |
| `#[diagnostic::on_unimplemented(message = "...")]` | A custom message when a type doesn't implement a trait |
| `#[track_caller]` | A panic inside the function points at the call site |

## Memory layout and FFI

| Attribute | Meaning |
|---|---|
| `#[repr(C)]` | Field layout as in C |
| `#[repr(u8)]`, `#[repr(i32)]` | The enum discriminant type |
| `#[repr(transparent)]` | The same layout as the single field |
| `#[repr(packed)]`, `#[repr(align(N))]` | No field alignment; a minimum alignment of N |
| `#[unsafe(no_mangle)]` | Don't mangle the symbol name (requires `unsafe` in the 2024 edition) |
| `#[unsafe(export_name = "...")]` | Set the symbol name |
| `#[link(name = "z")]` | Link a native library |
| `unsafe extern "C" { ... }` | A block of external function declarations (with `unsafe` in the 2024 edition) |

## Optimization

| Attribute | Meaning |
|---|---|
| `#[inline]`, `#[inline(always)]`, `#[inline(never)]` | An inlining hint |
| `#[cold]` | The function is rarely called; the optimizer moves it off the hot path |
| `#[target_feature(enable = "avx2")]` | Enable a CPU extension for one function |

## Tests and documentation

| Attribute | Meaning |
|---|---|
| `#[test]` | A test function |
| `#[should_panic(expected = "...")]` | The test passes if the function panics with this text |
| `#[ignore = "reason"]` | Skip the test unless `--ignored` is given |
| `#[doc = "..."]`, `///`, `//!` | Documentation; `///` is shorthand for `#[doc]` |
| `#[doc(hidden)]` | Hide the item from documentation |
| `#[doc(alias = "...")]` | An extra name for rustdoc search |

## Modules, macros, everything else

| Attribute | Meaning |
|---|---|
| `#[path = "file.rs"]` | Take a module from a different file |
| `#[macro_export]` | Export a `macro_rules!` macro from the crate |
| `#[proc_macro]`, `#[proc_macro_derive(Name)]`, `#[proc_macro_attribute]` | Procedural macros |
| `#[non_exhaustive]` | Outside code can't list all variants or fields; you can add new ones without breaking compatibility |
| `#[global_allocator]` | The global allocator |
| `#[panic_handler]` | The panic handler in `no_std` |
| `#![no_std]`, `#![no_main]` | No standard library, no ordinary entry point |
| `#![forbid(unsafe_code)]` | Forbid unsafe code in the crate |
| `#![recursion_limit = "256"]` | The macro expansion recursion limit |

## Crate attributes

| Attribute | Crate | Meaning |
|---|---|---|
| `#[tokio::main]`, `#[tokio::test]` | `tokio` | Async `main` and tests |
| `#[serde(rename_all = "camelCase")]`, `#[serde(default)]`, `#[serde(skip)]` | `serde` | Serialization settings |
| `#[error("...")]`, `#[from]` | `thiserror` | Error messages and conversions |
| `#[derive(Parser)]`, `#[arg(short, long)]` | `clap` | Command-line argument parsing |
| `#[instrument]` | `tracing` | A span for a function call |
| `#[wasm_bindgen]` | `wasm-bindgen` | Export to JavaScript |
| `#[pyfunction]`, `#[pyclass]` | `pyo3` | Export to Python |

## Sources

- [The Rust Reference: Attributes](https://doc.rust-lang.org/reference/attributes.html)
- [The Rust Reference: Conditional compilation](https://doc.rust-lang.org/reference/conditional-compilation.html)
- [The Rust Reference: Type layout](https://doc.rust-lang.org/reference/type-layout.html)
