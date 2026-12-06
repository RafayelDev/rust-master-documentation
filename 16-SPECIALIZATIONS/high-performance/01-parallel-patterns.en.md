---
id: parallel-patterns
type: lesson
title: "Parallel computing patterns"
level: advanced
status: review
prerequisites: [scoped-threads, message-passing, rayon, measure-first]
edition: 2024
source_hash: "666270b2dd01"
---

# Parallel computing patterns

Almost any parallel algorithm is assembled from a few patterns: split the data and process the parts independently (map), combine the results (reduce), pass data through a pipeline of stages, compute prefix sums (scan). In this lesson the patterns are written with the standard library so you can see what's happening, and their Rayon counterparts come at the end. First, the question of how much you can gain at all.

## What you will learn

- Estimate the speedup limit with Amdahl's law.
- Split data into parts and process them in threads bound to a scope.
- Parallelize an operation that looks sequential at first glance: the prefix sum.
- Build a pipeline with bounded channels.

## Amdahl's law

If a fraction `p` of the work parallelizes and the rest runs sequentially, then on `n` cores the speedup is at most `1 / ((1 − p) + p / n)`:

```rust
fn amdahl(p: f64, n: f64) -> f64 {
    1.0 / ((1.0 - p) + p / n)
}

println!("ядер:       2     8    64");
for p in [0.5, 0.9, 0.99] {
    let row: Vec<String> = [2.0, 8.0, 64.0].iter().map(|&n| format!("{:5.1}", amdahl(p, n))).collect();
    println!("p = {p:<4}: {}", row.join(" "));
}
```

```output
ядер:       2     8    64
p = 0.5 :   1.3   1.8   2.0
p = 0.9 :   1.8   4.7   8.8
p = 0.99:   2.0   7.5  39.3
```

If only half the program is parallel, the speedup won't exceed two times, however many cores there are. So first measure what share of the time goes to the part you're about to parallelize (the lesson "Measure first: profiling"). Speeding up the sequential part often pays off more than adding threads.

## Split and combine

The most common pattern: break a slice into parts, process each in its own thread, combine the results. `thread::scope` lets threads borrow data from the stack, and `chunks` and `chunks_mut` split a slice without copying. The borrow checker guarantees that the mutable parts don't overlap.

A prefix sum looks sequential: each element depends on the previous one. But it can be split into two parallel passes:

```rust
use std::thread;

/// A parallel prefix sum in two passes.
fn parallel_prefix_sum(data: &mut [u64], parts: usize) {
    let chunk = data.len().div_ceil(parts);
    // Pass 1: each part computes prefix sums within itself.
    thread::scope(|s| {
        for part in data.chunks_mut(chunk) {
            s.spawn(move || {
                for i in 1..part.len() {
                    part[i] += part[i - 1];
                }
            });
        }
    });
    // Sequential and fast: a part's offset is the sum of all previous parts.
    let offsets: Vec<u64> = data
        .chunks(chunk)
        .scan(0, |acc, part| {
            let offset = *acc;
            *acc += part.last().copied().unwrap_or(0);
            Some(offset)
        })
        .collect();
    // Pass 2: add the offset to every element of the part.
    thread::scope(|s| {
        for (part, offset) in data.chunks_mut(chunk).zip(offsets) {
            s.spawn(move || part.iter_mut().for_each(|x| *x += offset));
        }
    });
}

fn main() {
    let mut small: Vec<u64> = (1..=10).collect();
    parallel_prefix_sum(&mut small, 3);
    println!("{small:?}");

    let mut big: Vec<u64> = (1..=1_000_000).collect();
    let expected: Vec<u64> = big.iter().scan(0, |acc, &x| { *acc += x; Some(*acc) }).collect();
    parallel_prefix_sum(&mut big, 8);
    println!("совпадает с последовательной: {}", big == expected);
}
```

```output
[1, 3, 6, 10, 15, 21, 28, 36, 45, 55]
совпадает с последовательной: true
```

Between the passes there's a short sequential step: one number per part. Each pass is fully parallel. The same technique (a local result, then combining and correcting) works for histograms, counting sort and partitioning by a predicate.

