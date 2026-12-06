---
id: rayon
type: lesson
title: "Data parallelism with Rayon"
level: intermediate
status: review
prerequisites: [iterators, scoped-threads, send-and-sync]
edition: 2024
source_hash: "bc0025313659"
---

# Data parallelism with Rayon

The Rayon crate turns a sequential iterator into a parallel one by replacing `iter()` with `par_iter()`. Under the hood there's a thread pool sized to the number of cores and a work-stealing algorithm: an idle thread takes part of the tasks from a busy one. The code stays close to an ordinary `map`/`filter`/`sum` chain, and the compiler still rules out data races.

## What you will learn

- Parallelize collection processing with `par_iter`, `par_iter_mut` and `into_par_iter`.
- Split recursive work into two halves with `rayon::join`.
- Understand when parallelism pays off and when it only adds overhead.

## Adding the crate

```toml
[dependencies]
rayon = "1"
```

## A parallel iterator

<!-- editorial: ignore-reason the example uses the external rayon crate; the check compiles blocks without dependencies -->
```rust,ignore
use rayon::prelude::*;

fn is_prime(n: u64) -> bool {
    n >= 2 && (2..).take_while(|d| d * d <= n).all(|d| n % d != 0)
}

fn main() {
    let count = (1..5_000_000u64).into_par_iter().filter(|&n| is_prime(n)).count();
    println!("{count}");

    let mut pixels = vec![10u8; 1920 * 1080];
    pixels.par_iter_mut().for_each(|p| *p = p.saturating_mul(2));

    let words = vec!["альфа", "бета", "гамма"];
    let lens: Vec<usize> = words.par_iter().map(|w| w.chars().count()).collect();
    println!("{lens:?}");
}
```

- `into_par_iter`, `par_iter`, `par_iter_mut` are the parallel counterparts of `into_iter`, `iter`, `iter_mut`.
- `collect` into a `Vec` preserves element order, even though elements are processed on different threads.
- Closures must be `Send + Sync`: the compiler won't let you capture an `Rc` or change an outside variable without synchronization. For accumulation use `sum`, `reduce`, `fold` or atomic types, not a shared `Vec`.

## join

`rayon::join(a, b)` runs two closures, possibly in parallel, and returns both results. It's the basis for recursive divide-and-conquer algorithms:

<!-- editorial: ignore-reason the example uses the external rayon crate -->
```rust,ignore
fn parallel_sum(xs: &[i64]) -> i64 {
    if xs.len() < 10_000 {
        return xs.iter().sum();
    }
    let (left, right) = xs.split_at(xs.len() / 2);
    let (a, b) = rayon::join(|| parallel_sum(left), || parallel_sum(right));
    a + b
}
```

The 10,000-element threshold avoids creating tasks for tiny pieces: the scheduling overhead would exceed the gain. Rayon decides whether to run the second half on another thread depending on how busy the pool is.

## The same without the crate

For simple cases the standard library and `thread::scope` are enough:

```rust
use std::thread;

fn parallel_sum(xs: &[i64]) -> i64 {
    let n = thread::available_parallelism().map(|n| n.get()).unwrap_or(4);
    let chunk = xs.len().div_ceil(n).max(1);
    thread::scope(|s| {
        let handles: Vec<_> = xs.chunks(chunk).map(|c| s.spawn(move || c.iter().sum::<i64>())).collect();
        handles.into_iter().map(|h| h.join().unwrap()).sum()
    })
}

let data: Vec<i64> = (1..=1_000_000).collect();
println!("{}", parallel_sum(&data));
```

```output
500000500000
```

Rayon is better where the pieces of work are uneven (some elements take a hundred times longer than others) or where parallelism is nested: work stealing balances the load automatically.

## When parallelism doesn't help

- The work per element is too small: adding a million numbers is faster on one thread than handing them out to eight.
- The bottleneck is memory or disk, not the processor.
- There's a lock inside the closure that all threads compete for.

Check the gain by measuring a release build. More in the chapter [Performance](../14-PERFORMANCE/01-measure-first.en.md).

## Common mistakes

Using `par_iter` for I/O, such as network requests. Rayon is designed for computation; waiting on the network calls for async code.

Collecting results through a `Mutex<Vec<T>>` inside `for_each`. `collect` does it faster and preserves order.

Calling Rayon directly from an async task. A heavy computation blocks the runtime's thread; hand it off through `spawn_blocking` or a channel.

## Exercises

1. Count word frequencies in a large text with `par_lines()` and `fold` + `reduce` over a `HashMap`.
2. Implement parallel merge sort with `rayon::join` and compare it with the standard `par_sort`.
3. Measure at what vector size the parallel sum starts beating the sequential one on your machine.

## Sources

- [rayon documentation](https://docs.rs/rayon)
- [Rayon: README and FAQ](https://github.com/rayon-rs/rayon)
- [`std::thread::available_parallelism`](https://doc.rust-lang.org/std/thread/fn.available_parallelism.html)
