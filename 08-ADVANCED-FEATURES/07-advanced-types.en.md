---
id: advanced-types
type: lesson
title: "Type aliases, the never type, dynamically sized types"
level: advanced
status: review
prerequisites: [generics, trait-objects]
edition: 2024
source_hash: "8ddb0309c859"
---

# Type aliases, the never type, dynamically sized types

The three topics of this lesson have one thing in common: they show up more often in standard library signatures than in application code. `type` gives a long type a short name. The `!` type describes expressions that never produce a value. Dynamically sized types (`str`, `[T]`, `dyn Trait`) explain why functions sometimes have a `?Sized` bound.

## What you will learn

- Declare type aliases and tell them apart from new types.
- Understand why `panic!`, `return` and `loop` without `break` fit into any `match` arm.
- Know what dynamically sized types are and when to write `T: ?Sized`.

## Type aliases

```rust
use std::collections::HashMap;

type UserId = u64;
type Index = HashMap<String, Vec<UserId>>;
type Result<T> = std::result::Result<T, String>;

fn find<'a>(index: &'a Index, tag: &str) -> Result<&'a [UserId]> {
    index.get(tag).map(|v| v.as_slice()).ok_or(format!("нет тега {tag}"))
}

let mut index = Index::new();
index.insert("rust".into(), vec![7, 12]);
println!("{:?}", find(&index, "rust"));
println!("{:?}", find(&index, "go"));

let id: UserId = 5;
let raw: u64 = id;
println!("{}", raw + 1);
```

```output
Ok([7, 12])
Err("нет тега go")
6
```

An alias is just another name for the same type. `UserId` and `u64` are interchangeable, so the compiler won't stop you from mixing up a `UserId` with an order count. If you need that protection, declare a new type (`struct UserId(u64)`), as in the lesson [Type-driven design](../05-DATA-STRUCTURES/12-type-driven-design.en.md).

The `type Result<T> = std::result::Result<T, Error>` technique is common in libraries: `std::io::Result<T>` works exactly this way.

## The never type

The expressions `panic!()`, `return`, `break`, `continue`, `loop` without `break` and `std::process::exit()` never finish with a value. Their type is `!`, and it coerces to any other type:

```rust
fn parse_level(s: &str) -> u8 {
    match s {
        "low" => 1,
        "high" => 3,
        other => panic!("неизвестный уровень {other}"),
    }
}

let inputs = ["low", "7", "high"];
let mut total = 0;
for s in inputs {
    let n: u8 = match s.parse() {
        Ok(n) => n,
        Err(_) => continue,
    };
    total += n;
}
println!("{} {}", parse_level("high"), total);
```

```output
3 7
```

The arms of a `match` must have one type. `panic!(...)` and `continue` have type `!`, so they agree with `u8`. A function that never returns is declared as `fn fail() -> !`.

## Dynamically sized types

The size of most types is known at compile time: `i32` is 4 bytes, `(u8, u64)` is 16. `str`, `[T]` and `dyn Trait` have no size: a string can be any length. Such types are called dynamically sized (DSTs), and they exist only behind a pointer: `&str`, `Box<[T]>`, `&dyn Trait`. A pointer to them stores an extra field: the length for slices and strings, the method table address for trait objects.

```rust
println!("{} {}", size_of::<&u8>(), size_of::<&[u8]>());
println!("{} {}", size_of::<&str>(), size_of::<Box<str>>());
```

```output
8 16
16 16
```

The output was obtained on a 64-bit platform.

## ?Sized

A generic parameter `T` requires `T: Sized` by default. So `fn show<T: Display>(x: &T)` won't accept a `&str` as `T = str`. The requirement is lifted by writing `?Sized`:

```rust
use std::fmt::Display;

fn bracket<T: Display + ?Sized>(x: &T) -> String {
    format!("[{x}]")
}

println!("{}", bracket("строка"));
println!("{}", bracket(&42));
let s: &dyn Display = &3.5;
println!("{}", bracket(s));
```

```output
[строка]
[42]
[3.5]
```

`?Sized` means "may or may not have a size". A parameter `T` with it can be used only behind a pointer: `&T`, `Box<T>`. The standard library writes `?Sized` wherever it does no harm: on `Box<T>`, `Rc<T>`, `AsRef<T>` and `Borrow<T>`.

## Common mistakes

Expecting a type alias to protect against mix-ups. `type Meters = f64` and `type Feet = f64` add together without errors.

Declaring a function `-> !` that can actually return. The compiler checks the body and reports E0308 if some path finishes.

Writing `fn f(s: str)`. An unsized parameter can't be passed by value (E0277); you need a `&str` reference.

## Exercises

1. Declare `type Callback = Box<dyn Fn(&str) -> bool>` and a vector of such handlers.
2. Write `fn fatal(msg: &str) -> !` that prints a message and exits the process with code 1, and use it in a `match` arm.
3. Make a function `fn longest<T: AsRef<str> + ?Sized>(items: &[&T]) -> usize` and test it on a `&[&str]`.

## Sources

- [The Rust Programming Language, 20.3. Advanced Types](https://doc.rust-lang.org/book/ch20-03-advanced-types.html)
- [The Rust Reference: Never type](https://doc.rust-lang.org/reference/types/never.html)
- [The Rust Reference: Dynamically Sized Types](https://doc.rust-lang.org/reference/dynamically-sized-types.html)
- [`std::marker::Sized`](https://doc.rust-lang.org/std/marker/trait.Sized.html)
