---
id: strings
type: lesson
title: "Strings: String, &str and UTF-8"
level: beginner
status: review
prerequisites: [slices]
edition: 2024
source_hash: "c98338f35e6e"
---

# Strings: String, &str and UTF-8

`"привет".len()` returns 12, not 6, and `s[0]` doesn't compile. Both quirks follow from one decision: a string in Rust is a sequence of UTF-8 bytes, not an array of characters. This saves memory and avoids re-encoding when reading files and network data, but you have to know where you are dealing with bytes and where with characters.

## What you will learn

- Choose between `String` and `&str` in fields, parameters and results.
- Create, change and concatenate strings.
- Walk a string by characters and by bytes, and understand why there is no indexing by position.
- Format values with `format!`.

## String and &str

`String` owns a buffer on the heap and can grow. `&str` is a slice: a reference to bytes owned by someone else. A literal `"text"` has type `&'static str`.

```rust
let literal: &str = "Rust";
let mut owned: String = String::from(literal);
owned.push_str(" 2024");
owned.push('!');
let view: &str = &owned;
let part: &str = &owned[..4];
println!("{owned} | {view} | {part}");
```

```output
Rust 2024! | Rust 2024! | Rust
```

The rule for signatures: take `&str` if the string only needs to be read; take `String` if the function will store it; return `String` if the string is created inside. `&String` coerces to `&str` automatically, so a function with a `&str` parameter accepts both.

## Creating and concatenating

```rust
let a = String::from("hello");
let b = "world".to_string();
let c: String = "!".into();
let joined = a + " " + &b + &c;
println!("{joined}");

let parts = ["2026", "12", "05"];
println!("{}", parts.join("-"));
println!("{}", format!("{}:{:02}", 9, 5));
let mut log = String::with_capacity(64);
for i in 1..=3 {
    log.push_str(&i.to_string());
}
println!("{log}");
```

```output
hello world!
2026-12-05
9:05
123
```

The `+` operator takes ownership of the left string and appends the right one to it, so the left side is a `String` and the right a `&str`. To build a string from several parts, `format!` or `push_str` read better. If the final size is known in advance, `String::with_capacity` avoids needless reallocations.

## Bytes and characters

```rust
let s = "привет 🦀";
println!("байт: {}", s.len());
println!("символов: {}", s.chars().count());
println!("первый символ: {:?}", s.chars().next());
println!("байты первого: {:?}", &s.as_bytes()[..2]);
for (i, ch) in s.char_indices().filter(|(_, c)| !c.is_alphabetic()) {
    println!("{i}: {ch:?}");
}
```

```output
байт: 17
символов: 8
первый символ: Some('п')
байты первого: [208, 191]
12: ' '
13: '🦀'
```

A Cyrillic letter takes two bytes in UTF-8, an emoji four. `len()` returns the number of bytes, `chars().count()` the number of characters, and counting them means walking the whole string. That's why there is no `s[i]`: getting the i-th character in constant time is impossible, and the i-th byte is usually not what you want.

Slicing by byte indices, `&s[a..b]`, works, but panics if a boundary falls inside a character. Take slice indices from `find`, `char_indices` and `split_once`: they always return character boundaries.

What a user sees as one letter sometimes consists of several `char` values: й can be written as и plus a combining mark. Working with such graphemes requires the `unicode-segmentation` crate.

## Useful methods

```rust
let line = "  Name: Ann; Age: 31  ";
let trimmed = line.trim();
let fields: Vec<&str> = trimmed.split("; ").collect();
println!("{fields:?}");
println!("{}", trimmed.starts_with("Name"));
println!("{}", trimmed.replace("Ann", "Bob"));
println!("{}", trimmed.to_lowercase());
if let Some((k, v)) = fields[1].split_once(": ") {
    println!("{k} = {}", v.parse::<u32>().unwrap() + 1);
}
```

```output
["Name: Ann", "Age: 31"]
true
Name: Bob; Age: 31
name: ann; age: 31
Age = 32
```

Methods that return parts of a string (`trim`, `split`, `split_once`, `lines`) hand out `&str` slices without copying. Methods that build new text (`replace`, `to_lowercase`, `repeat`) return a `String`.

## Common mistakes

Indexing a string with a number:

```rust,compile_fail,E0277
let s = String::from("hello");
let first = s[0];
```

`String` doesn't implement indexing by `usize`. Use `s.chars().next()`, `s.as_bytes()[0]` for a byte, or `&s[..1]` for a slice if you are sure the first character is one byte.

Using `len()` as the length a user sees: a limit of 20 characters checked with `len()` cuts a Russian name off twice as early. Count `chars().count()`.

Creating a `String` where a `&str` would do: `fn greet(name: String)` forces callers to allocate for every string. Take `&str`.

## Exercises

1. Write a function that reverses a string by characters, and test it on привет.
2. Write `fn truncate(s: &str, max_chars: usize) -> &str` that doesn't panic on multi-byte characters. Hint: `char_indices().nth(max_chars)`.
3. Count word frequencies in a text, ignoring case and punctuation.

## Sources

- [The Rust Programming Language, 8.2. Storing UTF-8 Encoded Text with Strings](https://doc.rust-lang.org/book/ch08-02-strings.html)
- [`std::string::String`](https://doc.rust-lang.org/std/string/struct.String.html)
- [Primitive type `str`](https://doc.rust-lang.org/std/primitive.str.html)
- [`std::fmt`](https://doc.rust-lang.org/std/fmt/index.html)
