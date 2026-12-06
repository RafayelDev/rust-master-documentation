---
id: scoped-threads
type: lesson
title: "Scoped threads: thread::scope"
level: intermediate
status: review
prerequisites: [threads, references-and-borrowing]
edition: 2024
source_hash: "9910f0915e08"
---

<!-- editorial: disable-file TRM003 "scope" here is the thread::scope construct, not variable scope -->

# Scoped threads: thread::scope

`thread::spawn` requires `'static`, so a thread can't borrow local data. `thread::scope` lifts this restriction: all threads created inside the scope are guaranteed to finish before it ends, and the compiler lets them take references to anything that outlives the scope.

## What you will learn

- Start threads that borrow local variables, without `Arc` or cloning.
- Split a slice into parts and process them in parallel with `chunks` and `chunks_mut`.
- Understand how the borrowing rules work across threads.

## Borrowing in threads

```rust
use std::thread;

let words = vec!["ржавчина", "железо", "сталь", "медь", "олово"];
let threshold = 5;

let (long, short) = thread::scope(|s| {
    let long = s.spawn(|| words.iter().filter(|w| w.chars().count() > threshold).count());
    let short = s.spawn(|| words.iter().filter(|w| w.chars().count() <= threshold).count());
    (long.join().unwrap(), short.join().unwrap())
});

println!("{long} {short} {}", words.len());
```

```output
2 3 5
```

Both threads read `words` and `threshold` by reference. After `scope` the vector is available again. If you don't call `join` explicitly inside the scope, `scope` waits for all threads by itself before returning.

## Parallel writes to parts of a slice

Mutable borrows work too, as long as each thread gets its own non-overlapping part of the data:

```rust
use std::thread;

let mut pixels: Vec<u8> = (0..=15).collect();

thread::scope(|s| {
    for chunk in pixels.chunks_mut(4) {
        s.spawn(move || {
            for p in chunk.iter_mut() {
                *p = 255 - *p;
            }
        });
    }
});

println!("{pixels:?}");
```

```output
[255, 254, 253, 252, 251, 250, 249, 248, 247, 246, 245, 244, 243, 242, 241, 240]
```

`chunks_mut` returns non-overlapping `&mut [u8]` slices, and the compiler knows they don't overlap. Each thread receives its slice through `move`. Trying to give two threads `&mut pixels` as a whole won't compile (E0499).

## How this differs from spawn

| | `thread::spawn` | `thread::scope` |
|---|---|---|
| Closure lifetime | `'static` | Can borrow data from outside the scope |
| Waiting for completion | Explicit `join`, otherwise the thread lives on | Automatic at the end of the scope |
| Fits | Long-running background threads | Parallel data processing within one function |

## A panic in a scope

If one of the scope's threads panics and nobody took its result with `join`, `scope` panics itself after all threads have finished. That way the error isn't lost.

## Common mistakes

Trying to return from `scope` a reference obtained inside a thread to data created inside the scope. The scope's data lives no longer than the scope itself.

Creating a thread for every element of a large slice. Split the data into as many parts as there are cores, and for arbitrary nesting use [Rayon](07-rayon.en.md).

Forgetting `move` in a loop over `chunks_mut`. Without it the closure tries to borrow the loop variable `chunk`, which lives shorter than the thread.

## Exercises

1. Count letter frequencies in a text by splitting it into four parts and merging the results of four `HashMap`s.
2. Rewrite the number-sum example from the lesson [Threads](01-threads.en.md) using `thread::scope` and a slice.
3. Check what happens if one thread in a scope panics and `join` isn't called for it.

## Sources

- [`std::thread::scope`](https://doc.rust-lang.org/std/thread/fn.scope.html)
- [The Rust Programming Language, 16.1. Using Threads to Run Code Simultaneously](https://doc.rust-lang.org/book/ch16-01-threads.html)
- [Rust Atomics and Locks, 1. Scoped Threads](https://marabos.nl/atomics/basics.html#scoped-threads)
