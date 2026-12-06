---
id: editions-overview
type: reference
title: "Editions 2015, 2018, 2021 and 2024"
status: review
source_hash: "c40c841b1535"
---

# Editions 2015, 2018, 2021 and 2024

An edition is a set of language changes that would break existing code if they were switched on for everyone at once. It's set per crate with the `edition` field in `Cargo.toml`. Crates of different editions depend on each other freely: a 2015 library plugs into a 2024 program with no conditions. The compiler supports every edition, and new features that break nothing (such as `let else` or `async fn` in traits) arrive at once in every edition where they're syntactically possible.

```toml
[package]
name = "app"
version = "0.1.0"
edition = "2024"
```

If the field is missing, Cargo assumes 2015 and warns about it. `cargo new` always writes the current edition.

## How to move a crate to a new edition

1. Update the compiler and make sure `cargo build` and `cargo test` pass without changes.
2. Run `cargo fix --edition`. The command edits the code so it compiles in both the old and the new edition, and leaves warnings where it couldn't.
3. Change `edition` in `Cargo.toml`.
4. `cargo build` and `cargo test` again. Look at the tests especially closely if the move changes when temporaries are dropped (2024): such changes alter behavior, not just compilation.
5. Optionally, `cargo fix --edition-idioms` moves the code to the new edition's idioms, for example removing `extern crate`.

In a workspace, move crates one at a time: each crate can be on its own edition.

## 2015

The first edition, Rust 1.0 (May 2015). Code without an `edition` field compiles as 2015. Features you'll meet in old code:

- `extern crate serde;` at the crate root is required for every dependency;
- paths in `use` start from the crate root, while in the rest of the code they start from the current module;
- a trait object is written without `dyn`: `Box<Display>`;
- `async`, `await`, `dyn` and `try` are ordinary identifiers.

## 2018

Rust 1.31 (December 2018). The main change is the module system.

| Change | Before (2015) | After (2018) |
|---|---|---|
| Dependencies | `extern crate rand;` | not needed: the crate name is visible in every module |
| Paths from the root | `use ::config::Settings` or `use config::Settings` | `use crate::config::Settings` |
| Macros from dependencies | `#[macro_use] extern crate log;` | `use log::info;` |
| Trait objects | `Box<Error>` | `Box<dyn Error>` (the old form is a warning) |
| Keywords | `async`, `await`, `dyn`, `try` are identifiers | reserved |
| Anonymous parameters in traits | `fn f(u8);` | forbidden, a name is required: `fn f(x: u8);` |

An identifier that became a keyword is still reachable as a raw identifier with `r#`. This is how 2018 code calls a function named `async` from a 2015 library:

```rust
fn r#async() -> u8 {
    1
}

fn main() {
    println!("{}", r#async());
}
```

```output
1
```

2018 also brought non-lexical lifetimes (NLL); they were later enabled for 2015 too, so today this isn't an edition difference.

## 2021

Rust 1.56 (October 2021).

### Disjoint field capture in closures

A closure captures only the fields it uses, not the whole struct. In 2018 this code didn't compile: the closure held a borrow of all of `p`.

```rust,compile_fail,E0502,edition2018
struct Point { name: String, log: Vec<String> }

fn main() {
    let mut p = Point { name: String::from("origin"), log: Vec::new() };
    let print_name = || println!("{}", p.name);
    p.log.push(String::from("moved"));
    print_name();
}
```

In 2021 and later it works:

```rust
struct Point { name: String, log: Vec<String> }

fn main() {
    let mut p = Point { name: String::from("origin"), log: Vec::new() };
    let print_name = || println!("{}", p.name);
    p.log.push(String::from("moved"));
    print_name();
    println!("{:?}", p.log);
}
```

```output
origin
["moved"]
```

The flip side: the drop order of captured fields can differ from 2018 if they implement `Drop`. `cargo fix --edition` inserts `let _ = &p;` where it matters.

### `into_iter` for arrays

`array.into_iter()` yields elements by value. In 2018 a method call on an array resolved through the slice and yielded references, so you couldn't collect a `Vec<String>` from an array like this:

```rust,compile_fail,E0277,edition2018
fn main() {
    let words = [String::from("a"), String::from("b")];
    let owned: Vec<String> = words.into_iter().collect();
    println!("{owned:?}");
}
```

From 2021 the same code compiles. The `IntoIterator for [T; N]` implementation exists in every edition; only the resolution of the `.into_iter()` method-call syntax changes.

### Everything else

- `TryFrom`, `TryInto` and `FromIterator` were added to the prelude. If your type has its own `try_into` method, a call can become ambiguous.
- `panic!("{}")` with one argument is always parsed as a format string, like `println!`.
- Prefixes before literals and identifiers are reserved: `z"..."`, `k#name`. This is what later made `c"..."` (C strings) possible.
- A trait object without `dyn` and the range pattern `a...b` became errors. For `Box<Display>` the error is E0782.
- The `$x:pat` fragment in `macro_rules!` accepts `A | B`. The old behavior is `$x:pat_param`.
- Cargo uses feature resolver version 2 by default: features of dependencies for the build and for `dev-dependencies` aren't merged.

## 2024

