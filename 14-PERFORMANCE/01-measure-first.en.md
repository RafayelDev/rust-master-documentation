---
id: measure-first
type: lesson
title: "Measure first: profiling"
level: intermediate
status: review
prerequisites: [benchmarks, profiles-and-build-config]
edition: 2024
source_hash: "eae27b085f23"
---

# Measure first: profiling

A guess about where a program spends its time is wrong more often than right. A profiler answers the question with facts: it stops the program hundreds of times a second, records the call stack, and shows which functions it's found in most often. This chapter on optimization starts with measurement, because without it the other techniques are applied blindly.

## What you will learn

- Prepare a release build for profiling.
- Choose a profiler for your platform.
- Read a flame graph and find hot spots.
- Tell CPU time apart from waiting on I/O.

## The workflow

1. Define a metric: time to process a file, requests per second, 99th percentile latency. "Faster" is not a metric.
2. Prepare a reproducible workload: the same input file, the same set of requests.
3. Measure the baseline several times and record the spread.
4. Take a profile and find where the time goes.
5. Change one place, repeat step 3 and compare.

Skipping step 4 is the most common mistake: someone optimizes a function that takes 2% of the time, while 60% goes to JSON parsing nobody thought about.

## A build for profiling

Profile optimized code, but with symbols, otherwise the report shows addresses instead of function names:

```toml
[profile.profiling]
inherits = "release"
debug = true
```

```text
cargo build --profile profiling
```

The `profiling` profile doesn't change the regular `release`. On Linux, adding `RUSTFLAGS="-C force-frame-pointers=yes"` helps get complete stacks: it's easier for the profiler to unwind the stack using frame pointers.

## Tools

| Platform | Tool | Comment |
|---|---|---|
| Linux | `perf` | The standard; `perf record -g`, then `perf report` |
| Linux, macOS, Windows | `samply` | Records a profile and opens it in Firefox Profiler |
| Any | `cargo flamegraph` | A wrapper over `perf` or DTrace that builds an SVG right away |
| macOS | Instruments | The Time Profiler template |
| Windows | Windows Performance Analyzer, Superluminal, VTune | WPA is free and part of the Windows SDK |

```text
cargo install samply
samply record ./target/profiling/myapp input.csv
```

## How to read a flame graph

Horizontally is the share of time, vertically is stack depth. The width of a rectangle shows how long the function was on the stack together with everything it called. Look for wide "plateaus" at the top: these are functions that spend a lot of time themselves. A wide column that narrows toward the top means the time is spread across many callees.

Typical findings in Rust programs:

- `memcpy` and `alloc`/`free`: extra copies and allocations (the next lesson);
- `core::fmt`: string formatting in a hot loop, for example in logging;
- `HashMap::insert` with `SipHasher`: the default hasher resists attacks but isn't the fastest;
- `std::io::Write::write` without a buffer: every write is a system call.

## CPU time and waiting

A sampling profiler shows what the CPU is busy with. If the program spends time waiting for the disk, the network or a lock, the CPU is idle, and the profile barely shows it. The sign is wall-clock time much larger than CPU time (`time` on Linux shows `real` versus `user` + `sys`). Then you need a different tool: tracing (`tracing` with span timings), `strace`, the off-CPU view in `samply` or WPA.

For a rough split by phases, manual timing is enough:

```rust
use std::time::Instant;

fn phase<T>(name: &str, f: impl FnOnce() -> T) -> T {
    let start = Instant::now();
    let r = f();
    eprintln!("{name}: {:?}", start.elapsed());
    r
}

let text = phase("чтение", || "a,b\n".repeat(100_000));
let rows = phase("разбор", || text.lines().count());
phase("вывод", || println!("{rows} строк"));
```

Such a measurement shows which phase dominates and tells you where to point the profiler.

## Common mistakes

Profiling a debug build. Its bottlenecks are different: iterators without inlining look expensive, though in release they cost nothing.

Measuring once. A 10% spread between runs is normal; compare the medians of several runs.

Optimizing without recording the baseline number. A week later it's impossible to say whether the change helped.

## Exercises

1. Build your program with the `profiling` profile, record a profile with `samply` or `perf`, and find the three widest functions.
2. Find the time spent on memory allocation in the profile (`alloc`, `malloc`, `HeapAlloc`) and estimate its share.
3. Compare `real` and `user` for a program that reads a large file and explain the difference.

## Sources

- [The Rust Performance Book: Profiling](https://nnethercote.github.io/perf-book/profiling.html)
- [The Rust Performance Book: Build Configuration](https://nnethercote.github.io/perf-book/build-configuration.html)
- [The Cargo Book: Profiles](https://doc.rust-lang.org/cargo/reference/profiles.html)
- [samply](https://github.com/mstange/samply)
