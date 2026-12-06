---
id: structs
type: lesson
title: "Structs"
level: beginner
status: review
prerequisites: [compound-types, ownership-rules]
edition: 2024
source_hash: "b8c3355b796e"
---

# Structs

A struct groups related values under one name and gives every field a name. Where a tuple `(String, u32, bool)` makes you remember what each position means, the struct `User { name, age, active }` says it itself. Structs are the main way to describe domain data in Rust.

## What you will learn

- Declare structs with named fields, tuple structs and fieldless structs.
- Create instances, including with field init shorthand and update syntax.
- Decide whether a field should hold a `String` or a `&str`.
- Derive `Debug`, `Clone` and `PartialEq` for a struct.

## Declaring and creating

```rust
#[derive(Debug)]
struct User {
    name: String,
    email: String,
    age: u32,
    active: bool,
}

fn new_user(name: String, email: String) -> User {
    User { name, email, age: 0, active: true }
}

let mut u = new_user("Ann".to_string(), "ann@example.com".to_string());
u.age = 31;
println!("{} <{}>, {} лет, активна: {}", u.name, u.email, u.age, u.active);
println!("{u:?}");
```

```output
Ann <ann@example.com>, 31 лет, активна: true
User { name: "Ann", email: "ann@example.com", age: 31, active: true }
```

All fields must be given when creating a struct. If a variable has the same name as a field, the short form works: `User { name, email, ... }` instead of `name: name`. Mutability applies to the whole variable: you can't make only one field mutable.

## Update syntax

To create a struct based on another, list the changed fields and add `..` with the source value:

```rust
#[derive(Debug, Clone)]
struct Config {
    host: String,
    port: u16,
    verbose: bool,
}

let base = Config { host: "localhost".into(), port: 8080, verbose: false };
let debug = Config { verbose: true, ..base.clone() };
let prod = Config { host: "example.com".into(), ..base };
println!("{debug:?}");
println!("{prod:?}");
```

```output
Config { host: "localhost", port: 8080, verbose: true }
Config { host: "example.com", port: 8080, verbose: false }
```

`..base` moves the remaining fields. If they include a `String`, `base` can no longer be used as a whole afterwards. That's why the first case uses `base.clone()`, while in the second `host` is given anew and only `Copy` fields are moved.

## Tuple structs and fieldless structs

```rust
struct Meters(f64);
struct Rgb(u8, u8, u8);
struct Marker;

let distance = Meters(42.5);
let red = Rgb(255, 0, 0);
let _m = Marker;
println!("{} {}", distance.0, red.0);
```

```output
42.5 255
```

A tuple struct names the type but not the fields. Its main use is the newtype: a `Meters(f64)` can't accidentally be passed where a `Seconds(f64)` is expected, even though both are `f64` inside. The lesson [Type-driven design](12-type-driven-design.en.md) covers this.

A struct without fields (`struct Marker;`) takes no memory. It is used as a type marker and for implementing traits that carry no data.

## String or &str in a field

A `&str` field requires a lifetime and ties the struct to the string's source. For data the struct holds itself, use `String`:

```rust,compile_fail,E0106
struct Article {
    title: &str,
    words: u32,
}
```

The compiler asks for a lifetime parameter. You can add one (`struct Article<'a> { title: &'a str, ... }`), but then an `Article` can't outlive the string it refers to. Structs with references suit short-lived views of data; the lesson [Lifetimes: the basics](../04-OWNERSHIP-SYSTEM/06-lifetimes-basics.en.md) covers this.

## Deriving traits

`#[derive(...)]` generates trait implementations from the fields:

- `Debug`: printing with `{:?}` and `{:#?}`;
- `Clone`: a copy through `.clone()`; `Copy`: implicit copying for structs of `Copy` fields;
- `PartialEq` and `Eq`: comparison with `==`, field by field;
- `PartialOrd` and `Ord`: ordering by fields in order (lexicographically);
- `Hash`: for use as a `HashMap` key;
- `Default`: a default value for every field.

More on standard traits is in the lesson Standard traits in the chapter [Generics and traits](../07-GENERICS-AND-TRAITS/README.en.md).

## Common mistakes

Printing a struct with `{:?}` without `#[derive(Debug)]`. The compiler says `User` doesn't implement `Debug` (E0277) and suggests adding the attribute.

Using the source struct after `..base` when the moved fields include a `String`. Error E0382 points to a partial move. Clone, or give such fields explicitly.

Making every field `pub` in a library. Then any code can create the struct in an invalid state. Keep fields private and add a constructor that validates the data.

## Exercises

1. Declare a `Rectangle` struct with `width` and `height` fields and print it with `{:#?}`.
2. Create three variants of `Config` for different environments with update syntax, calling `clone()` no more than once.
3. Declare `struct Celsius(f64)` and `struct Fahrenheit(f64)` and a conversion function. Try passing a `Celsius` where a `Fahrenheit` is expected.

## Sources

- [The Rust Programming Language, 5. Using Structs to Structure Related Data](https://doc.rust-lang.org/book/ch05-00-structs.html)
- [The Rust Reference: Structs](https://doc.rust-lang.org/reference/items/structs.html)
- [The Rust Reference: Struct expressions](https://doc.rust-lang.org/reference/expressions/struct-expr.html)
