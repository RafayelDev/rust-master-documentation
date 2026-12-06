---
id: async-patterns
type: lesson
title: "Cancellation, timeouts, select and backpressure"
level: advanced
status: review
prerequisites: [tokio, futures-and-executors]
edition: 2024
source_hash: "5cc17d4c5a49"
---

# Cancellation, timeouts, select and backpressure

In async Rust a future is cancelled simply by dropping it: if nobody polls it anymore and it's dropped, the work stops at the last `.await` point. Timeouts and `select!` are built on this. The convenience has a flip side: code must be ready for execution to stop at any `.await`.

## What you will learn

- Limit an operation's time with `tokio::time::timeout`.
- Wait for the first of several events with `tokio::select!`.
- Understand cancellation safety and which operations don't survive it.
- Limit load: semaphores, bounded channels, `buffer_unordered`.
- Shut down a service cleanly on a signal.

## A timeout

<!-- editorial: ignore-reason the example uses the external tokio crate -->
```rust,ignore
use std::time::Duration;
use tokio::time::timeout;

match timeout(Duration::from_secs(2), fetch_profile(user_id)).await {
    Ok(Ok(profile)) => render(profile),
    Ok(Err(e)) => eprintln!("ошибка запроса: {e}"),
    Err(_) => eprintln!("тайм-аут"),
}
```

`timeout` wraps a future. If time runs out first, the future is dropped and `Err(Elapsed)` is returned. The two levels of `Result` distinguish "the operation failed" from "the operation didn't make it in time".

## select!

<!-- editorial: ignore-reason the example uses the external tokio crate -->
```rust,ignore
use tokio::sync::mpsc;
use tokio::time::{interval, Duration};

async fn worker(mut jobs: mpsc::Receiver<Job>, mut shutdown: tokio::sync::watch::Receiver<bool>) {
    let mut tick = interval(Duration::from_secs(30));
    loop {
        tokio::select! {
            Some(job) = jobs.recv() => process(job).await,
            _ = tick.tick() => report_health(),
            _ = shutdown.changed() => {
                println!("останавливаюсь");
                break;
            }
        }
    }
}
```

`select!` polls all branches and runs the first one that's ready. The other futures are dropped. The pattern `Some(job) = ...` acts as a filter: if `recv()` returned `None` (the channel is closed), the branch is disabled, and `select!` waits for the rest.

## Cancellation safety

When `select!` picks one branch, the futures of the other branches are dropped mid-work. That's safe if the interrupted operation didn't lose data:

- `mpsc::Receiver::recv` is safe: a message is either received or stays in the channel.
- `AsyncReadExt::read_exact` is not safe: some bytes have already been read into the buffer and will be lost.
- Your own `async fn` that first changes state and then does an `.await` can leave it half-updated.

The Tokio documentation notes for each method whether it's cancellation-safe. If an operation isn't, create the future once outside the loop and pass a reference to it (`&mut fut`) into `select!` so it isn't recreated on every iteration.

## Backpressure

An async program easily accepts more work than it can handle: every `spawn` is cheap, and the task queue grows without bound. Limiters:

<!-- editorial: ignore-reason the example uses the external tokio and futures crates -->
```rust,ignore
use futures::stream::{self, StreamExt};
use std::sync::Arc;
use tokio::sync::Semaphore;

// at most 10 requests at a time
let results: Vec<_> = stream::iter(urls)
    .map(|url| async move { download(&url).await })
    .buffer_unordered(10)
    .collect()
    .await;

// the same for independent tasks
let limit = Arc::new(Semaphore::new(10));
for url in urls {
    let permit = Arc::clone(&limit).acquire_owned().await.unwrap();
    tokio::spawn(async move {
        let _permit = permit;
        download(&url).await
    });
}
```

- `buffer_unordered(n)` keeps at most `n` futures from the stream in flight.
- A `Semaphore` hands out a limited number of permits; a permit is released when dropped.
- A bounded channel `mpsc::channel(n)` makes the sender wait until the receiver frees up room.

## Clean shutdown

<!-- editorial: ignore-reason the example uses the external tokio crate -->
```rust,ignore
#[tokio::main]
async fn main() {
    let (stop_tx, stop_rx) = tokio::sync::watch::channel(false);
    let server = tokio::spawn(run_server(stop_rx));

    tokio::signal::ctrl_c().await.unwrap();
    println!("получен Ctrl+C, завершаю работу");
    stop_tx.send(true).unwrap();

    let _ = tokio::time::timeout(std::time::Duration::from_secs(10), server).await;
}
```

The service receives the signal, broadcasts it to tasks through `watch`, gives them time to finish current requests, and exits. A timeout on the wait keeps a stuck task from holding the process forever.

## Common mistakes

Using a cancellation-unsafe operation in `select!` inside a loop. Data is lost silently and rarely, so this bug is hard to catch with tests.

Spawning a task for every incoming request without a limit. Under load memory grows until the process crashes.

Putting a timeout on an outgoing call but not on writing the response to the client. A slow client ties up resources just as reliably as a slow server.

## Exercises

1. Write a function that makes a request with a 1-second timeout and up to three retries with a 200 ms pause.
2. Add clean Ctrl+C shutdown to the echo server from the lesson [Tokio in practice](10-tokio.en.md).
3. Find the "Cancel safety" section for `AsyncBufReadExt::read_line` in the Tokio documentation and explain why the method isn't safe.

## Sources

- [Tokio Tutorial: Select](https://tokio.rs/tokio/tutorial/select)
- [Tokio: Graceful Shutdown](https://tokio.rs/tokio/topics/shutdown)
- [`tokio::time::timeout`](https://docs.rs/tokio/latest/tokio/time/fn.timeout.html)
- [`tokio::sync::Semaphore`](https://docs.rs/tokio/latest/tokio/sync/struct.Semaphore.html)
- [`futures::stream::StreamExt::buffer_unordered`](https://docs.rs/futures/latest/futures/stream/trait.StreamExt.html#method.buffer_unordered)
