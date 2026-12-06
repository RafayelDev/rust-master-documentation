---
id: pin-and-self-referential
type: lesson
title: "Pin and self-referential types"
level: advanced
status: review
prerequisites: [smart-pointers-box, move-copy-clone]
edition: 2024
source_hash: "262565130841"
---

# Pin and self-referential types

A move in Rust copies a value's bytes to a new place. For almost every type that's safe. The exception is a type that stores a pointer to its own field: after a move the pointer refers to the old address. The compiler generates such types for `async fn`, and `Pin` is a way to promise that the value won't be moved again.

## What you will learn

- Why a self-referential type breaks on a move.
- What `Pin<P>` guarantees and how `Unpin` differs from `!Unpin`.
- How to pin a value with `Box::pin` and `pin!`.
- Where you'll meet `Pin` in practice.

## The problem

```rust
struct SelfRef {
    data: [u8; 4],
    ptr: *const u8,
}

impl SelfRef {
    fn new() -> Self {
        SelfRef { data: [1, 2, 3, 4], ptr: std::ptr::null() }
    }
    fn init(&mut self) {
        self.ptr = self.data.as_ptr();
    }
    fn points_to_self(&self) -> bool {
        self.ptr == self.data.as_ptr()
    }
}

let mut a = SelfRef::new();
a.init();
println!("{}", a.points_to_self());

let b = a;
println!("{}", b.points_to_self());
```

```output
true
false
```

After `let b = a`, the `ptr` field still holds the address of `a.data`, although the data now lives in `b`. Reading through such a pointer would be a use-after-free bug. The example is safe only because the pointer is compared, not dereferenced.

With ordinary references you can't write such a type: the compiler won't let a struct hold a reference to its own field. But the compiler itself generates such types for `async fn`: if a reference to a local variable lives across an `.await` in an async function, that function's state holds both the variable and the reference to it.

## Pin

`Pin<P>` wraps a pointer (`Box<T>`, `&mut T`) and forbids safe code from getting a `&mut T` out of it unless `T` implements `Unpin`. Without a `&mut T` you can neither move the value with `mem::swap` nor replace it. So the address stays the same until the value is destroyed.

```rust
use std::marker::PhantomPinned;
use std::pin::Pin;

struct Pinned {
    data: String,
    _pin: PhantomPinned,
}

let boxed: Pin<Box<Pinned>> = Box::pin(Pinned { data: "закреплено".into(), _pin: PhantomPinned });
println!("{}", boxed.data);
let addr_before = &boxed.data as *const String;
let moved = boxed;
let addr_after = &moved.data as *const String;
println!("{}", addr_before == addr_after);
```

```output
закреплено
true
```

What moves is the `Pin<Box<...>>`, a pointer, while the data on the heap stays in place. `PhantomPinned` makes the type `!Unpin`, that is, it opts out of free movement.

## Unpin

Almost all types implement `Unpin` automatically: `i32`, `String`, `Vec<T>`, your structs made of such fields. For them `Pin` restricts nothing: `Pin::new(&mut x)` is created safely, and `get_mut` returns a `&mut T`. Only types that explicitly opted out with `PhantomPinned`, and futures generated from `async fn` and `async` blocks, don't implement `Unpin`.

## Where you'll meet it

The `Future::poll` method takes `self: Pin<&mut Self>`. Usually the async runtime deals with this, but sometimes `Pin` shows up in your code:

```rust
use std::future::Future;
use std::pin::{pin, Pin};

fn boxed_task(n: u32) -> Pin<Box<dyn Future<Output = u32>>> {
    Box::pin(async move { n * 2 })
}

let tasks = vec![boxed_task(1), boxed_task(2)];
println!("{}", tasks.len());

let fut = pin!(async { 7 });
let _: Pin<&mut _> = fut;
```

```output
2
```

- `Pin<Box<dyn Future>>` is a way to store heterogeneous futures in one collection or return a future from a trait.
- `pin!` pins a value on the stack without allocating; you need this, for example, to call `poll` by hand or to pass a future to `select!`.

The mechanics of running futures are covered in the lesson [Futures and executors](../10-CONCURRENCY-AND-ASYNC/09-futures-and-executors.en.md).

## Common mistakes

Trying to write self-referential structs by hand with `Pin` and raw pointers. That needs `unsafe` and careful field projection; there are crates like `ouroboros` and `self_cell` for such tasks, and more often indices instead of pointers are enough.

Thinking that `Pin<&mut T>` forbids changing `T`. It forbids moving `T`. Changing fields through safe methods is allowed.

Writing `Box::pin(fut).await` out of habit. Awaiting with `.await` pins the future by itself; an explicit `Box::pin` is for storing it or erasing its type.

## Exercises

1. Add a method to `SelfRef` that dereferences `ptr`, and explain why calling it after a move would be undefined behavior.
2. Make a `Vec<Pin<Box<dyn Future<Output = String>>>>` from three `async` blocks of different shapes.
3. Check whether `String` implements `Unpin` using a function `fn assert_unpin<T: Unpin>() {}`.

## Sources

- [`std::pin`](https://doc.rust-lang.org/std/pin/index.html)
- [`std::pin::pin!`](https://doc.rust-lang.org/std/pin/macro.pin.html)
- [The Rust Programming Language, 17.5. Digging Into the Traits for Async](https://doc.rust-lang.org/book/ch17-05-traits-for-async.html)
