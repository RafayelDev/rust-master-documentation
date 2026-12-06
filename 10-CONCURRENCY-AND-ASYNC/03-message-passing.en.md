---
id: message-passing
type: lesson
title: "Channels"
level: intermediate
status: review
prerequisites: [threads]
edition: 2024
source_hash: "1a4f0276cfea"
---

# Channels

Instead of sharing data between threads, you can pass it: one thread sends a value into a channel, another receives it. After sending, the value belongs to the receiver, and a data race is impossible by construction. In the standard library channels live in `std::sync::mpsc`: multiple producers, single consumer.

## What you will learn

- Create a channel and pass values between threads.
- Attach several senders and finish receiving once all of them are closed.
- Bound the queue with `sync_channel` so a fast sender can't exhaust memory.
- Build a simple pipeline of several stages.

## Sending and receiving

```rust
use std::sync::mpsc;
use std::thread;

let (tx, rx) = mpsc::channel();

for id in 0..3 {
    let tx = tx.clone();
    thread::spawn(move || {
        for n in 0..2 {
            tx.send((id, n * 10)).unwrap();
        }
    });
}
drop(tx);

let mut received: Vec<(i32, i32)> = rx.iter().collect();
received.sort();
println!("{received:?}");
```

```output
[(0, 0), (0, 10), (1, 0), (1, 10), (2, 0), (2, 10)]
```

`tx.clone()` creates another sender for the same channel. `rx.iter()` yields messages while at least one sender is alive and ends when all of them are dropped. That's why the original `tx` must be dropped explicitly with `drop`: otherwise the main thread holds an open sender, and the receive loop never ends.

The order of messages from different threads is undefined, so the example sorts them. Messages from one sender arrive in the order they were sent.

## A bounded queue

`mpsc::channel()` doesn't bound the queue. If the sender is faster than the receiver, messages pile up in memory. `sync_channel(n)` creates a queue of `n` messages, and `send` blocks while there's no room:

```rust
use std::sync::mpsc;
use std::thread;
use std::time::Duration;

let (tx, rx) = mpsc::sync_channel::<u32>(2);

let producer = thread::spawn(move || {
    for i in 0..5 {
        tx.send(i).unwrap();
    }
});

thread::sleep(Duration::from_millis(50));
let mut got = Vec::new();
while let Ok(v) = rx.recv() {
    got.push(v);
}
producer.join().unwrap();
println!("{got:?}");
```

```output
[0, 1, 2, 3, 4]
```

While the main thread sleeps, the producer manages to send only two messages and blocks on the third. That's how backpressure works: the sender's speed is limited by the receiver's.

## A pipeline

```rust
use std::sync::mpsc;
use std::thread;

let (raw_tx, raw_rx) = mpsc::channel::<String>();
let (num_tx, num_rx) = mpsc::channel::<i64>();

let parser = thread::spawn(move || {
    for line in raw_rx {
        if let Ok(n) = line.trim().parse() {
            num_tx.send(n).unwrap();
        }
    }
});

let summer = thread::spawn(move || num_rx.iter().sum::<i64>());

for line in ["10", "x", " 20 ", "12"] {
    raw_tx.send(line.to_string()).unwrap();
}
drop(raw_tx);

parser.join().unwrap();
println!("{}", summer.join().unwrap());
```

```output
42
```

Each stage owns its receiver and the next stage's sender. Closing the first channel (`drop(raw_tx)`) ends the loop in `parser`, which drops `num_tx`, and `summer` sees the end of the data stream. Shutdown propagates through the pipeline by itself.

## When you need another channel

`std::sync::mpsc` has a single receiver. If you need several receivers competing for messages, or waiting on several channels at once (`select`), use the `crossbeam-channel` crate. Async code needs async channels, for example from `tokio::sync`.

## Common mistakes

Not dropping the original `tx` after cloning it for threads. The `for msg in rx` loop will wait forever.

Calling `unwrap()` on `send` when the receiver may have finished. `send` returns an error if the receiver is dropped; in long-running code that's a signal to stop, not a reason to panic.

Using an unbounded channel between a fast producer and a slow consumer. Memory grows without limit.

## Exercises

1. Add a third stage to the pipeline that drops negative numbers.
2. Make a pool of three worker threads that receive jobs through a shared `Arc<Mutex<Receiver<Job>>>`, and explain why the `Mutex` is unavoidable.
3. Use `recv_timeout` so that the receiver prints a “no data” message if nothing arrives within 100 ms.

## Sources

- [The Rust Programming Language, 16.2. Using Message Passing to Transfer Data Between Threads](https://doc.rust-lang.org/book/ch16-02-message-passing.html)
- [`std::sync::mpsc`](https://doc.rust-lang.org/std/sync/mpsc/index.html)
- [crossbeam-channel documentation](https://docs.rs/crossbeam-channel)
