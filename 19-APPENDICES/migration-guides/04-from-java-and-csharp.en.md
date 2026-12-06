---
id: from-java-and-csharp
type: guide
title: "Rust for Java and C# programmers"
status: review
source_hash: "1b3a3f78f094"
---

# Rust for Java and C# programmers

In Java and C# almost everything is an object on the heap that references point to, and a garbage collector frees the memory. In Rust a value by default lives where it was declared (on the stack, in a field, in a vector), it has one owner, and it's freed the moment the owner goes out of scope. That leads to the main shift in design: a graph of objects referencing each other is built differently in Rust, and class hierarchies are replaced with traits and enums.

## Mapping the concepts

| Java / C# | Rust | Where to read |
|---|---|---|
| `class` | `struct` and `impl` | ["Structs"](../../05-DATA-STRUCTURES/01-structs.en.md), ["Methods and impl blocks"](../../05-DATA-STRUCTURES/02-methods-and-impl.en.md) |
| `interface` | a trait | ["Traits"](../../07-GENERICS-AND-TRAITS/02-traits.en.md) |
| default methods in interfaces | default methods in traits | ["Traits"](../../07-GENERICS-AND-TRAITS/02-traits.en.md) |
| class inheritance | composition, traits, `enum` | ["Trait objects and dyn"](../../07-GENERICS-AND-TRAITS/07-trait-objects.en.md), ["Enums"](../../05-DATA-STRUCTURES/03-enums.en.md) |
| `abstract class` with shared fields | a struct with the shared fields plus a trait for the behavior that differs | ["API design"](../../15-SOFTWARE-ARCHITECTURE/02-api-design.en.md) |
| `null` | `Option<T>` | ["Option instead of null"](../../05-DATA-STRUCTURES/04-option.en.md) |
| exceptions | `Result<T, E>`; a panic for programmer errors | ["Result and the ? operator"](../../06-ERROR-HANDLING/02-result-and-question-mark.en.md) |
| `try-with-resources` / `using` | `Drop` | ["Drop and RAII"](../../04-OWNERSHIP-SYSTEM/09-drop-and-raii.en.md) |
| `equals` / `hashCode` / `Equals` / `GetHashCode` | `#[derive(PartialEq, Eq, Hash)]` | ["Standard traits: Debug, Clone, PartialEq, Ord, Hash, Default"](../../07-GENERICS-AND-TRAITS/04-standard-traits.en.md) |
| `toString()` / `ToString()` | the `Display` trait | ["Standard traits: Debug, Clone, PartialEq, Ord, Hash, Default"](../../07-GENERICS-AND-TRAITS/04-standard-traits.en.md) |
| `Comparable` / `IComparable` | `PartialOrd`, `Ord` | ["Standard traits: Debug, Clone, PartialEq, Ord, Hash, Default"](../../07-GENERICS-AND-TRAITS/04-standard-traits.en.md) |
| generics (erased in Java, reified in C#) | generics, monomorphization | ["Generics"](../../07-GENERICS-AND-TRAITS/01-generics.en.md), ["Monomorphization and dynamic dispatch"](../../09-MEMORY-AND-INTERNALS/03-monomorphization-and-dispatch.en.md) |
| Stream API / LINQ | iterators | ["Iterators"](../../05-DATA-STRUCTURES/10-iterators.en.md) |
| `final` / `readonly` | immutable by default, `mut` on request | ["Variables, mutability and shadowing"](../../03-RUST-FUNDAMENTALS/01-variables-and-mutability.en.md) |
| `record` | a `struct` with `#[derive(...)]` | ["Structs"](../../05-DATA-STRUCTURES/01-structs.en.md) |
| `sealed` hierarchies and `switch` on types | `enum` and `match` | ["Pattern matching: match, if let, let else"](../../05-DATA-STRUCTURES/05-pattern-matching.en.md) |
| `synchronized`, `lock` | `Mutex<T>`: the data inside the lock | ["Mutex, RwLock and Arc"](../../10-CONCURRENCY-AND-ASYNC/04-shared-state.en.md) |
| `CompletableFuture`, `Task`, `async`/`await` | `Future`, `async`/`await`, the Tokio runtime | ["async/await basics"](../../10-CONCURRENCY-AND-ASYNC/08-async-basics.en.md) |
| Maven, Gradle, NuGet | Cargo | ["Packages, crates and modules"](../../12-CARGO-AND-ECOSYSTEM/01-packages-and-crates.en.md) |
| JUnit, xUnit | `cargo test` | ["Unit tests"](../../13-TESTING-AND-QUALITY/01-unit-tests.en.md) |
| packages and namespaces | modules | ["Modules, paths and visibility"](../../03-RUST-FUNDAMENTALS/09-modules-and-paths.en.md) |

## An interface and several implementations

Code that in Java would be a `Shape` interface and two classes:

```rust
use std::f64::consts::PI;

trait Shape {
    fn area(&self) -> f64;
    fn name(&self) -> String {
        String::from("shape")
    }
}

struct Circle { r: f64 }
struct Rect { w: f64, h: f64 }

impl Shape for Circle {
    fn area(&self) -> f64 { PI * self.r * self.r }
    fn name(&self) -> String { format!("circle r={}", self.r) }
}

impl Shape for Rect {
    fn area(&self) -> f64 { self.w * self.h }
}

fn main() {
    let shapes: Vec<Box<dyn Shape>> = vec![Box::new(Circle { r: 1.0 }), Box::new(Rect { w: 2.0, h: 3.0 })];
    for s in &shapes {
        println!("{}: {:.2}", s.name(), s.area());
    }
}
```

```output
circle r=1: 3.14
shape: 6.00
```

`Box<dyn Shape>` is the closest counterpart of an interface reference: a value on the heap and a call through a virtual method table. If the set of shapes is known in advance, Rust code more often uses `enum Shape { Circle { r: f64 }, Rect { w: f64, h: f64 } }` and `match`: the compiler checks that every variant is handled, like a `switch` over a `sealed` hierarchy.

## Equality and hashing in one line

What in Java requires overriding `equals` and `hashCode` (and not forgetting one of them) is derived automatically in Rust and always consistent:

```rust
use std::collections::HashSet;

#[derive(Debug, Clone, PartialEq, Eq, Hash)]
struct UserId {
    tenant: String,
    id: u64,
}

fn main() {
    let mut seen = HashSet::new();
    seen.insert(UserId { tenant: "acme".into(), id: 7 });
    let again = UserId { tenant: "acme".into(), id: 7 };
    println!("{}", seen.contains(&again));
}
```

```output
true
```

## What will feel unfamiliar

### Objects that reference each other

A doubly linked list, a tree with a parent pointer, an "order ↔ customer" graph are written in Java without a second thought. In Rust a value has one owner, and references can't form a cycle without `Rc` and `Weak`. It's usually better to keep objects in a `Vec` and refer to them by index or ID: that's faster and easier to debug. See ["Rc and Arc: shared ownership"](../../08-ADVANCED-FEATURES/02-rc-and-arc.en.md) and ["Data and the CPU cache"](../../14-PERFORMANCE/03-data-oriented-design.en.md).

### No `null`, no exceptions

A missing value is an `Option`, an error is a `Result`, and both are visible in the type. `NullPointerException` and an unexpected unchecked exception stop being a class of bugs, but every call that can fail has to be handled explicitly or passed on with `?`.

### Futures are lazy

A `Task` in C# and a `CompletableFuture` in Java start running right after they're created. A Rust `Future` does nothing until it's awaited with `.await` or handed to the runtime with `tokio::spawn`. Calling an `async fn` without `.await` is a common mistake; the compiler warns about it.

### No garbage collector, but no manual `free` either

Memory is freed in the owner's `Drop`, deterministically. There are no finalizers, no collector pauses and no heap tuning. In exchange the compiler requires that a reference not outlive its value.

## What to expect from speed

A well-warmed JVM or CLR is often close to Rust in speed on long computations. The noticeable difference is usually elsewhere: in memory (no object headers and no heap headroom for the collector), in startup time, and in the absence of collector pauses. For latency-sensitive work, that's the reason to switch. Measure before deciding: ["Measure first: profiling"](../../14-PERFORMANCE/01-measure-first.en.md).

## Where to go next

- How to design an API without inheritance: ["API design"](../../15-SOFTWARE-ARCHITECTURE/02-api-design.en.md), ["Type-driven design: newtypes and invalid states"](../../05-DATA-STRUCTURES/12-type-driven-design.en.md).
- Backend development: ["Tokio in practice"](../../10-CONCURRENCY-AND-ASYNC/10-tokio.en.md), ["An HTTP service with axum"](../../16-SPECIALIZATIONS/backend/02-http-with-axum.en.md).
- Calling Rust from the JVM or .NET through a C interface: ["Rust from Python (PyO3), Node.js and other languages"](../../11-UNSAFE-AND-FFI/08-rust-from-other-languages.en.md).
