---
id: benchmarks
type: lesson
title: "Benchmarks with criterion"
level: intermediate
status: review
prerequisites: [unit-tests, profiles-and-build-config]
edition: 2024
source_hash: "d2107a32f129"
---

# Benchmarks with criterion

Timing a single call with `Instant::now()` tells you almost nothing, because the result depends on cache warm-up, CPU frequency, and whether the optimizer threw away all the computed code. Criterion handles these problems: it warms up the code, repeats the measurement many times, computes a confidence interval, and compares with the previous run. The built-in `#[bench]` is still unstable, so on stable Rust criterion became the standard.

## What you will learn

- Write benchmarks with criterion and run them with `cargo bench`.
- Keep the optimizer from deleting the measured code.
- Compare variants and parameterize a benchmark by input size.
- Read the report and understand when a difference can be trusted.

## Why a manual measurement misleads

```rust
use std::hint::black_box;
use std::time::Instant;

fn sum_squares(v: &[u64]) -> u64 {
    v.iter().map(|x| x * x).sum()
}

let data: Vec<u64> = (0..10_000).collect();

let start = Instant::now();
for _ in 0..1_000 {
    // Without black_box the compiler may compute the result once or not at all.
    black_box(sum_squares(black_box(&data)));
}
let per_iter = start.elapsed() / 1_000;
println!("{per_iter:?} на итерацию");
```

`std::hint::black_box` is a hint telling the optimizer to treat a value as used in some unknown way. Without it, in a release build a loop whose result goes nowhere may disappear, and you measure nothing. But even with `black_box`, this measurement doesn't tell you how stable the result is: a single number without its spread can't be compared with another number.

## A criterion benchmark

```toml
[dev-dependencies]
criterion = "0.5"

[[bench]]
name = "sum"
harness = false
```

`harness = false` turns off the built-in test harness: criterion generates the benchmark's `main`.

<!-- editorial: ignore-reason needs the criterion crate from dev-dependencies and a run through cargo bench -->

```rust,ignore
// benches/sum.rs
use criterion::{criterion_group, criterion_main, BenchmarkId, Criterion};
use std::hint::black_box;

fn sum_loop(v: &[u64]) -> u64 {
    let mut s = 0;
    for x in v {
        s += x * x;
    }
    s
}

fn sum_iter(v: &[u64]) -> u64 {
    v.iter().map(|x| x * x).sum()
}

fn bench_sum(c: &mut Criterion) {
    let mut group = c.benchmark_group("sum_squares");
    for size in [100, 10_000, 1_000_000] {
        let data: Vec<u64> = (0..size).collect();
        group.bench_with_input(BenchmarkId::new("loop", size), &data, |b, d| {
            b.iter(|| sum_loop(black_box(d)))
        });
        group.bench_with_input(BenchmarkId::new("iter", size), &data, |b, d| {
            b.iter(|| sum_iter(black_box(d)))
        });
    }
    group.finish();
}

criterion_group!(benches, bench_sum);
criterion_main!(benches);
```

```text
cargo bench                       # all benchmarks
cargo bench -- sum_squares/iter   # by filter
cargo bench -- --save-baseline before
cargo bench -- --baseline before  # compare with the saved one
```

Data setup is moved outside `b.iter`, so only the call is measured. If setup is needed on every iteration (for example, the function sorts a vector in place), use `b.iter_batched`.

## How to read the result

For each benchmark criterion prints three time values: the lower bound, the estimate and the upper bound of the confidence interval. On a repeated run it adds the change relative to the previous result and a verdict: improvement, regression, or "no change in performance detected". An HTML report with charts is at `target/criterion/report/index.html`.

A difference can be trusted when the intervals don't overlap and the result repeats. A 2% difference on a laptop with a browser running in the background is most often noise. For stable measurements, close heavy programs, plug in the power, and don't compare numbers from different machines.

## Common mistakes

Measuring a debug build. `cargo bench` builds with the `bench` profile, which inherits from `release`; do manual measurements only with `--release`.

Measuring together with data setup. Generating a million numbers takes longer than summing them, and the benchmark measures the generator.

Trusting a microbenchmark more than a profile of the real application. A function that got 30% faster in a benchmark may take 0.1% of the program's time. Profile first, then optimize.

## Exercises

1. Add criterion to your project and compare two variants of one function on three input sizes.
2. Remove `black_box` from the benchmark and see how the result changes in a release build.
3. Save a baseline, make a change, and compare against it with `--baseline`.

## Sources

- [Criterion.rs User Guide](https://bheisler.github.io/criterion.rs/book/)
- [std::hint::black_box](https://doc.rust-lang.org/std/hint/fn.black_box.html)
- [The Cargo Book: `cargo bench`](https://doc.rust-lang.org/cargo/commands/cargo-bench.html)
- [The Rust Performance Book: Benchmarking](https://nnethercote.github.io/perf-book/benchmarking.html)
