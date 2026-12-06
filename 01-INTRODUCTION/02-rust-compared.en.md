---
id: rust-compared
type: lesson
title: "Rust next to C, C++, Go, Python and Java"
level: beginner
status: review
prerequisites: [what-is-rust]
edition: 2024
source_hash: "53659bcccd22"
---

# Rust next to C, C++, Go, Python and Java

Comparing languages helps when there is a concrete task behind the comparison. Below are one small program and the same questions for each language: who frees memory, what happens on an error, how threads run and what an abstraction costs.

## What you will learn

- Say how Rust's memory model differs from manual management in C and from the garbage collector in Go, Python and Java.
- Explain which errors Rust catches at compile time and which remain at run time.
- Decide when Rust is worth it and when a task is easier in another language.

## One task in different languages

The program reads words, keeps the unique ones and prints them in alphabetical order. In Rust:

```rust
use std::collections::BTreeSet;

let text = "red green blue green red";
let words: BTreeSet<&str> = text.split_whitespace().collect();
for w in &words {
    println!("{w}");
}
```

```output
blue
green
red
```

In Python the same program is a couple of lines shorter, and in C it is several times longer: you have to allocate memory for the words, compare strings and free the memory at the end yourself. Line count is not the point. What matters more is that the Rust version has no place where you can forget to free memory or read it after it was freed, and it has no garbage collector either. `BTreeSet<&str>` stores references to pieces of the original string, and the compiler checks that `text` lives longer than `words`.

## Memory

| Language | Who frees memory | Cost |
|---|---|---|
| C | the programmer calls `free` | leaks, double frees, use after free |
| C++ | destructors and smart pointers (RAII) | safety depends on discipline; the compiler does not catch dangling references |
| Go, Java, C#, Python | a garbage collector | pauses and extra memory; the moment of freeing is unpredictable |
| Rust | the owner of a value when it goes out of scope | you have to learn the ownership rules; the compiler rejects some correct programs |

Rust takes the RAII model from C++ and adds a compile-time check: a value has one owner, and references do not outlive the value. The chapter [Ownership system](../04-OWNERSHIP-SYSTEM/README.en.md) covers this in detail.

## Errors

In C an error is a return code that is easy to ignore. Java, C# and Python throw exceptions, and a function signature does not show which ones. Go returns the error as a second value, and the programmer writes the `if err != nil` check by hand.

In Rust an error is part of the result type:

```rust
fn parse_port(s: &str) -> Result<u16, std::num::ParseIntError> {
    s.parse::<u16>()
}

match parse_port("8080") {
    Ok(p) => println!("порт {p}"),
    Err(e) => println!("ошибка: {e}"),
}
match parse_port("80800") {
    Ok(p) => println!("порт {p}"),
    Err(e) => println!("ошибка: {e}"),
}
```

```output
порт 8080
ошибка: number too large to fit in target type
```

A `Result` value cannot be used as a number until both variants are handled. The compiler also warns when the result of a function returning `Result` is simply thrown away. The chapter [Error handling](../06-ERROR-HANDLING/README.en.md) goes into this in detail.

## Threads

In C, C++ and Java a data race is a bug found by tests, sanitizers or in production. Go has a race detector, but it works at run time and sees only the races that happened during that run. In Rust a program with a data race in safe code does not compile: shared state can be changed from several threads only through types like `Mutex` and the atomic types. An E0373 thread example is in the lesson [What Rust is](01-what-is-rust.en.md).

Python has its own quirk: because of the global interpreter lock (GIL), CPython threads did not execute bytecode in parallel until recently. A Rust module called from Python can release the GIL and compute on all cores. This is one of the common reasons to rewrite a hot path in Rust; the method is described in the chapter [Performance](../14-PERFORMANCE/README.en.md).

## The cost of abstractions

Iterators, closures and generic functions in Rust compile to the same machine code a hand-written loop would produce. The principle comes from C++ and is called a zero-cost abstraction: you don't pay for what you don't use, and what you do use you couldn't write noticeably better by hand. Similar code in Java and C# goes through a virtual machine and a JIT compiler, and Python interprets every operation.

This does not mean a Rust program is automatically faster. A slow algorithm stays slow, and needless string copies and allocations cost as much in Rust as in C. Performance comparisons on specific tasks are published by [The Computer Language Benchmarks Game](https://benchmarksgame-team.pages.debian.net/benchmarksgame/); check your own task yourself, as the lesson Measure first: profiling in chapter 14 describes.

## When to pick another language

- A one-off script, parsing a CSV for a report, a prototype: Python gets it done before you finish writing the types.
- A service where development speed matters most and garbage collector latency does not: Go is easier to learn, and its compiler is faster.
- A large existing C++ or Java codebase: rewriting it all is expensive. Rust can be introduced one module at a time through FFI; see the lesson Migrating a codebase to Rust incrementally in chapter 15.

Rust pays off where you need predictable speed, control over memory and protection from a whole class of bugs at the same time: system utilities, network services with strict latency, embedded devices, libraries called from other languages.

## Common mistakes

Expecting Rust to speed up a program by itself. If the bottleneck is the network or a database, moving the code to Rust gives almost nothing. Measure where the program spends its time first.

Porting code line by line. A Java program with a graph of objects that reference each other fits the ownership rules badly. It has to be redesigned: store objects in a vector and refer to them by index, separate data from logic. This is a normal part of the move, not a sign that Rust doesn't fit.

Thinking that unsafe code turns checks off. Inside `unsafe` the borrow checker works as usual; the block only allows a few extra operations. Details are in the chapter [Unsafe and FFI](../11-UNSAFE-AND-FFI/README.en.md).

## Exercises

1. Take a small program in a language you know (200–300 lines) and list the places where memory is freed implicitly or where an error can be ignored. Mark which of these Rust would force you to write explicitly.
2. Replace `BTreeSet` with `HashSet` in the example. How did the output order change, and why?
3. Find two tasks in [The Computer Language Benchmarks Game](https://benchmarksgame-team.pages.debian.net/benchmarksgame/) where Rust and Go are nearly equal and one where the gap is large. Look at the sources: how do the solutions differ?

## Sources

- [The Rust Programming Language, 1. Getting Started](https://doc.rust-lang.org/book/ch01-00-getting-started.html)
- [The Rust Programming Language, 16. Fearless Concurrency](https://doc.rust-lang.org/book/ch16-00-concurrency.html)
- [`std::collections::BTreeSet`](https://doc.rust-lang.org/std/collections/struct.BTreeSet.html)
