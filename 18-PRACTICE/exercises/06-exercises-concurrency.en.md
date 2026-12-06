---
id: exercises-concurrency
type: exercise
title: "Exercises: concurrency"
level: intermediate
status: review
edition: 2024
source_hash: "acce54c2c9b2"
---

# Exercises: concurrency

Tasks for the chapter ["Concurrency and async"](../../10-CONCURRENCY-AND-ASYNC/README.en.md): threads, `thread::scope`, channels, `Arc` and `Mutex`, atomic types. In every task check the result against a sequential version: parallel code that's sometimes wrong is worse than slow code.

## Tasks

### 1. A parallel sum of squares

Compute the sum of squares of the numbers from 1 to 10,000,000 (`u64`) in four threads with `std::thread::scope`: each thread handles its own part of the range.

Done when: the result matches `(1..=n).map(|x| x * x).sum::<u64>()`, the code has no `Arc`, and the thread count is set by one constant and the code works for any value of it from 1 to 16.

### 2. A producer and consumers

One thread reads strings from a vector and sends them into a channel. Three consumer threads take the strings and count the total number of characters. Use `std::sync::mpsc` and `Arc<Mutex<Receiver<String>>>` for the shared receiver.

Done when: the program exits on its own, without `sleep`, and the sum matches a sequential count. Explain at what moment the consumers learn there will be no more strings.

### 3. A visit counter

```rust
use std::collections::HashMap;
use std::sync::{Arc, Mutex};

struct Stats {
    hits: Mutex<HashMap<String, u64>>,
}

impl Stats {
    fn hit(&self, page: &str) {
        todo!()
    }
}

let stats = Arc::new(Stats { hits: Mutex::new(HashMap::new()) });
```

Start 8 threads, each calling `hit` 1000 times for the pages `/`, `/about`, `/blog` in turn. Print the result.

Done when: the sum of all counters is 8000, and the lock is held only while the map is being changed.

### 4. An atomic stop flag

A worker thread increments a counter in a loop until it sees an `AtomicBool` stop flag. After 100 ms the main thread sets the flag and waits for the worker to finish.

Done when: the program always exits, the worker returns its iteration count through the `JoinHandle`, and you can explain which `Ordering` you chose and whether `Relaxed` is enough here or `Release`/`Acquire` is needed.

### 5. Find the race

This code doesn't compile:

```rust,compile_fail,E0373
let mut results = Vec::new();
let handle = std::thread::spawn(|| {
    results.push(42);
});
handle.join().unwrap();
println!("{results:?}");
```

Fix it three ways: with `thread::scope`, with `move` and returning the vector from the thread, and with `Arc<Mutex<Vec<i32>>>`.

Done when: all three versions print `[42]`, and you can say which one is simplest and when each would be needed.

## Sources

- [The Rust Programming Language, chapter 16](https://doc.rust-lang.org/book/ch16-00-concurrency.html)
- [`std::thread::scope` documentation](https://doc.rust-lang.org/std/thread/fn.scope.html)
- [Rust Atomics and Locks](https://marabos.nl/atomics/)
