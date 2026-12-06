---
id: threads
type: lesson
title: "Threads"
level: intermediate
status: review
prerequisites: [closures, ownership-rules]
edition: 2024
source_hash: "6f667530fb23"
---

# Threads

`std::thread::spawn` runs a function on a new operating system thread. Threads run in parallel on different cores, and the order of their work is undefined. Rust won't let threads change the same data at once without synchronization: such a program doesn't compile.

## What you will learn

- Start threads and get the result through `JoinHandle::join`.
- Pass data into a thread with `move`.
- Understand what happens when a thread panics.
- Set a thread's name and stack size with `thread::Builder`.

## spawn and join

```rust
use std::thread;

let handles: Vec<thread::JoinHandle<u64>> = (0..4)
    .map(|i| {
        thread::spawn(move || {
            let start = i * 250_000 + 1;
            (start..start + 250_000).sum::<u64>()
        })
    })
    .collect();

let parts: Vec<u64> = handles.into_iter().map(|h| h.join().unwrap()).collect();
println!("{parts:?}");
println!("{}", parts.iter().sum::<u64>());
```

```output
[31250125000, 93750125000, 156250125000, 218750125000]
500000500000
```

`spawn` returns a `JoinHandle<T>`, where `T` is the closure's result type. `join()` waits for the thread to finish and returns a `Result<T, _>`. The output order is deterministic because the results are collected in the order the threads were created, not the order they finished.

If you don't call `join`, the thread keeps working in the background, but it ends along with the process when `main` returns. Unfinished work is lost.

## move and ownership

The closure passed to `spawn` must be `'static`: the thread may outlive the function that created it. So it can't capture references to local variables:

```rust,compile_fail,E0373
use std::thread;

let names = vec!["a", "b"];
let h = thread::spawn(|| {
    println!("{}", names.len());
});
h.join().unwrap();
```

The solution is `move`, which transfers ownership into the thread. If the data is needed afterwards too, it's cloned or shared through an `Arc` (lesson [Mutex, RwLock and Arc](04-shared-state.en.md)). If the thread is guaranteed to finish before the function returns, [`thread::scope`](02-scoped-threads.en.md) is more convenient, as it allows borrowing.

## A panic in a thread

```rust
use std::thread;

let h = thread::spawn(|| {
    let v: Vec<i32> = Vec::new();
    v[0]
});
match h.join() {
    Ok(v) => println!("значение {v}"),
    Err(_) => println!("поток запаниковал"),
}
println!("main продолжает работу");
```

```output
поток запаниковал
main продолжает работу
```

A panic ends only its own thread. `join` returns `Err`, and the main thread decides what to do. The panic message is printed to `stderr`, which is why it isn't in the output above. A panic in the main thread ends the whole process.

## Builder

```rust
use std::thread;

let h = thread::Builder::new()
    .name("worker-1".into())
    .stack_size(4 * 1024 * 1024)
    .spawn(|| thread::current().name().map(String::from))
    .unwrap();
println!("{:?}", h.join().unwrap());
println!("{}", thread::available_parallelism().map(|n| n.get() > 0).unwrap_or(false));
```

```output
Some("worker-1")
true
```

The thread name appears in panic messages and in the debugger. `available_parallelism()` returns the number of threads the system can run at once; it's the usual guide for choosing a pool size.

## Common mistakes

Creating a thread for every small task. Starting a thread costs a system call and a stack allocation; thousands of tasks need a pool or [Rayon](07-rayon.en.md).

Forgetting `join` and being surprised that part of the work didn't run.

Using `unwrap()` on the result of `join` in a long-running service. A panic in one worker thread turns into a crash of the whole process.

## Exercises

1. Split a vector of a million numbers into `available_parallelism()` parts and find the maximum of each in a separate thread.
2. Make one of the threads panic and print which one, using thread names.
3. Explain why the `compile_fail` example starts compiling after adding `move`.

## Sources

- [The Rust Programming Language, 16.1. Using Threads to Run Code Simultaneously](https://doc.rust-lang.org/book/ch16-01-threads.html)
- [`std::thread`](https://doc.rust-lang.org/std/thread/index.html)
- [`std::thread::Builder`](https://doc.rust-lang.org/std/thread/struct.Builder.html)
- [Rust Atomics and Locks, 1. Basics of Rust Concurrency](https://marabos.nl/atomics/basics.html)
