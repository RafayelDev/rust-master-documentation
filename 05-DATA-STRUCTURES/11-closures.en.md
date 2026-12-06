---
id: closures
type: lesson
title: "Closures"
level: beginner
status: review
prerequisites: [iterators]
edition: 2024
source_hash: "e71980493c45"
---

# Closures

A closure is an anonymous function that can use variables from the environment where it was created. You have already written closures as arguments to `map` and `filter`: `|o| o.paid`. Here we look at how a closure captures variables, how the `Fn`, `FnMut` and `FnOnce` traits differ, and what `move` is for.

## What you will learn

- Write closures with parameters, types and a block body.
- Explain the three ways of capturing: by reference, by mutable reference, by value.
- Choose the `Fn`, `FnMut` or `FnOnce` bound for a function that takes a closure.
- Understand when `move` is needed.

## Syntax

```rust
let add = |a: i32, b: i32| -> i32 { a + b };
let double = |x| x * 2;
let greet = || println!("привет");

println!("{} {}", add(2, 3), double(21));
greet();
```

```output
5 42
привет
```

Parameters go between vertical bars. Parameter and result types are usually inferred from use, so they are left out. If the body is a single expression, braces aren't needed.

Every closure has its own unique type that can't be named. That's why functions take closures through a generic parameter with a trait bound: `F: Fn(i32) -> i32`.

## Capturing variables

A closure captures environment variables in the weakest way that suffices for its body:

```rust
let threshold = 10;
let above = |x: &i32| *x > threshold;

let mut log = Vec::new();
let mut record = |msg: &str| log.push(msg.to_string());
record("start");
record("stop");

let name = String::from("report.txt");
let consume = move || name.len();

let nums = [5, 12, 30];
println!("{:?}", nums.iter().filter(|x| above(x)).collect::<Vec<_>>());
println!("{log:?} {}", consume());
```

```output
[12, 30]
["start", "stop"] 10
```

- `above` only reads `threshold`, so it captures it by reference.
- `record` changes `log`, so it captures a mutable reference. The closure itself must then be declared `mut`, and while it is alive `log` can't be used directly.
- `consume` with `move` takes ownership of `name`.

## `Fn`, `FnMut`, `FnOnce`

Every closure implements one or more traits:

| Trait | What the closure does | How many times it can be called |
|---|---|---|
| `FnOnce` | gives away a captured value (for example, returns it) | once |
| `FnMut` | changes what it captured | many times, but needs `&mut` access |
| `Fn` | only reads what it captured | many times, including concurrently |

Every `Fn` is also `FnMut` and `FnOnce`. A function taking a closure requires the weakest trait it can get by with:

```rust
fn apply_twice<F: FnMut()>(mut f: F) {
    f();
    f();
}

fn run_once<F: FnOnce() -> String>(f: F) -> String {
    f()
}

let mut counter = 0;
apply_twice(|| counter += 1);
println!("{counter}");

let token = String::from("abc");
let taken = run_once(move || token);
println!("{taken}");
```

```output
2
abc
```

`apply_twice` calls the closure twice, so it requires `FnMut`, not `FnOnce`. `run_once` calls it once and can accept a closure that gives away the captured string. If `run_once` required `Fn`, such a closure wouldn't fit.

## move

`move` makes a closure take ownership of the captured variables even if a reference would do. You need it when the closure outlives the current function: it is sent to another thread or returned from a function.

```rust
fn make_counter(start: u32) -> impl FnMut() -> u32 {
    let mut n = start;
    move || {
        n += 1;
        n
    }
}

let mut next_id = make_counter(100);
println!("{} {} {}", next_id(), next_id(), next_id());
```

```output
101 102 103
```

Without `move` the closure would hold a reference to the local variable `n`, which is dropped when `make_counter` returns, and the compiler would report E0373. For `Copy` types `move` copies the value, and the original variable remains usable.

## Common mistakes

Forgetting `mut` on a closure that changes what it captured: `let record = |m| log.push(m);` followed by `record(...)` gives E0596. Declare `let mut record`.

Requiring `Fn` in your function when `FnMut` or `FnOnce` would do. Users can't pass a closure that accumulates something. Start with `FnOnce` if there is one call, and with `FnMut` if there are several.

Trying to use a variable after passing it into a `move` closure. If you need a copy outside too, clone before creating the closure: `let name2 = name.clone(); let f = move || name2.len();`.

## Exercises

1. Write `fn compose<A, B, C>(f: impl Fn(A) -> B, g: impl Fn(B) -> C) -> impl Fn(A) -> C`.
2. Sort a vector of structs by a field whose name is chosen by a variable: pass `sort_by_key` a closure selected with `match`.
3. Create a call counter: a closure that counts how many times it has been called and prints the call number.

## Sources

- [The Rust Programming Language, 13.1. Closures](https://doc.rust-lang.org/book/ch13-01-closures.html)
- [The Rust Reference: Closure expressions](https://doc.rust-lang.org/reference/expressions/closure-expr.html)
- [`std::ops::Fn`](https://doc.rust-lang.org/std/ops/trait.Fn.html), [`FnMut`](https://doc.rust-lang.org/std/ops/trait.FnMut.html), [`FnOnce`](https://doc.rust-lang.org/std/ops/trait.FnOnce.html)
