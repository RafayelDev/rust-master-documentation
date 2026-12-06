---
id: tokio
type: lesson
title: "Tokio in practice"
level: intermediate
status: review
prerequisites: [async-basics]
edition: 2024
source_hash: "7d3055a47514"
---

# Tokio in practice

Tokio is the most widely used async runtime for Rust. axum, tonic, reqwest, sqlx and most networking crates are built on it. This lesson collects what you need for a first service: runtime setup, network I/O, tasks, async channels and mutexes, and running blocking code.

## What you will learn

- Choose the crate's feature set and the runtime flavor.
- Write a TCP server that serves each connection in a separate task.
- Exchange data between tasks through `tokio::sync::mpsc` and protect shared state.
- Run blocking code with `spawn_blocking`.

## Adding the crate

```toml
[dependencies]
tokio = { version = "1", features = ["full"] }
```

`full` enables everything: networking, timers, filesystem, processes, macros. Libraries enable only what they need, for example `["rt", "net", "macros"]`, so as not to make users compile extra code.

By default `#[tokio::main]` creates a multithreaded runtime with one worker thread per core. `#[tokio::main(flavor = "current_thread")]` runs all tasks on one thread; that's convenient for tests and simple utilities.

## An echo server

<!-- editorial: ignore-reason the example uses the external tokio crate and opens a network port -->
```rust,ignore
use tokio::io::{AsyncBufReadExt, AsyncWriteExt, BufReader};
use tokio::net::TcpListener;

#[tokio::main]
async fn main() -> std::io::Result<()> {
    let listener = TcpListener::bind("127.0.0.1:7878").await?;
    println!("слушаю 127.0.0.1:7878");

    loop {
        let (socket, addr) = listener.accept().await?;
        tokio::spawn(async move {
            let (reader, mut writer) = socket.into_split();
            let mut lines = BufReader::new(reader).lines();
            while let Ok(Some(line)) = lines.next_line().await {
                if writer.write_all(format!("{line}\n").as_bytes()).await.is_err() {
                    break;
                }
            }
            println!("{addr} отключился");
        });
    }
}
```

Each connection is served by its own task created with `tokio::spawn`. A task weighs a few hundred bytes, not megabytes of stack, so thousands of connections are no problem. `into_split` splits the socket into read and write halves. You can test the server with `nc 127.0.0.1 7878` or `telnet`.

## Channels and shared state

<!-- editorial: ignore-reason the example uses the external tokio crate -->
```rust,ignore
use std::collections::HashMap;
use std::sync::{Arc, Mutex};
use tokio::sync::mpsc;

#[tokio::main]
async fn main() {
    let (tx, mut rx) = mpsc::channel::<(String, u32)>(100);
    let stats: Arc<Mutex<HashMap<String, u32>>> = Arc::default();

    let writer = {
        let stats = Arc::clone(&stats);
        tokio::spawn(async move {
            while let Some((key, n)) = rx.recv().await {
                *stats.lock().unwrap().entry(key).or_default() += n;
            }
        })
    };

    for i in 0..10 {
        let tx = tx.clone();
        tokio::spawn(async move {
            tx.send((format!("worker-{}", i % 3), 1)).await.unwrap();
        });
    }
    drop(tx);
    writer.await.unwrap();
    println!("{:?}", stats.lock().unwrap().len());
}
```

- `tokio::sync::mpsc::channel(n)` is a bounded async channel: `send(...).await` waits when the queue is full without blocking the thread.
- The standard `std::sync::Mutex` is fine if the lock is held briefly and doesn't cross an `.await`. The Tokio documentation recommends this too.
- `tokio::sync::Mutex` is needed only if the guard has to be held across an `.await`. It's slower than the standard one.
- For other patterns there's `oneshot` (a single reply), `broadcast` (to every subscriber) and `watch` (the latest value).

## Blocking code

<!-- editorial: ignore-reason the example uses the external tokio crate -->
```rust,ignore
let hash = tokio::task::spawn_blocking(move || {
    expensive_password_hash(&password)
})
.await
.unwrap();
```

`spawn_blocking` runs the closure on a separate thread pool meant for blocking operations. Synchronous libraries, heavy computations and file work through `std::fs` go there. Without it the task occupies a worker thread, and the other tasks on it wait.

## Tests

<!-- editorial: ignore-reason the example uses the external tokio crate -->
```rust,ignore
#[tokio::test]
async fn echo_returns_line() {
    let result = process("ping").await;
    assert_eq!(result, "ping");
}
```

`#[tokio::test]` creates a single-threaded runtime for each test. For time-dependent tests, the `test-util` feature and `tokio::time::pause()` are useful: time stops, and an hour-long `sleep` completes instantly.

## Common mistakes

Creating a runtime inside an async function (`Runtime::new().block_on(...)`). Tokio panics: nested runtimes are forbidden. Use `.await` or `spawn_blocking`.

Holding a `std::sync::MutexGuard` across an `.await`. The task stops being `Send`, and `tokio::spawn` won't compile.

Forgetting that a task created with `spawn` keeps running after its `JoinHandle` is dropped. To stop it, call `handle.abort()` or use the cancellation mechanisms from the lesson [Cancellation, timeouts, select and backpressure](11-async-patterns.en.md).

## Exercises

1. Turn the echo server into a chat: each line is sent to all connected clients through `broadcast`.
2. Limit the number of concurrent connections to a hundred with `tokio::sync::Semaphore`.
3. Write a test with `tokio::time::pause()` that checks a timer fires after 10 minutes without actually waiting.

## Sources

- [Tokio Tutorial](https://tokio.rs/tokio/tutorial)
- [Tokio documentation](https://docs.rs/tokio)
- [Tokio Tutorial: Shared state](https://tokio.rs/tokio/tutorial/shared-state)
- [`tokio::task::spawn_blocking`](https://docs.rs/tokio/latest/tokio/task/fn.spawn_blocking.html)
