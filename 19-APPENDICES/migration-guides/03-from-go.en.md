---
id: from-go
type: guide
title: "Rust for Go programmers"
status: review
source_hash: "d3c1a0ff64b7"
---

# Rust for Go programmers

Go and Rust are often compared, but they solve different problems. Go offers a simple language, a garbage collector and a built-in runtime for goroutines; Rust gives up the collector and the built-in runtime for control over memory and timing, and pays for it with a more complex language. If you write network services in Go, you'll find a familiar model of channels and tasks in Rust, but you'll have to learn ownership and lifetimes from scratch.

## Mapping the concepts

| Go | Rust | Where to read |
|---|---|---|
| `struct`, methods | `struct` and `impl` | ["Structs"](../../05-DATA-STRUCTURES/01-structs.en.md), ["Methods and impl blocks"](../../05-DATA-STRUCTURES/02-methods-and-impl.en.md) |
| interfaces (implicit implementation) | traits (an explicit `impl Trait for Type`) | ["Traits"](../../07-GENERICS-AND-TRAITS/02-traits.en.md) |
| `interface{}` / `any` | `Box<dyn Any>`, but usually a generic or an `enum` | ["Trait objects and dyn"](../../07-GENERICS-AND-TRAITS/07-trait-objects.en.md) |
| slice `[]T` | `Vec<T>` (owns) and `&[T]` (borrows) | ["Vectors: Vec<T>"](../../05-DATA-STRUCTURES/07-vec.en.md), ["Slices"](../../04-OWNERSHIP-SYSTEM/05-slices.en.md) |
| `map[K]V` | `HashMap<K, V>` | ["HashMap and BTreeMap"](../../05-DATA-STRUCTURES/08-hashmap-and-btreemap.en.md) |
| `nil` | `Option<T>` | ["Option instead of null"](../../05-DATA-STRUCTURES/04-option.en.md) |
| `if err != nil { return err }` | the `?` operator | ["Result and the ? operator"](../../06-ERROR-HANDLING/02-result-and-question-mark.en.md) |
| `panic` / `recover` | `panic!`; catching with `catch_unwind`, rarely | ["Panics and when they are acceptable"](../../06-ERROR-HANDLING/01-panic.en.md) |
| `defer` | `Drop` | ["Drop and RAII"](../../04-OWNERSHIP-SYSTEM/09-drop-and-raii.en.md) |
| goroutines | `std::thread` threads or `tokio::spawn` async tasks | ["Threads"](../../10-CONCURRENCY-AND-ASYNC/01-threads.en.md), ["Tokio in practice"](../../10-CONCURRENCY-AND-ASYNC/10-tokio.en.md) |
| channels `chan T` | `std::sync::mpsc`, `tokio::sync::mpsc`, `crossbeam-channel` | ["Channels"](../../10-CONCURRENCY-AND-ASYNC/03-message-passing.en.md) |
| `select` | `tokio::select!`, `crossbeam_channel::select!` | ["Cancellation, timeouts, select and backpressure"](../../10-CONCURRENCY-AND-ASYNC/11-async-patterns.en.md) |
| `sync.Mutex`, `sync.WaitGroup` | `Mutex<T>`, `thread::scope` or `JoinSet` | ["Mutex, RwLock and Arc"](../../10-CONCURRENCY-AND-ASYNC/04-shared-state.en.md), ["Scoped threads: thread::scope"](../../10-CONCURRENCY-AND-ASYNC/02-scoped-threads.en.md) |
| `context.Context` | `CancellationToken` from `tokio-util`, `tokio::time` timeouts | ["Cancellation, timeouts, select and backpressure"](../../10-CONCURRENCY-AND-ASYNC/11-async-patterns.en.md) |
| struct embedding | composition and delegation | ["Structs"](../../05-DATA-STRUCTURES/01-structs.en.md) |
| zero values | `Default` | ["Standard traits: Debug, Clone, PartialEq, Ord, Hash, Default"](../../07-GENERICS-AND-TRAITS/04-standard-traits.en.md) |
| `go mod`, `go test`, `gofmt`, `go vet` | `cargo`, `cargo test`, `rustfmt`, `clippy` | ["Packages, crates and modules"](../../12-CARGO-AND-ECOSYSTEM/01-packages-and-crates.en.md) |
| the `-race` detector | the compiler: the `Send` and `Sync` traits | ["Send and Sync"](../../10-CONCURRENCY-AND-ASYNC/05-send-and-sync.en.md) |

## Error handling

The Go pattern:

```go
func readConfig(path string) (Config, error) {
    data, err := os.ReadFile(path)
    if err != nil {
        return Config{}, fmt.Errorf("read %s: %w", path, err)
    }
    ...
}
```