The comparison against the sequential version in `main` isn't a formality. The easiest way to check a parallel algorithm is to run it next to a sequential one on the same data.

## Pipeline

When processing consists of stages (read, parse, compute), each stage can go in its own thread, connected by channels. The stages work simultaneously on different elements. A `sync_channel` with bounded capacity gives backpressure: a fast stage waits until the slow one frees up room, and memory doesn't grow without limit.

```rust
use std::sync::mpsc;
use std::thread;

let (line_tx, line_rx) = mpsc::sync_channel::<String>(4);
let (num_tx, num_rx) = mpsc::sync_channel::<u64>(4);

let reader = thread::spawn(move || {
    for line in ["10", "x", "25", "7"] {
        line_tx.send(line.to_string()).unwrap();
    }
}); // line_tx is dropped: the parsing stage will see the end of the data

let parser = thread::spawn(move || {
    for line in line_rx {
        match line.parse::<u64>() {
            Ok(n) => num_tx.send(n).unwrap(),
            Err(_) => println!("пропущено: {line}"),
        }
    }
});

let total: u64 = num_rx.iter().map(|n| n * n).sum();
reader.join().unwrap();
parser.join().unwrap();
println!("сумма квадратов: {total}");
```

```output
пропущено: x
сумма квадратов: 774
```

A pipeline's throughput is bounded by its slowest stage. If parsing takes 90% of the time, a three-stage pipeline speeds the program up by at most 1.1 times. The slow stage is then parallelized internally: several parser threads read from a shared channel.

## The same with Rayon

Rayon implements these patterns with a thread pool and work stealing: a thread that frees up takes tasks from busy ones, and unequal parts even out automatically.

<!-- editorial: ignore-reason needs the rayon crate; the fragments show how the patterns map to Rayon methods -->

```rust,ignore
use rayon::prelude::*;

let total: u64 = data.par_iter().map(|x| x * x).sum(); // map + reduce
data.par_chunks_mut(4096).for_each(|part| part.sort_unstable()); // split
let (left, right) = rayon::join(|| solve(a), || solve(b)); // divide and conquer
```

Rayon has no ready-made prefix sum method. The two-pass scheme from this lesson is written in Rayon through `par_chunks_mut` and looks almost the same.

## False sharing

Two threads writing to different variables still get in each other's way if the variables sit in the same cache line (usually 64 bytes). Every write makes the cores pass the line back and forth. This is false sharing. The symptom: a parallel version with separate counters in a `[u64; N]` array runs no faster than the sequential one. The cure: accumulate the result in a thread-local variable and write it to the shared array once at the end, or align the counters to 64 bytes (`#[repr(align(64))]`, `crossbeam_utils::CachePadded`).

## Common mistakes

Splitting work into as many parts as there are cores when the parts differ in cost. One thread gets the heavy elements, and the others sit idle. Split into parts smaller than the core count, or use Rayon with work stealing.

Parallelizing work that's too small. Creating a thread and synchronizing cost microseconds. Adding a thousand numbers in one thread is faster than in eight.

Testing parallel code only on small data. Bugs at part boundaries show up when the length isn't divisible by the number of parts. Test lengths 0, 1, primes and sizes larger than the number of parts.

## Exercises

1. Check `parallel_prefix_sum` on lengths 0, 1, 7 and 1001 with 3 and 8 parts. On an empty slice the function panics: find which call does it, and fix it.
2. Write a parallel histogram of a file's bytes: each part counts its own `[u64; 256]` array, and then the arrays are added up.
3. Add a second parsing stage to the pipeline that reads from the same channel (hint: `Arc<Mutex<Receiver>>` or a channel from `crossbeam-channel`).

## Sources

- [The Rust Programming Language: Fearless Concurrency](https://doc.rust-lang.org/book/ch16-00-concurrency.html)
- [std::thread::scope documentation](https://doc.rust-lang.org/std/thread/fn.scope.html)
- [rayon crate documentation](https://docs.rs/rayon)
- [Rust Atomics and Locks](https://marabos.nl/atomics/)
