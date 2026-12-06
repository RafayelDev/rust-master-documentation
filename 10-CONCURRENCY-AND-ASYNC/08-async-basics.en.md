---
id: async-basics
type: lesson
title: "async/await basics"
level: intermediate
status: review
prerequisites: [threads, closures, traits]
edition: 2024
source_hash: "a99147e82b86"
---

# async/await basics

A server holding ten thousand connections spends most of its time waiting: for data from the network, a database reply, a timer. A thread per connection means ten thousand stacks and kernel context switches. Async code lets one thread drive many tasks: while one waits, another runs. Rust has `async fn` and `.await` for this, and an external library, the async runtime, runs the tasks.

## What you will learn

- What an `async fn` returns and why nothing happens without `.await`.
- How async concurrency differs from thread parallelism.
- How to run async code with the Tokio runtime.
- When you don't need async code.

## async fn returns a Future

```rust
use std::future::Future;
use std::pin::pin;
use std::sync::Arc;
use std::task::{Context, Poll, Wake, Waker};

struct NoopWaker;
impl Wake for NoopWaker {
    fn wake(self: Arc<Self>) {}
}

fn block_on<F: Future>(fut: F) -> F::Output {
    let waker = Waker::from(Arc::new(NoopWaker));
    let mut cx = Context::from_waker(&waker);
    let mut fut = pin!(fut);
    loop {
        if let Poll::Ready(v) = fut.as_mut().poll(&mut cx) {
            return v;
        }
    }
}

async fn fetch_price(item: &str) -> u32 {
    println!("запрос цены {item}");
    item.len() as u32 * 10
}

async fn total() -> u32 {
    let a = fetch_price("чай").await;
    let b = fetch_price("кофе").await;
    a + b
}

let fut = total();
println!("футура создана");
println!("итого {}", block_on(fut));
```

```output
футура создана
запрос цены чай
запрос цены кофе
итого 140
```

Calling `total()` doesn't run the function body: it returns a value implementing `Future<Output = u32>`. The `футура создана` line is printed before any request. The body starts running only when someone polls the future; here the simplest possible `block_on` does that, in real code the runtime does. How `poll` and `Waker` work is covered in the lesson [Futures and executors](09-futures-and-executors.en.md).

`.await` inside an `async fn` means "wait for this future's result, and until it's ready, give up control". The compiler turns the function into a state machine where each `.await` is a point at which execution may pause.

## Concurrency with Tokio

Sequential `.await` calls run one after another. To wait for several operations at once, you combine them or spawn them as separate tasks:

```toml
[dependencies]
tokio = { version = "1", features = ["full"] }
```

<!-- editorial: ignore-reason the example uses the external tokio crate; the check compiles blocks without dependencies -->
```rust,ignore
use std::time::{Duration, Instant};
use tokio::time::sleep;

async fn fetch(name: &str, ms: u64) -> String {
    sleep(Duration::from_millis(ms)).await;
    format!("{name} готов")
}

#[tokio::main]
async fn main() {
    let start = Instant::now();
    let a = fetch("профиль", 300).await;
    let b = fetch("заказы", 300).await;
    println!("{a}, {b}: {:?}", start.elapsed()); // about 600 ms

    let start = Instant::now();
    let (a, b) = tokio::join!(fetch("профиль", 300), fetch("заказы", 300));
    println!("{a}, {b}: {:?}", start.elapsed()); // about 300 ms

    let handle = tokio::spawn(async { fetch("отчёт", 100).await });
    println!("{}", handle.await.unwrap());
}
```

- `#[tokio::main]` creates a runtime and runs `main` in it.
- `tokio::time::sleep(...).await` doesn't block the thread: while one future sleeps, another works.
- `tokio::join!` polls several futures within one task until all of them complete.
- `tokio::spawn` starts an independent task that the runtime may run on any of its threads; the result comes back through a `JoinHandle`.

## Concurrency and parallelism

Threads give parallelism: code literally runs on several cores at once. Async gives concurrency: many tasks make progress by taking turns. Tokio's multithreaded runtime combines both by distributing tasks across threads. But async wins at waiting, not at computing: a heavy calculation inside an `async fn` occupies the thread and stalls every task on it.

## When you don't need async

For a utility that reads a file and computes statistics, or for a number-crunching program, async adds complexity without benefit. Async pays off when a program waits on a lot of I/O at once: network servers, clients with hundreds of requests, proxies. With a few dozen connections, threads are simpler and work just as well.

## Common mistakes

Calling an `async fn` and forgetting `.await`. The compiler warns that the future is unused (`unused_must_use`), but the code compiles, and the function never runs.

Calling blocking functions in async code: `std::thread::sleep`, synchronous file reads, heavy computations. They stall the runtime's thread; use async counterparts or `spawn_blocking`.

Making everything `async` "for the future". Async code is contagious: the calling functions will have to become async too.

## Exercises

1. Run the Tokio example and compare the time of sequential `.await` calls with `join!`.
2. Replace the async `sleep` in `fetch` with `std::thread::sleep` and explain why `join!` no longer speeds things up.
3. Start ten tasks with `tokio::spawn` and collect their results into a vector.

## Sources

- [The Rust Programming Language, 17. Fundamentals of Asynchronous Programming](https://doc.rust-lang.org/book/ch17-00-async-await.html)
- [Asynchronous Programming in Rust](https://rust-lang.github.io/async-book/)
- [Tokio Tutorial](https://tokio.rs/tokio/tutorial)
- [`std::future::Future`](https://doc.rust-lang.org/std/future/trait.Future.html)