In Rust the same chain is shorter, and you can't forget the check: the value inside a `Result` is out of reach until you've unpacked it.

```rust,no_run
use std::fs;
use std::io;

fn read_port(path: &str) -> Result<u16, Box<dyn std::error::Error>> {
    let text = fs::read_to_string(path)
        .map_err(|e| io::Error::new(e.kind(), format!("read {path}: {e}")))?;
    let port: u16 = text.trim().parse()?;
    Ok(port)
}

fn main() {
    match read_port("port.txt") {
        Ok(p) => println!("port {p}"),
        Err(e) => eprintln!("error: {e}"),
    }
}
```

The Rust counterparts of `%w` and `errors.Is` are error types with a source (`source()`), conveniently written with `thiserror`, and `anyhow::Context` for adding context. See ["thiserror and anyhow"](../../06-ERROR-HANDLING/05-thiserror-and-anyhow.en.md).

## Goroutines and channels

The "workers read from a channel, results go into another channel" model carries over to threads almost word for word:

```rust
use std::sync::mpsc;
use std::thread;

fn main() {
    let (jobs_tx, jobs_rx) = mpsc::channel::<u64>();
    let (results_tx, results_rx) = mpsc::channel::<u64>();
    let jobs_rx = std::sync::Arc::new(std::sync::Mutex::new(jobs_rx));

    let mut workers = Vec::new();
    for _ in 0..3 {
        let rx = std::sync::Arc::clone(&jobs_rx);
        let tx = results_tx.clone();
        workers.push(thread::spawn(move || {
            loop {
                let job = rx.lock().unwrap().recv();
                match job {
                    Ok(n) => tx.send(n * n).unwrap(),
                    Err(_) => break,
                }
            }
        }));
    }
    drop(results_tx);

    for n in 1..=5 {
        jobs_tx.send(n).unwrap();
    }
    drop(jobs_tx);

    let sum: u64 = results_rx.iter().sum();
    for w in workers {
        w.join().unwrap();
    }
    println!("sum of squares: {sum}");
}
```

```output
sum of squares: 55
```

The differences from Go show in the code. `mpsc` means "multiple producers, single consumer", so the receiver shared by several workers is wrapped in `Arc<Mutex<_>>`; in `crossbeam-channel` the receiver can be cloned, as in Go. A channel closes when all senders are dropped: `drop(jobs_tx)` plays the role of `close(jobs)`.

A thread in Rust is an OS thread, not a goroutine: tens of thousands of threads get expensive. For thousands of concurrent connections use `async` and Tokio, where tasks are lightweight, like goroutines. The difference is that the runtime is plugged in as a library, and functions that wait on I/O are marked `async`. See ["async/await basics"](../../10-CONCURRENCY-AND-ASYNC/08-async-basics.en.md).

## What the compiler will forbid

A goroutine in Go can capture a variable by reference, and only `-race` at run time will show the race. In Rust a thread that may outlive the function can't borrow its local variables:

```rust,compile_fail,E0373
use std::thread;

fn main() {
    let mut hits = Vec::new();
    let h = thread::spawn(|| {
        hits.push(1);
    });
    h.join().unwrap();
}
```

The fixes: hand over ownership (`move`), share the data through `Arc<Mutex<_>>`, or use `thread::scope`, which guarantees the threads finish before the scope ends.

## What will feel unfamiliar

- A Go interface is implemented silently when the methods match. A Rust trait is implemented explicitly, and you can't implement a foreign trait for a foreign type. See ["Coherence and the orphan rule"](../../07-GENERICS-AND-TRAITS/11-coherence-and-orphan-rule.en.md).
- Generics in Rust are monomorphized: each type gets its own copy of the code. That's fast, but it increases binary size and compile time. See ["Monomorphization and dynamic dispatch"](../../09-MEMORY-AND-INTERNALS/03-monomorphization-and-dispatch.en.md).
- Compilation is noticeably slower than in Go. `cargo check` while you work and splitting into workspace crates help.
- There are no zero values: every field must be initialized. `#[derive(Default)]` gives you the equivalent.

## Where to go next

- Backend development: ["Tokio in practice"](../../10-CONCURRENCY-AND-ASYNC/10-tokio.en.md), ["An HTTP service with axum"](../../16-SPECIALIZATIONS/backend/02-http-with-axum.en.md), ["Databases with sqlx"](../../16-SPECIALIZATIONS/backend/03-databases-with-sqlx.en.md).
- Command-line tools, which in Go you'd write with `cobra`: ["A command-line tool with clap"](../../16-SPECIALIZATIONS/systems/01-cli-with-clap.en.md).
- A project to consolidate it: ["Project: an async chat with Tokio"](../../18-PRACTICE/projects/05-project-async-chat.en.md).
