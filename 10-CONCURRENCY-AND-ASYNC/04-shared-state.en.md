---
id: shared-state
type: lesson
title: "Mutex, RwLock and Arc"
level: intermediate
status: review
prerequisites: [threads, rc-and-arc, interior-mutability]
edition: 2024
source_hash: "e94519fe25aa"
---

# Mutex, RwLock and Arc

Sometimes it's more convenient not to pass data around but to keep it in one place: a cache, counters, a shared registry. Two tools give several threads access to it: `Arc` provides shared ownership across threads, and `Mutex` or `RwLock` guarantees that only one thread changes the data at any moment.

## What you will learn

- Protect data with a `Mutex` and understand how the lock guard works.
- Choose between `Mutex` and `RwLock`.
- Understand lock poisoning and how to deal with it.
- Avoid deadlocks.

## Arc<Mutex<T>>

```rust
use std::collections::HashMap;
use std::sync::{Arc, Mutex};
use std::thread;

let counts: Arc<Mutex<HashMap<String, u32>>> = Arc::new(Mutex::new(HashMap::new()));
let pages = ["/", "/about", "/", "/blog", "/", "/blog"];

let handles: Vec<_> = pages
    .chunks(2)
    .map(|chunk| {
        let counts = Arc::clone(&counts);
        let chunk: Vec<String> = chunk.iter().map(|s| s.to_string()).collect();
        thread::spawn(move || {
            for page in chunk {
                *counts.lock().unwrap().entry(page).or_insert(0) += 1;
            }
        })
    })
    .collect();

for h in handles {
    h.join().unwrap();
}

let mut result: Vec<_> = counts.lock().unwrap().clone().into_iter().collect();
result.sort();
println!("{result:?}");
```

```output
[("/", 3), ("/about", 1), ("/blog", 2)]
```

`lock()` blocks the thread while the mutex is held and returns a `MutexGuard`. The data is reachable through it, and when the guard is dropped the lock is released. You can't get to the data bypassing `lock()`: `Mutex<T>` owns the `T`, and the type offers no other path to it. That's how Rust ties data to the lock that protects it.

## Short critical sections

Hold the lock for as little time as possible:

```rust
use std::sync::Mutex;

let log = Mutex::new(Vec::<String>::new());

fn expensive(n: u32) -> String {
    format!("результат {}", n * n)
}

for n in 1..=3 {
    let line = expensive(n);
    log.lock().unwrap().push(line);
}
println!("{:?}", log.lock().unwrap());
```

```output
["результат 1", "результат 4", "результат 9"]
```

The expensive computation runs before taking the lock, and only `push` happens inside it. If `expensive` were called under the lock, other threads would wait all that time.

## RwLock

`RwLock` allows many readers at once or one writer:

```rust
use std::sync::{Arc, RwLock};
use std::thread;

let config = Arc::new(RwLock::new(String::from("v1")));

let readers: Vec<_> = (0..3)
    .map(|_| {
        let c = Arc::clone(&config);
        thread::spawn(move || c.read().unwrap().len())
    })
    .collect();
let total: usize = readers.into_iter().map(|h| h.join().unwrap()).sum();

*config.write().unwrap() = String::from("v2-final");
println!("{total} {}", config.read().unwrap());
```

```output
6 v2-final
```

`RwLock` wins when reads vastly outnumber writes and each read takes noticeable time. For short operations a plain `Mutex` is often no slower: tracking readers has a cost too. Measure on your own workload.

## Poisoning

If a thread panics while holding a lock, the mutex is marked as poisoned: the data may have been left in an inconsistent state. The next `lock()` returns `Err(PoisonError)`. That's why the examples use `unwrap()`: a panic in one thread becomes a panic in the next one that touches the same data. If the state can be checked and repaired, use `lock().unwrap_or_else(|e| e.into_inner())`.

## Deadlock

Two threads that take locks A and B in different orders can wait for each other forever. The compiler doesn't detect this. Rules that help:

- always take several locks in the same order;
- don't call code under a lock that may take another lock (callbacks, trait methods);
- don't hold a guard longer than needed; drop it explicitly with `drop(guard)` if necessary.

## Common mistakes

A `Mutex` in single-threaded code. For interior mutability without threads, `RefCell` is enough.

Holding a `MutexGuard` across an `.await` in async code. The standard `MutexGuard` doesn't implement `Send`, and the task can't move to another thread; that needs an async mutex or restructuring the code.

`let _ = m.lock().unwrap();` in hopes of holding the lock. The value is dropped immediately; you need `let _guard`.

## Exercises

1. Rewrite the page counter example so that each thread counts its own `HashMap` locally, and the merge happens under the lock once.
2. Simulate a deadlock with two `Mutex` values and two threads, then fix the lock order.
3. Make one thread panic while holding the lock, and recover the data with `into_inner`.

## Sources

- [The Rust Programming Language, 16.3. Shared-State Concurrency](https://doc.rust-lang.org/book/ch16-03-shared-state.html)
- [`std::sync::Mutex`](https://doc.rust-lang.org/std/sync/struct.Mutex.html)
- [`std::sync::RwLock`](https://doc.rust-lang.org/std/sync/struct.RwLock.html)
- [Rust Atomics and Locks, 1. Locking: Mutexes and RwLocks](https://marabos.nl/atomics/basics.html#locking)
