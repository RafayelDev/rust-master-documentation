---
id: advanced-lifetimes
type: lesson
title: "Advanced lifetimes: 'static, variance, HRTB"
level: advanced
status: review
prerequisites: [lifetime-elision]
edition: 2024
source_hash: "cac8962e3bd3"
---

# Advanced lifetimes: 'static, variance, HRTB

The `T: 'static` bound in the signature of `thread::spawn` doesn't mean the value must live forever. The notation `for<'a> Fn(&'a str)` is not a typo. And a `&mut Vec<&'static str>` can't be passed where a `&mut Vec<&'a str>` is expected, even though a `&'static str` can be passed anywhere. Behind all three facts are concepts that appear in library code and in compiler messages.

## What you will learn

- Tell the reference `&'static T` apart from the bound `T: 'static`.
- Explain what variance is and why `&mut T` is invariant in `T`.
- Read and write higher-ranked trait bounds `for<'a>`.

## &'static T and T: 'static

`&'static T` is a reference valid for the entire run of the program: to a string literal, to a `static`, to a value deliberately leaked through `Box::leak`.

`T: 'static` is a bound on a type: `T` contains no references with a lifetime shorter than `'static`. A type that owns all of its data satisfies it: `String`, `Vec<u8>`, `i32`, a `Box<dyn Fn()>` without captured references. The value itself may still be dropped at any moment.

```rust
use std::thread;

fn spawn_owned<T: Send + 'static>(value: T) -> thread::JoinHandle<T> {
    thread::spawn(move || value)
}

let name = String::from("worker");
let h = spawn_owned(name);
println!("{}", h.join().unwrap());
```

```output
worker
```

A `String` satisfies `'static` even though it was created in `main` and will be dropped when `main` ends. `&name`, however, would not pass: a reference to a local variable could outlive it if the thread runs longer than `main`. Hence the common advice for `borrowed value does not live long enough` in `spawn`: pass the value by ownership, or use `thread::scope`.

## Variance

The `'static` lifetime is longer than any other, so a `&'static str` can be used where a `&'a str` is expected: the compiler shortens the lifetime. This is called covariance: `&'a T` is covariant in `'a` and in `T`.

With mutable references this is not allowed:

```rust,compile_fail,E0597
fn push_short<'a>(v: &mut Vec<&'a str>, s: &'a str) {
    v.push(s);
}

let mut words: Vec<&'static str> = vec!["static"];
{
    let local = String::from("local");
    push_short(&mut words, &local);
}
println!("{words:?}");
```

If a `&mut Vec<&'static str>` could be coerced to `&mut Vec<&'a str>`, the function would write a short-lived reference into the vector, and after the block `words` would hold a dangling reference even though its type promises `'static`. That's why `&mut T` is invariant in `T`: the types must match exactly. The same goes for `Cell<T>` and `RefCell<T>`.

A summary for the most common types:

| Type | In `'a` | In `T` |
|---|---|---|
| `&'a T` | covariant | covariant |
| `&'a mut T` | covariant | invariant |
| `Box<T>`, `Vec<T>` | — | covariant |
| `Cell<T>`, `RefCell<T>` | — | invariant |
| `fn(T) -> U` | — | contravariant in `T`, covariant in `U` |

In practice variance shows up in two places: in compiler messages like `lifetime may not live long enough` when working with `&mut`, and when writing your own types with raw pointers and `PhantomData`. The latter is the subject of the lesson PhantomData and typestate in chapter 08.

## Higher-ranked bounds

A function takes a closure that is called with a reference to a local variable. What lifetime should the closure's parameter have? A specific `'a` from the signature won't do: the local variable exists only inside the function. You need to say that the closure works for a reference with any lifetime:

```rust
fn apply_to_lines<F>(text: &str, f: F) -> Vec<usize>
where
    F: for<'a> Fn(&'a str) -> usize,
{
    let owned = text.to_uppercase();
    owned.lines().map(|line| f(line)).collect()
}

let lens = apply_to_lines("ab\ncde", |s| s.len());
println!("{lens:?}");
```

```output
[2, 3]
```

`for<'a>` reads as for any `'a`. This is a higher-ranked trait bound (HRTB). Most of the time it isn't written explicitly: the compiler expands `F: Fn(&str) -> usize` into the same thing by the elision rules. An explicit `for<'a>` is needed when the lifetime is mentioned twice, for example `for<'a> Fn(&'a str) -> &'a str`, or in trait bounds outside closures, for example `for<'a> &'a T: IntoIterator`.

## Common mistakes

Reading `T: 'static` as lives forever and trying to make every value `static`. Pass the value by ownership, and the bound is satisfied.

Using `Box::leak` to get a `&'static` and make an error go away. The memory is never freed. It is justified for configuration loaded once at startup, not for data created in a loop.

Adding `'static` to reference parameters so the compiler stops complaining. The function becomes unusable for anything but literals.

## Exercises

1. Which of these types satisfy `'static`: `String`, `&'static str`, `&'a str`, `Vec<&'static str>`, `Box<dyn Fn() + 'a>`?
2. Rewrite the `push_short` example so that it compiles by changing only the type of the `words` vector.
3. Write `fn find_by<F>(items: &[String], pred: F) -> Option<&String>` where `pred` takes a `&str`. Is an explicit `for<'a>` needed here?

## Sources

- [The Rustonomicon: Subtyping and Variance](https://doc.rust-lang.org/nomicon/subtyping.html)
- [The Rustonomicon: Higher-Rank Trait Bounds](https://doc.rust-lang.org/nomicon/hrtb.html)
- [The Rust Reference: Subtyping and Variance](https://doc.rust-lang.org/reference/subtyping.html)
- [The Rust Reference: Trait and lifetime bounds](https://doc.rust-lang.org/reference/trait-bounds.html)
