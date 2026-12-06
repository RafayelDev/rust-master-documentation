---
id: send-and-sync
type: lesson
title: "Send and Sync"
level: intermediate
status: review
prerequisites: [threads, shared-state]
edition: 2024
source_hash: "ff98e429bd77"
---

# Send and Sync

The compiler won't let an `Rc` into another thread and demands a `Mutex` around shared data. It makes these decisions based on two marker traits. `Send` allows handing a value over to another thread. `Sync` allows several threads to hold references to a value at the same time. They have no methods, and you almost never implement them by hand: the compiler derives them itself.

## What you will learn

- The exact meaning of `Send` and `Sync` and how they relate.
- Which standard types don't implement these traits and why.
- How to read error E0277 about `Send` and what to do about it.

## Definitions

- `T: Send`: ownership of a `T` value can be transferred to another thread.
- `T: Sync`: a `&T` value can be transferred to another thread. Formally, `T: Sync` if and only if `&T: Send`.

Both traits are automatic: a struct implements `Send` if all its fields implement `Send`, and likewise for `Sync`. So your types get them for free as long as they don't contain something that lacks them.

## What doesn't implement Send and Sync

| Type | `Send` | `Sync` | Reason |
|---|---|---|---|
| `i32`, `String`, `Vec<T>` | yes | yes | Ordinary data |
| `Rc<T>` | no | no | The counter changes without atomic operations |
| `Arc<T>` | if `T: Send + Sync` | if `T: Send + Sync` | An atomic counter |
| `Cell<T>`, `RefCell<T>` | if `T: Send` | no | Mutation through `&` without synchronization |
| `Mutex<T>` | if `T: Send` | if `T: Send` | The lock makes access through `&` safe |
| `MutexGuard<T>` | no | if `T: Sync` | Some systems require releasing a lock on the same thread |
| `*const T`, `*mut T` | no | no | The compiler knows nothing about what the pointer points to |

`Mutex` turns a `Send` type into a `Sync` one: that's why `Arc<Mutex<T>>` is the standard way to share mutable data. `Arc<RefCell<T>>` won't be `Send`, because `RefCell` isn't `Sync`.

## Error E0277

```rust,compile_fail,E0277
use std::rc::Rc;
use std::thread;

let data = Rc::new(vec![1, 2, 3]);
let h = thread::spawn(move || data.len());
h.join().unwrap();
```

The compiler's message names the chain: `Rc<Vec<i32>>` cannot be sent between threads safely, and points out that the `Send` requirement comes from the signature of `thread::spawn`. The fix is to replace `Rc` with `Arc`.

Sometimes the chain is longer: a struct contains a field that contains an `Rc`. The compiler lists every level in `note: required because it appears within the type` notes.

## Checking in your own code

If a type must stay thread-safe, you can pin that down with a test that fails at compile time if someone adds a field with an `Rc`:

```rust
#[allow(dead_code)]
struct Cache {
    entries: std::sync::Mutex<Vec<String>>,
    hits: std::sync::atomic::AtomicU64,
}

fn assert_send_sync<T: Send + Sync>() {}
assert_send_sync::<Cache>();
println!("Cache: Send + Sync");
```

```output
Cache: Send + Sync
```

## A manual implementation

`unsafe impl Send for MyType {}` tells the compiler: "I guarantee the transfer is safe". This is needed when a type contains raw pointers but actually owns the data exclusively, such as a wrapper around a resource from C. A mistake in such a promise leads to data races the compiler can no longer catch. More in the chapter [Unsafe and FFI](../11-UNSAFE-AND-FFI/03-safe-abstractions.en.md).

## Common mistakes

Trying to send an `Rc` or `RefCell` to a thread and "fixing" the error with `unsafe impl Send`. The right solution is `Arc` and `Mutex`.

Holding a non-`Send` value across an `.await` in a task on a multithreaded async runtime. The error looks like E0277 saying the future isn't `Send`; limiting the value's lifetime to a block before the `.await` helps.

Thinking `Sync` means "can be mutated from different threads". `Sync` permits only shared references; mutating through them is possible only if the type synchronizes access itself.

## Exercises

1. Check with `assert_send_sync` which of `Rc<i32>`, `Arc<Cell<i32>>`, `Arc<Mutex<i32>>`, `&str` pass.
2. Add an `Rc<String>` field to `Cache` and read the whole error message.
3. Explain why `Arc<T>` requires `T: Sync` to be `Send`, not just `T: Send`.

## Sources

- [The Rust Programming Language, 16.4. Extensible Concurrency with the Send and Sync Traits](https://doc.rust-lang.org/book/ch16-04-extensible-concurrency-sync-and-send.html)
- [The Rustonomicon: Send and Sync](https://doc.rust-lang.org/nomicon/send-and-sync.html)
- [`std::marker::Send`](https://doc.rust-lang.org/std/marker/trait.Send.html)
- [`std::marker::Sync`](https://doc.rust-lang.org/std/marker/trait.Sync.html)
