---
id: binary-size
type: lesson
title: "Binary size"
level: intermediate
status: review
prerequisites: [release-optimizations, cargo-features]
edition: 2024
source_hash: "5aea04693655"
---

# Binary size

A "Hello, world" program in Rust weighs a few hundred kilobytes in a release build, while in C it's tens. The difference isn't mainly the language: the Rust binary statically includes the standard library, formatting code, stack unwinding, and debug symbols. For a CLI utility on a server this doesn't matter, but for WebAssembly, embedded systems, and programs downloaded millions of times, every megabyte counts.

## What you will learn

- Understand what a Rust binary consists of.
- Reduce size with profile settings.
- Find large dependencies and functions with `cargo bloat`.
- Cut down generic code that bloats the binary.

## Profile settings

```toml
[profile.min-size]
inherits = "release"
opt-level = "z"     # optimize for size, not speed
lto = "fat"
codegen-units = 1
panic = "abort"     # no stack unwinding code
strip = true        # remove symbols and debug info
```

```text
cargo build --profile min-size
```

| Parameter | Effect |
|---|---|
| `strip = true` | Usually the biggest win: symbols are removed. A panic backtrace becomes less informative |
| `opt-level = "z"` or `"s"` | The compiler prefers smaller code; `"z"` also turns off loop vectorization. The program may get slower |
| `lto`, `codegen-units = 1` | Unused code is removed more precisely |
| `panic = "abort"` | Unwinding tables and code disappear |

Since Rust 1.77, the `release` profile strips debug info by default (`strip = "debuginfo"`) when `debug` is off. A full `strip = true` also removes the symbol table.

## What takes up space

The third-party `cargo-bloat` shows the largest functions and crates:

```text
cargo install cargo-bloat
cargo bloat --release -n 20            # the 20 largest functions
cargo bloat --release --crates         # each crate's share
```

Typical findings:

- `regex` with Unicode support pulls in character tables. If you only need ASCII, turn off default features and enable `std`, `perf`.
- `clap` with many features noticeably increases size; `lexopt` or `pico-args` are several times smaller if you don't need complex argument parsing.
- Serialization with `serde` generates code for every type and format.
- Many copies of one generic function for different types.

## Generic code

Each type substituted into a generic function creates a separate copy of machine code. If the function is large and called with a dozen types, the binary grows. A technique from the standard library is to move the main work into a non-generic inner function:

```rust
use std::path::Path;

pub fn file_size<P: AsRef<Path>>(path: P) -> std::io::Result<u64> {
    // The generic wrapper is thin: each copy only calls as_ref.
    fn inner(path: &Path) -> std::io::Result<u64> {
        Ok(std::fs::metadata(path)?.len())
    }
    inner(path.as_ref())
}

let missing = file_size("нет-такого-файла.txt");
let also_missing = file_size(String::from("и-такого-нет.txt"));
println!("{} {}", missing.is_err(), also_missing.is_err());
```

```output
true true
```

Calls with `&str` and `String` create two tiny copies of `file_size`, while the body of `inner` exists in a single instance. This is how `std::fs::read`, `File::open` and other functions that take `AsRef<Path>` are built. The second approach is `&dyn Trait` instead of a generic parameter wherever a dynamic call isn't on a hot path.

## Without the standard library

For microcontrollers and the smallest WebAssembly modules, `#![no_std]` is used: neither formatting nor I/O from `std` ends up in the binary. It's a separate way of writing programs, covered in the [no_std](../16-SPECIALIZATIONS/embedded/01-no-std.en.md) lesson. For WebAssembly, `wasm-opt` from Binaryen is also used to shrink the module after compilation.

## Common mistakes

Optimizing size without measuring what takes it up. `cargo bloat --crates` shows within a minute that 40% of the binary is one dependency that can be replaced or trimmed via features.

Setting `opt-level = "z"` for a program where speed matters. The code gets smaller and slower; for a server binary, `strip = true` is usually enough.

Compressing the binary with a packer like UPX and then being surprised by antivirus false positives and slow startup. In most cases this does more harm than good.

## Exercises

1. Build your utility with the `release` and `min-size` profiles and compare the file sizes.
2. Run `cargo bloat --crates` and find the largest dependency. Check whether you can turn off its default features.
3. Find a large generic function in your code that's called with several types and move its body into an inner non-generic function. Compare the size.

## Sources

- [The Cargo Book: Profiles, strip](https://doc.rust-lang.org/cargo/reference/profiles.html#strip)
- [The Rust Performance Book: Build Configuration](https://nnethercote.github.io/perf-book/build-configuration.html)
- [min-sized-rust](https://github.com/johnthagen/min-sized-rust)
- [cargo-bloat](https://github.com/RazrFalcon/cargo-bloat)
