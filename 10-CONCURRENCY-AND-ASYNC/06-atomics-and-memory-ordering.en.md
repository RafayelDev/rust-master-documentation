---
id: atomics-and-memory-ordering
type: lesson
title: "Atomics and memory ordering"
level: advanced
status: review
prerequisites: [shared-state, send-and-sync]
edition: 2024
source_hash: "ad03692f3a1a"
---

# Atomics and memory ordering

For a request counter a `Mutex<u64>` is overkill: a lock for the sake of a single add instruction. Atomic types (`AtomicU64`, `AtomicBool`, `AtomicUsize`) perform reads, writes and updates as indivisible processor operations. The difficulty lies elsewhere: each operation takes an `Ordering` parameter, and it determines what other threads will see in the rest of memory.

## What you will learn

- Use atomic counters and flags with `fetch_add`, `load`, `store`.
- Perform a conditional update with `compare_exchange`.
- Understand the difference between `Relaxed`, `Acquire`/`Release` and `SeqCst`.
- Know when atomics beat a lock and when they don't.

## A counter

```rust
use std::sync::atomic::{AtomicU64, Ordering};
use std::thread;

static REQUESTS: AtomicU64 = AtomicU64::new(0);

thread::scope(|s| {
    for _ in 0..4 {
        s.spawn(|| {
            for _ in 0..10_000 {
                REQUESTS.fetch_add(1, Ordering::Relaxed);
            }
        });
    }
});
println!("{}", REQUESTS.load(Ordering::Relaxed));
```

```output
40000
```

`fetch_add` adds and returns the old value in a single indivisible operation. Atomic types implement `Sync` and change through `&self`, so they can go into a `static` without a `Mutex`. `Relaxed` is enough here: we care only about the counter's final value, not its order relative to other data.

## compare_exchange

```rust
use std::sync::atomic::{AtomicU32, Ordering};

fn record_max(max: &AtomicU32, value: u32) {
    let mut current = max.load(Ordering::Relaxed);
    while value > current {
        match max.compare_exchange_weak(current, value, Ordering::Relaxed, Ordering::Relaxed) {
            Ok(_) => break,
            Err(actual) => current = actual,
        }
    }
}

let max = AtomicU32::new(0);
std::thread::scope(|s| {
    for chunk in [[3, 9, 1], [7, 2, 8], [5, 12, 4]] {
        let max = &max;
        s.spawn(move || {
            for v in chunk {
                record_max(max, v);
            }
        });
    }
});
println!("{}", max.load(Ordering::Relaxed));
```

```output
12
```

`compare_exchange(old, new, ...)` writes `new` only if the current value equals `old`, and reports whether it succeeded. If another thread changed the value in the meantime, we get the current one and try again. The `_weak` variant may occasionally fail spuriously but is cheaper on some processors; in a loop that doesn't matter. For a maximum there's a ready-made `fetch_max`, but the loop technique works for any conditional update.

## Memory ordering

The processor and the compiler reorder memory operations if that doesn't change the result for the current thread. Another thread may see the changes in a different order. `Ordering` restricts such reordering:

- `Relaxed`: only atomicity of the operation itself, with no ordering guarantees relative to other memory accesses. Fits counters and statistics.
- `Release` (on a store) and `Acquire` (on a load) form a pair: everything a thread wrote before `store(Release)` is visible to another thread after a `load(Acquire)` that returned that value. This is how data readiness is published.
- `SeqCst`: a single total order of all `SeqCst` operations across all threads. The strictest and easiest to reason about.

```rust
use std::sync::atomic::{AtomicBool, Ordering};
use std::thread;

static mut DATA: u64 = 0;
static READY: AtomicBool = AtomicBool::new(false);

thread::scope(|s| {
    s.spawn(|| {
        unsafe { DATA = 42 };
        READY.store(true, Ordering::Release);
    });
    s.spawn(|| {
        while !READY.load(Ordering::Acquire) {
            std::hint::spin_loop();
        }
        println!("{}", unsafe { DATA });
    });
});
```

```output
42
```

The `Release`/`Acquire` pair guarantees that the second thread, having seen `READY == true`, also sees `DATA = 42`. With `Relaxed` on both operations there's no guarantee: on processors with a weak memory model (ARM) the second thread could read the old value of `DATA`. The example uses `static mut` and `unsafe` only to show the mechanism; ordinary code passes data through a `Mutex`, a channel or a `OnceLock`.

## When to use them

Atomics are good for single values: counters, stop flags, ID generators. As soon as two values must change consistently, use a `Mutex`: building a correct structure out of several atomic variables is very hard. If you're unsure which `Ordering` to pick, use `SeqCst`, and relax it only with justification and tests.

## Common mistakes

Doing a `load` followed by a `store` instead of a single `fetch_add` or `compare_exchange`. Another thread can step in between, and the update is lost.

Using `Relaxed` for a flag that announces other data is ready. You need a `Release`/`Acquire` pair.

Writing busy-waiting (`while !flag.load(..) {}`) in ordinary code. It burns a core; for waiting there are `Condvar`, channels and `thread::park`.

## Exercises

1. Make a unique ID generator on an `AtomicU64` and check across eight threads that there are no duplicates.
2. Implement a stop flag: worker threads loop until an `AtomicBool` becomes `true`.
3. Rewrite `record_max` with `fetch_max` and compare the code.

## Sources

- [`std::sync::atomic`](https://doc.rust-lang.org/std/sync/atomic/index.html)
- [`std::sync::atomic::Ordering`](https://doc.rust-lang.org/std/sync/atomic/enum.Ordering.html)
- [The Rustonomicon: Atomics](https://doc.rust-lang.org/nomicon/atomics.html)
- [Rust Atomics and Locks, 3. Memory Ordering](https://marabos.nl/atomics/memory-ordering.html)
