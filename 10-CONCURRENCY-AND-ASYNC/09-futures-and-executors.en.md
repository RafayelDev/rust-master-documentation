---
id: futures-and-executors
type: lesson
title: "Futures and executors"
level: advanced
status: review
prerequisites: [async-basics, pin-and-self-referential, rc-and-arc]
edition: 2024
source_hash: "95a0015f5ed8"
---

# Futures and executors

An `async fn` becomes a value implementing the `Future` trait with a single `poll` method. A `Future` does nothing on its own: an executor has to poll it, and a `Waker` has to wake it when polling again makes sense. In this lesson you'll implement a `Future` by hand and write an executor on the standard library to see what Tokio does under the hood.

## What you will learn

- The `Future::poll` contract: `Poll::Ready` and `Poll::Pending`.
- The role of `Context` and `Waker`, and why a task hangs without a wakeup.
- How the simplest executor with a task queue works.
- What the compiler turns an `async fn` into.

## The Future trait

<!-- editorial: ignore-reason the standard library trait definition is shown for reading; it can't be declared again -->
```rust,ignore
pub trait Future {
    type Output;
    fn poll(self: Pin<&mut Self>, cx: &mut Context<'_>) -> Poll<Self::Output>;
}
```

`poll` returns `Poll::Ready(value)` if the result is ready, or `Poll::Pending` if not. When returning `Pending`, the future must make sure `cx.waker()` gets called once there's progress: data arrived, a timer fired. Otherwise the executor will never poll it again.

## A custom future and a custom executor

```rust
use std::future::Future;
use std::pin::Pin;
use std::sync::mpsc::{sync_channel, SyncSender};
use std::sync::{Arc, Mutex};
use std::task::{Context, Poll, Wake, Waker};

struct Countdown {
    name: &'static str,
    left: u32,
}

impl Future for Countdown {
    type Output = &'static str;

    fn poll(mut self: Pin<&mut Self>, cx: &mut Context<'_>) -> Poll<&'static str> {
        if self.left == 0 {
            return Poll::Ready(self.name);
        }
        println!("{}: осталось {}", self.name, self.left);
        self.left -= 1;
        cx.waker().wake_by_ref();
        Poll::Pending
    }
}

type BoxFuture = Pin<Box<dyn Future<Output = ()> + Send>>;

struct Task {
    future: Mutex<Option<BoxFuture>>,
    queue: SyncSender<Arc<Task>>,
}

impl Wake for Task {
    fn wake(self: Arc<Self>) {
        let queue = self.queue.clone();
        queue.send(self).unwrap();
    }
}

fn run(futures: Vec<BoxFuture>) {
    let (tx, rx) = sync_channel::<Arc<Task>>(64);
    for future in futures {
        let task = Task { future: Mutex::new(Some(future)), queue: tx.clone() };
        tx.send(Arc::new(task)).unwrap();
    }
    drop(tx);

    while let Ok(task) = rx.recv() {
        let mut slot = task.future.lock().unwrap();
        if let Some(mut future) = slot.take() {
            let waker = Waker::from(Arc::clone(&task));
            let mut cx = Context::from_waker(&waker);
            if future.as_mut().poll(&mut cx).is_pending() {
                *slot = Some(future);
            }
        }
    }
}

run(vec![
    Box::pin(async {
        let name = Countdown { name: "A", left: 2 }.await;
        println!("{name} готов");
    }),
    Box::pin(async {
        let name = Countdown { name: "B", left: 1 }.await;
        println!("{name} готов");
    }),
]);
println!("очередь пуста");
```

```output
A: осталось 2
B: осталось 1
A: осталось 1
B готов
A готов
очередь пуста
```

How it works:

- A `Task` holds the future and a sender for the shared queue. `Waker::from(Arc<Task>)` creates a waker from any type that implements the `Wake` trait.
- The executor takes a task from the queue and polls its future. If the future returns `Pending`, it's put back into the task to wait for a wakeup.
- `Countdown` wakes itself immediately (`wake_by_ref`), and the task goes back to the end of the queue. That's why tasks A and B alternate: this is concurrency on a single thread.
- When all tasks are done, the last senders disappear, `recv` returns an error, and the loop ends.

A real future doesn't wake itself immediately. A network socket registers its `Waker` with a reactor (epoll, kqueue, IOCP), which calls `wake` when the operating system reports that data is ready. That's exactly what Tokio adds to the scheme above: an I/O reactor, timers and a thread pool.

## What an async fn becomes

The compiler builds a state-machine enum from an `async fn`: one variant per `.await` point, with fields for the local variables that live across that point. The state machine's `poll` advances it to the next `.await` where an inner future returned `Pending`. If a local variable borrows another local across an `.await`, the state machine becomes self-referential, which is why `poll` requires `Pin` (see the lesson [Pin and self-referential types](../08-ADVANCED-FEATURES/09-pin-and-self-referential.en.md)).

## Common mistakes

Returning `Poll::Pending` without storing or calling the `Waker`. The task hangs forever, and there's no error.

Blocking the thread inside `poll`. `poll` must return quickly; waiting is expressed through `Pending` and a wakeup.

Writing your own executor for production. The example above is for learning: it has no reactor, no timers and no starvation protection. Use Tokio, smol or async-std.

## Exercises

1. Add a third task with `left: 3` and predict the output order before running it.
2. Change `Countdown` so that it doesn't call `wake_by_ref`, and explain what happens.
3. Write a `Timer` future that starts a thread with `sleep` and calls the stored `Waker` when it finishes.

## Sources

- [`std::future::Future`](https://doc.rust-lang.org/std/future/trait.Future.html)
- [`std::task::Wake`](https://doc.rust-lang.org/std/task/trait.Wake.html)
- [The Rust Programming Language, 17.5. Digging Into the Traits for Async](https://doc.rust-lang.org/book/ch17-05-traits-for-async.html)
- [Tokio Tutorial: Async in depth](https://tokio.rs/tokio/tutorial/async)
