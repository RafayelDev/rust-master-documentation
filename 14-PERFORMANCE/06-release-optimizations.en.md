---
id: release-optimizations
type: lesson
title: "LTO, codegen-units and PGO"
level: advanced
status: review
prerequisites: [profiles-and-build-config, measure-first, monomorphization-and-dispatch]
edition: 2024
source_hash: "0f2f41e82f90"
---

# LTO, codegen-units and PGO

The default `release` profile strikes a compromise between program speed and build time. Three settings shift it toward program speed: link-time optimization (LTO), a single codegen unit, and profile-guided optimization (PGO). Each makes the build longer, and the gain depends on the program, so enable them one at a time and measure.

## What you will learn

- Understand what `lto` and `codegen-units` do.
- Configure a profile for the final build.
- Build a program with PGO.
- Judge which setting is worth the extra build time.

## Codegen units

rustc splits a crate into parts (codegen units) and optimizes them in parallel. In `release` there are 16 by default. Parallelism speeds up the build, but the optimizer can't see across part boundaries: a function from one part can't be inlined into another. `codegen-units = 1` gives LLVM the whole crate at once: the build runs on one thread, and the code often comes out a bit faster and smaller.

## LTO

Normally each crate is optimized separately, and a function from a dependency is inlined into your code only if it's generic or marked `#[inline]`. LTO defers some optimizations until link time, when all of the program's code is visible.

| Value | What it does |
|---|---|
| `lto = false` (default) | Local "thin" LTO within the crate |
| `lto = "thin"` | Cross-crate thin LTO: parallel, nearly the same effect as fat |
| `lto = true` or `"fat"` | All of the program's code is optimized as one unit; the longest build |
| `lto = "off"` | No LTO |

## A release profile

```toml
[profile.release]
codegen-units = 1
lto = "fat"
panic = "abort"

# A fast optimized build for day-to-day work.
[profile.fast-release]
inherits = "release"
codegen-units = 16
lto = false
incremental = true
```

`panic = "abort"` removes the stack unwinding code: the binary gets smaller, and some optimizations become possible. The cost: a panic terminates the process immediately, without running destructors, and `catch_unwind` stops working. For servers that get restarted by an orchestrator this is often acceptable; for libraries the application makes the decision.

Separately there's `opt-level`: `3` by default in release, `2` sometimes produces smaller code at the same speed, and `"s"` and `"z"` optimize for size (the last lesson of the chapter).

## PGO

Profile-guided optimization first builds an instrumented program that records which branches and functions are used most. Then the compiler rebuilds the program with that data: hot code is inlined and laid out more compactly, and cold code is moved aside.

```text
rustup component add llvm-tools-preview
cargo install cargo-pgo

cargo pgo build                         # 1. instrumented build
./target/x86_64-unknown-linux-gnu/release/myapp bench-input.json   # 2. typical workload
cargo pgo optimize                      # 3. build with the profile
```

Without `cargo-pgo`, the same is done with the flags `-Cprofile-generate=/tmp/pgo` and `-Cprofile-use=merged.profdata`, and `llvm-profdata merge` merges the profiles.

The key part of PGO is the workload in step 2. It must resemble the real one: a profile taken on a test set of three requests optimizes the program for those three requests. rustc itself is built with PGO; programs with lots of branching usually gain noticeably: compilers, interpreters, databases. For a numeric loop that's already vectorized, the difference may be within noise.

## The order of steps

1. Measure the baseline speed (`cargo bench` or a load test).
2. Enable `codegen-units = 1` and `lto = "thin"`, measure again and record the build time.
3. Try `lto = "fat"`, then `panic = "abort"` if it's acceptable.
4. If the previous steps gained little and the program is branchy, try PGO.

Compare each change with the previous one. Don't keep a setting that doubled the build time and had no measurable effect.

## Common mistakes

Enabling `lto = "fat"` and `codegen-units = 1` in the profile used during development. Every rebuild takes minutes; keep a separate profile for day-to-day work.

Setting `panic = "abort"` when the program relies on `catch_unwind`, for example a web server that isolates a panic in a request handler.

Taking the PGO profile on a debug workload or a single short run. A profile that doesn't reflect real work can slow the program down.

## Exercises

1. Build your project with default settings and with `codegen-units = 1`, `lto = "fat"`. Compare build time, binary size and speed on a benchmark.
2. Build a program with `panic = "abort"` and check that destructors no longer run on a panic.
3. Run the three `cargo pgo` steps for a program that parses many input files and compare the result with a regular release build.

## Sources

- [The Cargo Book: Profiles](https://doc.rust-lang.org/cargo/reference/profiles.html)
- [The rustc book: Codegen options](https://doc.rust-lang.org/rustc/codegen-options/index.html)
- [The rustc book: Profile-guided Optimization](https://doc.rust-lang.org/rustc/profile-guided-optimization.html)
- [The Rust Performance Book: Build Configuration](https://nnethercote.github.io/perf-book/build-configuration.html)