Rust 1.85 (February 2025). The largest edition by number of changes; most of them concern the lifetime of temporary values and making `unsafe` explicit.

### Return-position `impl Trait` captures all lifetime parameters

The hidden type of a return-position `impl Trait` may now use any lifetime parameter from the signature. In 2021 this code gave E0700, and you had to write `+ 'a`:

```rust,compile_fail,E0700,edition2021
fn evens<'a>(xs: &'a [i32]) -> impl Iterator<Item = i32> {
    xs.iter().copied().filter(|x| x % 2 == 0)
}

fn main() {
    println!("{:?}", evens(&[1, 2, 3, 4]).collect::<Vec<_>>());
}
```

In 2024 it compiles. If you don't want the capture, you can narrow it: `impl Iterator<Item = i32> + use<>`.

### Temporaries in `if let`

A temporary in an `if let` condition is dropped before the `else` branch, not after the whole expression. In 2021 this code compiled but panicked at run time: the borrow from `borrow()` was still alive in `else`, and `borrow_mut()` ran into it.

```rust,should_panic,edition2021
use std::cell::RefCell;

fn fill(cache: &RefCell<Option<u32>>) {
    if let Some(v) = *cache.borrow() {
        println!("cached: {v}");
    } else {
        *cache.borrow_mut() = Some(42);
        println!("filled");
    }
}

fn main() {
    let cache = RefCell::new(None);
    fill(&cache);
    fill(&cache);
}
```

In 2024 the same code works:

```rust
use std::cell::RefCell;

fn fill(cache: &RefCell<Option<u32>>) {
    if let Some(v) = *cache.borrow() {
        println!("cached: {v}");
    } else {
        *cache.borrow_mut() = Some(42);
        println!("filled");
    }
}

fn main() {
    let cache = RefCell::new(None);
    fill(&cache);
    fill(&cache);
}
```

```output
filled
cached: 42
```

The change can also break code that relied on a temporary living long, for example on holding a `MutexGuard` until the end of `else`. That's why tests after the move are mandatory.

### Temporaries in the tail expression

Temporaries in a block's last expression are dropped before that block's local variables. In 2021 this function gave E0597: `cell.borrow()` outlived `cell`.

```rust,compile_fail,E0597,edition2021
use std::cell::RefCell;

fn len_of(items: Vec<u8>) -> usize {
    let cell = RefCell::new(items);
    cell.borrow().len()
}

fn main() {
    println!("{}", len_of(vec![1, 2, 3]));
}
```

In 2024 it compiles without an intermediate variable.

### Explicit `unsafe`

- An `extern` block is written as `unsafe extern "C" { ... }`. Declarations inside are unsafe to call by default, but you can mark an individual function `safe fn` if you've checked its contract.
- Attributes whose misuse leads to undefined behavior are written with `unsafe`: `#[unsafe(no_mangle)]`, `#[unsafe(export_name = "...")]`, `#[unsafe(link_section = "...")]`.
- `std::env::set_var` and `std::env::remove_var` became `unsafe`: on many platforms they race with reads of the environment from other threads.
- Inside an `unsafe fn`, unsafe operations need their own `unsafe { ... }` block (the `unsafe_op_in_unsafe_fn` warning).
- References to a `static mut` (`&STATIC`, `&mut STATIC`) are forbidden by the deny-level `static_mut_refs` lint. Use `&raw const`, atomics or a `Mutex`.

```rust,compile_fail,E0133
fn main() {
    std::env::set_var("APP_MODE", "test");
}
```

This is what an `extern` block looks like in 2024:

```rust
unsafe extern "C" {
    safe fn abs(x: i32) -> i32;
}

fn main() {
    println!("{}", abs(-3));
}
```

```output
3
```

### Everything else

- `Future` and `IntoFuture` were added to the prelude.
- `Box<[T]>` implements `IntoIterator` by value; as with arrays in 2021, only the resolution of `.into_iter()` changes.
- During type inference the `!` type falls back to `!` rather than `()`. This affects rare code with `panic!()` or `return` in a value position of unknown type.
- `gen` became a reserved word (for future generators). Old names `gen` are written as `r#gen`; this concerns, for example, the `rand::Rng::gen` method, which newer versions of `rand` renamed to `random`.
- The `$e:expr` fragment in `macro_rules!` accepts `const { ... }` and `_`. The old behavior is `$e:expr_2021`.
- Cargo: resolver version 3 takes your package's `rust-version` into account and prefers dependency versions compatible with it.
- `rustfmt` got a "style edition" (`style_edition`), which by default matches the crate's edition.

## Finding out what changed without reading the whole list

`cargo fix --edition` lists the places it found. If it couldn't fix something automatically, look up the lint name from the warning in the Edition Guide: every change has its own page there with before-and-after examples.

## Sources

- [The Rust Edition Guide](https://doc.rust-lang.org/edition-guide/)
- [Rust 2018](https://doc.rust-lang.org/edition-guide/rust-2018/index.html)
- [Rust 2021](https://doc.rust-lang.org/edition-guide/rust-2021/index.html)
- [Rust 2024](https://doc.rust-lang.org/edition-guide/rust-2024/index.html)
- [The Cargo Book: the edition field](https://doc.rust-lang.org/cargo/reference/manifest.html#the-edition-field)
