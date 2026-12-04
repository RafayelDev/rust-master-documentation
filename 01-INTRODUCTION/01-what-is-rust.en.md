---
id: what-is-rust
type: lesson
title: "What Rust is and which problems it solves"
level: beginner
status: review
prerequisites: []
edition: 2024
source_hash: "4a1440c69190"
---

# What Rust is and which problems it solves

Rust is a compiled general-purpose language. A Rust program becomes machine code with no virtual machine and no garbage collector, like a C or C++ program. The difference is that the Rust compiler refuses to build code where whole classes of memory errors and data races between threads are possible. In C++ such bugs are found by tests, sanitizers and crash investigations in production; in Rust, before the first run.

The price for this guarantee is time: the language is stricter, and for the first few weeks the compiler rejects code that would simply work in another language. This lesson helps you decide whether that price is worth paying for your task.

## What you will learn

- Explain how Rust differs from C++ on one side and from Python or Java on the other.
- List the tasks where Rust gives a clear advantage and the tasks where it is overkill.
- Read a compiler message and see what Rust checks at build time.

## Safety without a garbage collector

Languages like Java, Go and Python free memory automatically: a garbage collector periodically finds objects nobody refers to anymore. It's convenient, but it adds pauses and memory overhead, and it is harder to predict when exactly a resource is released.

C and C++ leave memory management to the programmer. There are no pauses, but a mistake in freeing memory leads to undefined behavior: the program may crash, silently corrupt data or open a security hole.

Rust takes a third path. Every value has exactly one owner, and the memory is freed when the owner goes out of scope. References to the value are allowed, but the compiler checks that none of them outlives the value itself. These rules are called ownership and borrowing, and the part of the compiler that enforces them is the borrow checker. They are covered in detail in the chapter [The ownership system](../04-OWNERSHIP-SYSTEM/README.en.md).

Here is what that means in practice. The code below starts a thread that pushes an element onto a vector declared in `main`:

```rust,compile_fail,E0373
use std::thread;

let mut v = vec![1, 2, 3];
let handle = thread::spawn(|| v.push(4));
handle.join().unwrap();
```

The compiler rejects it:

```console
error[E0373]: closure may outlive the current function, but it borrows `v`,
which is owned by the current function
```

The closure takes the vector by reference, and the thread may run longer than the function that owns the vector. Similar C++ code compiles, and the bug shows up as corrupted memory, and not on every run. Rust requires you to hand the vector to the thread explicitly, and then everything works:

```rust
use std::thread;

let mut v = vec![1, 2, 3];
let handle = thread::spawn(move || {
    v.push(4);
    v
});
let v = handle.join().unwrap();
println!("{v:?}");
```

```output
[1, 2, 3, 4]
```

The `move` keyword gives ownership of the vector to the closure, and `join` returns it once the thread finishes. The check happens at compile time and leaves nothing behind in the finished program: no extra runtime checks, no reference counters.

## Where Rust wins

Rust makes sense where speed, predictable memory use and reliability all matter at once:

- System programs and command-line tools: a single executable with no runtime dependencies, fast startup, careful handling of files and processes.
- Network services: async Rust holds many connections with little memory, and the type system won't let you forget to handle an error.
- Speeding up programs in other languages: a slow function from a Python or Node.js program can be rewritten in Rust and loaded as an ordinary module, leaving the rest of the code alone.
- Embedded systems: Rust runs on microcontrollers with no operating system and even no heap.
- WebAssembly: Rust compiles to Wasm and runs in the browser next to JavaScript.

It isn't only enthusiasts who use the language. The Linux kernel accepts drivers in Rust since version 6.1, Android and Windows use it for new system components, and Firefox runs a style engine written in Rust.

## Where Rust is overkill

Some tasks suffer more from Rust's strictness than they gain:

- A hundred-line script that will run once. Python will get it written faster.
- A prototype that gets rewritten every day. Until the architecture settles, the compiler will make you rework types and ownership at every step.
- A project where the team has no time to learn the language. The first months in Rust are slower than in a familiar language, and the plan has to account for that.

Build time is another cost. A large Rust project compiles noticeably longer than a Go project of the same size, although rebuilding after a small change is usually fast.

## How the language is built

A few facts that explain decisions in the following chapters:

- Rust ships every six weeks, and an update usually doesn't break existing code. Larger changes are grouped into editions: 2015, 2018, 2021 and 2024. A project picks its edition in `Cargo.toml`, and crates of different editions work together.
- Cargo is a build tool and package manager in one. It is installed together with the compiler, and every Rust project builds the same way.
- Zero-cost abstractions: iterators, generic functions and closures compile to the same machine code as a hand-written loop. High-level code doesn't have to be slow.
- When low-level operations can't be avoided, there is unsafe code: an `unsafe` block turns off some of the checks, and the programmer takes responsibility for correctness. Such blocks are small, easy to find and review separately.

## Common mistakes

**Expecting Rust to make a program faster by itself.** If the program waits on the network or a database, rewriting it in Rust will gain almost nothing. Measure where the time goes first. The profiling lesson in the chapter [Performance](../14-PERFORMANCE/README.en.md) explains how.

**Fighting the compiler with `clone()` and `unsafe`.** The first reaction to a borrow checker error is to copy the value or turn the check off. More often the compiler points at a real problem in the program's design: who owns the data and how long it lives. Read the whole message; most errors include a `help:` line with a fix.

**Learning from outdated material.** Rust has changed noticeably since 2015. If an example from an article doesn't compile, check which edition it was written for.

## Exercises

1. Take a program you have written recently, at work or for yourself. Decide whether it is bound by CPU, by memory or by I/O. In which of the three cases would a rewrite in Rust make sense?
2. Remove `move` from the second example and compile it. Compare the compiler message with the one above: what `help:` hint does it give?
3. Open the [learning routes](../00-FOUNDATION/roadmap/README.en.md) and pick the route for your task. Which chapters in it look unnecessary to you, and why?

## Sources

- [The Rust Programming Language, chapter 1](https://doc.rust-lang.org/book/ch00-00-introduction.html): introduction and installation.
- [The Rust Programming Language, chapter 16](https://doc.rust-lang.org/book/ch16-01-threads.html): threads and `move` closures.
- [Rust Edition Guide](https://doc.rust-lang.org/edition-guide/): what editions are and how they differ.
- [Error E0373](https://doc.rust-lang.org/error_codes/E0373.html).
