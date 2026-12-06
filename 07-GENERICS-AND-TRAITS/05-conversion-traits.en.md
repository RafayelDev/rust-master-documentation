---
id: conversion-traits
type: lesson
title: "From, Into, TryFrom, AsRef"
level: intermediate
status: review
prerequisites: [traits, trait-bounds]
edition: 2024
source_hash: "a763d05faf9a"
---

# From, Into, TryFrom, AsRef

`String::from("x")`, `"x".into()`, `u8::try_from(300)`, a function that accepts both a `&str` and a `PathBuf`: all of these are the four conversion traits from `std::convert`. They provide a common vocabulary: if a type can turn into another, that's expressed with one of them, not with a `to_something` method under an arbitrary name.

## What you will learn

- Implement `From` and get `Into` for free.
- Describe a conversion that can fail with `TryFrom`.
- Accept "anything that looks like a string or a path" in a function with `AsRef` and `Into`.

## From and Into

```rust
#[derive(Debug)]
struct Rgb(u8, u8, u8);

impl From<u32> for Rgb {
    fn from(hex: u32) -> Self {
        Rgb((hex >> 16) as u8, (hex >> 8) as u8, hex as u8)
    }
}

impl From<Rgb> for String {
    fn from(c: Rgb) -> String {
        format!("#{:02x}{:02x}{:02x}", c.0, c.1, c.2)
    }
}

let orange = Rgb::from(0xFF8800);
println!("{orange:?}");

let back: String = orange.into();
println!("{back}");

let teal: Rgb = 0x008080.into();
println!("{teal:?}");
```

```output
Rgb(255, 136, 0)
#ff8800
Rgb(0, 128, 128)
```

Implement `From`, not `Into`. The standard library has a blanket implementation `impl<T, U: From<T>> Into<U> for T`, so `into()` appears automatically. Calling `.into()` requires the target type to be known: from a variable annotation, a function parameter type, or a return type.

`From` should be cheap and lose no meaning. `From<u32> for Rgb` is fine, while the standard library has no `From<f64> for i32` precisely because the fractional part would be lost silently.

## TryFrom

If a conversion can fail, implement `TryFrom` with an error type:

```rust
#[derive(Debug)]
struct Percent(u8);

impl TryFrom<i32> for Percent {
    type Error = String;

    fn try_from(v: i32) -> Result<Self, Self::Error> {
        if (0..=100).contains(&v) {
            Ok(Percent(v as u8))
        } else {
            Err(format!("{v} вне диапазона 0..=100"))
        }
    }
}

println!("{:?}", Percent::try_from(42));
println!("{:?}", Percent::try_from(-1));

let p: Result<Percent, _> = 250.try_into();
println!("{p:?}");
println!("{:?}", u8::try_from(300_i32).is_err());
```

```output
Ok(Percent(42))
Err("-1 вне диапазона 0..=100")
Err("250 вне диапазона 0..=100")
true
```

As with `Into`, `TryInto` appears on its own. For numeric types the standard library already implements `TryFrom` for all narrowing conversions, and it's a safe replacement for `as`, which truncates the value silently.

## Into in parameters

`Into` in a function parameter spares the caller an explicit conversion:

```rust
struct Label {
    text: String,
}

impl Label {
    fn new(text: impl Into<String>) -> Self {
        Label { text: text.into() }
    }
}

let a = Label::new("из &str");
let b = Label::new(String::from("из String"));
let owned = String::from("переиспользуем");
let c = Label::new(owned);
println!("{} | {} | {}", a.text, b.text, c.text);
```

```output
из &str | из String | переиспользуем
```

If the caller passes a `String`, it moves without copying. If it passes a `&str`, it's copied once. This is handy for constructors that store a `String` anyway.

## AsRef

`AsRef<T>` is a cheap reference-to-reference conversion. It's used when a function only needs to read data:

```rust
use std::path::{Path, PathBuf};

fn extension_of<P: AsRef<Path>>(path: P) -> Option<String> {
    path.as_ref().extension().map(|e| e.to_string_lossy().into_owned())
}

println!("{:?}", extension_of("report.pdf"));
println!("{:?}", extension_of(String::from("archive.tar.gz")));
println!("{:?}", extension_of(PathBuf::from("Makefile")));
```

```output
Some("pdf")
Some("gz")
None
```

This is how `std::fs::read_to_string`, `File::open` and most functions that take a path work. The difference from `Into`: `AsRef` doesn't take ownership and allocates nothing, while `Into<String>` creates a new string if given a reference.

## Common mistakes

Implementing `Into` instead of `From`. It works, but the type lacks `From`, and `?` can't use the conversion for errors.

Using `From` for a conversion that can fail and panicking inside. That's what `TryFrom` is for.

Overusing `impl Into<T>` in parameters. Each such parameter makes the function generic: compile time grows and the signature is harder to read. For internal code a concrete type is enough.

## Exercises

1. Implement `TryFrom<&str> for Rgb` that parses a string like `#ff8800`.
2. Write a function `fn count_lines(path: impl AsRef<Path>) -> std::io::Result<usize>`.
3. Explain why `let x = 5_u8.into();` doesn't compile, and fix the line.

## Sources

- [`std::convert`](https://doc.rust-lang.org/std/convert/index.html)
- [Rust by Example: From and Into](https://doc.rust-lang.org/rust-by-example/conversion/from_into.html)
- [Rust by Example: TryFrom and TryInto](https://doc.rust-lang.org/rust-by-example/conversion/try_from_try_into.html)
- [Rust API Guidelines: Conversions (C-CONV-TRAITS)](https://rust-lang.github.io/api-guidelines/interoperability.html#conversions-use-the-standard-traits-from-asref-asmut-c-conv-traits)
