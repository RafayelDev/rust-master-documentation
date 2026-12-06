---
id: fuzzing
type: lesson
title: "Fuzzing"
level: advanced
status: review
prerequisites: [property-testing, undefined-behavior-and-miri]
edition: 2024
source_hash: "effcce97f7ff"
---

# Fuzzing

A fuzzer feeds a program millions of inputs and watches for crashes. Unlike random generation, it tracks code coverage: an input that opened a new branch is saved to the corpus and becomes the basis for further mutations. That way a fuzzer reaches deep parsing branches within minutes, where a random string would almost never get. In Rust the standard tool is `cargo-fuzz` on top of libFuzzer.

## What you will learn

- Set up `cargo-fuzz` and write a fuzz target.
- Fuzz structured inputs with `arbitrary`.
- Work with the corpus and reproduce crashes.
- Understand what fuzzing finds in Rust code.

## What a fuzzer finds in Rust

Safe Rust doesn't allow out-of-bounds memory access, but a fuzzer still finds plenty of bugs:

- panics: `unwrap` on `None`, an index past the end of a slice, overflow in a debug build, `slice[a..b]` with `a > b`;
- infinite loops and exponential time on a specially crafted input;
- allocation by a size from a header: the file says "length 4 GB", and the program tries to allocate it;
- undefined behavior in unsafe code, if the build uses the address sanitizer (`cargo-fuzz` builds that way by default).

For format parsers, decoders and anything that reads untrusted data, fuzzing is one of the most productive kinds of testing.

## Setup

`cargo-fuzz` requires a nightly compiler because it uses sanitizer flags. Linux and macOS are supported; on Windows it's usually run in WSL.

```text
cargo install cargo-fuzz
cargo fuzz init                  # creates a fuzz/ folder with its own Cargo.toml
cargo fuzz add parse_header      # a new target fuzz/fuzz_targets/parse_header.rs
cargo +nightly fuzz run parse_header
```

A fuzz target receives a byte slice:

<!-- editorial: ignore-reason needs the libfuzzer-sys crate and a nightly build through cargo-fuzz -->

```rust,ignore
#![no_main]
use libfuzzer_sys::fuzz_target;

fuzz_target!(|data: &[u8]| {
    // It doesn't matter what parsing returned: what matters is that it didn't panic.
    let _ = mylib::parse_header(data);
});
```

A crash is saved to `fuzz/artifacts/parse_header/crash-<hash>`. You can replay it with `cargo +nightly fuzz run parse_header fuzz/artifacts/parse_header/crash-<hash>`, and minimize it with `cargo fuzz tmin`.

## Structured inputs

If a function takes a structure rather than bytes, the `arbitrary` crate builds it from the fuzzer's bytes:

<!-- editorial: ignore-reason needs the arbitrary and libfuzzer-sys crates, plus the mylib library under test -->

```rust,ignore
#![no_main]
use arbitrary::Arbitrary;
use libfuzzer_sys::fuzz_target;

#[derive(Debug, Arbitrary)]
enum Op {
    Insert(u16, u32),
    Remove(u16),
    Get(u16),
}

fuzz_target!(|ops: Vec<Op>| {
    let mut ours = mylib::SmallMap::new();
    let mut reference = std::collections::BTreeMap::new();
    for op in ops {
        match op {
            Op::Insert(k, v) => assert_eq!(ours.insert(k, v), reference.insert(k, v)),
            Op::Remove(k) => assert_eq!(ours.remove(&k), reference.remove(&k)),
            Op::Get(k) => assert_eq!(ours.get(&k), reference.get(&k)),
        }
    }
});
```

This is differential fuzzing: your own data structure is compared with the reference one from `std` on a random sequence of operations. This is how custom collections, caches and allocators get checked.

## The corpus and CI

The corpus in `fuzz/corpus/<target>/` is a set of inputs with different coverage. Seed it with real files: a few valid PNGs give the fuzzer more than an empty start. After a long run, the corpus is minimized with `cargo fuzz cmin`.

In CI, run a short fuzzing session on every pull request (`-- -max_total_time=60`) and a long one on a schedule. Google's OSS-Fuzz project fuzzes open-source projects continuously for free and already supports `cargo-fuzz`.

## Common mistakes

Fuzzing a function that panics on invalid input by design. The fuzzer finds it within a second and stops. First make the parser return `Err`.

Not limiting sizes: a target that allocates `len` bytes from a header runs out of memory. Check the size before allocating, as you would for a real untrusted file.

Fuzzing without debug checks. `cargo fuzz` enables `debug-assertions` by default; don't turn them off, they catch overflows.

## Exercises

1. Write a fuzz target for the `"12:30"` parsing function from the rustdoc lesson and find an input that causes a panic, if there is one.
2. Do differential fuzzing of your own stack or queue implementation against `Vec` or `VecDeque`.
3. Add a few valid inputs to the corpus by hand and compare how fast coverage grows (`cov` in the libFuzzer output).

## Sources

- [Rust Fuzz Book](https://rust-fuzz.github.io/book/)
- [arbitrary crate documentation](https://docs.rs/arbitrary)
- [libFuzzer](https://llvm.org/docs/LibFuzzer.html)
- [OSS-Fuzz](https://google.github.io/oss-fuzz/)
