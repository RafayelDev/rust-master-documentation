---
id: option
type: lesson
title: "Option instead of null"
level: beginner
status: review
prerequisites: [enums]
edition: 2024
source_hash: "d579261ea59d"
---

# Option instead of null

Rust has no `null`. If a value may be absent, the type says so explicitly: `Option<T>`. It is an ordinary enum from the standard library with two variants, `Some(T)` and `None`. Until the value is extracted from the `Option`, it can't be used as a `T`, and a null dereference becomes a compile error.

## What you will learn

- Return an `Option` from functions and take it apart with `match` and `if let`.
- Use `map`, `and_then`, `unwrap_or`, `ok_or` and the `?` operator.
- Choose between `unwrap`, `expect` and handling `None`.

## Option in the standard library

Many methods return an `Option` when there may be no result:

```rust
let v = vec![10, 20, 30];
println!("{:?} {:?}", v.first(), v.get(10));
println!("{:?}", "hello".find('l'));
println!("{:?}", "42".parse::<i32>().ok());
```

```output
Some(10) None
Some(2)
Some(42)
```

The definition of the type itself is as simple as it gets:

```rust
enum MyOption<T> {
    Some(T),
    None,
}
let x: MyOption<i32> = MyOption::Some(1);
if let MyOption::Some(n) = x {
    println!("{n}");
}
```

```output
1
```

`Option`, `Some` and `None` are imported automatically, so they are written without a prefix.

## Extracting the value

```rust
fn find_user(id: u32) -> Option<&'static str> {
    match id {
        1 => Some("ann"),
        2 => Some("bob"),
        _ => None,
    }
}

match find_user(1) {
    Some(name) => println!("найден {name}"),
    None => println!("нет такого"),
}

if let Some(name) = find_user(3) {
    println!("найден {name}");
} else {
    println!("3: нет такого");
}

let name = find_user(2).unwrap_or("guest");
println!("{name}");
```

```output
найден ann
3: нет такого
bob
```

`if let` is handy when only the `Some` variant matters. `unwrap_or(value)` substitutes a default; `unwrap_or_else(|| ...)` computes it only when needed; `unwrap_or_default()` takes `Default::default()`.

## Combinators

`Option` methods let you transform the value without taking it apart by hand:

```rust
fn parse_port(s: Option<&str>) -> u16 {
    s.map(str::trim)
        .and_then(|t| t.parse::<u16>().ok())
        .filter(|&p| p != 0)
        .unwrap_or(8080)
}

println!("{}", parse_port(Some(" 3000 ")));
println!("{}", parse_port(Some("abc")));
println!("{}", parse_port(Some("0")));
println!("{}", parse_port(None));
```

```output
3000
8080
8080
8080
```

- `map(f)` applies `f` to the value inside `Some`; `None` stays `None`.
- `and_then(f)` does the same, but `f` itself returns an `Option`; this way the chain doesn't become `Option<Option<T>>`.
- `filter(p)` turns `Some` into `None` if the condition fails.
- `ok_or(err)` turns an `Option` into a `Result` so the reason for the failure can be passed on.

## The ? operator

In a function that itself returns an `Option`, the `?` operator extracts the value from `Some` or returns `None` right away:

```rust
struct Order {
    customer: Option<String>,
}

fn customer_initial(order: Option<&Order>) -> Option<char> {
    let name = order?.customer.as_ref()?;
    name.chars().next()
}

let o = Order { customer: Some("Zoe".into()) };
println!("{:?}", customer_initial(Some(&o)));
println!("{:?}", customer_initial(None));
```

```output
Some('Z')
None
```

`as_ref()` turns `&Option<String>` into `Option<&String>` so the string isn't moved out of the order.

## unwrap and expect

`unwrap()` extracts the value or panics on `None`. `expect("message")` does the same with a clear message. They fit tests, examples and places where `None` means a bug in the program itself rather than in the input. In the latter case `expect` with an explanation of why the value must be there beats `unwrap`: on a panic the message shows which assumption was broken.

## Common mistakes

Writing `if opt.is_some() { let v = opt.unwrap(); ... }`. That's two checks instead of one plus a needless `unwrap`. Write `if let Some(v) = opt`.

Passing an `Option<String>` by value where it only needs to be read, and losing the original. Use `opt.as_deref()` to get an `Option<&str>`.

Using sentinel values instead of `Option`: `-1` for not found, an empty string for no name. The compiler can't tell such values from real ones.

## Exercises

1. Write `fn last_char(s: &str) -> Option<char>` and apply `map(|c| c.to_ascii_uppercase())` to it.
2. Rewrite a function with nested `match` over two `Option` values using the `?` operator.
3. Given a `Vec<Option<i32>>`, compute the sum of the values, skipping `None`, with `iter().flatten()`.

## Sources

- [The Rust Programming Language, 6.1. Defining an Enum: The Option Enum](https://doc.rust-lang.org/book/ch06-01-defining-an-enum.html#the-option-enum-and-its-advantages-over-null-values)
- [`std::option`](https://doc.rust-lang.org/std/option/index.html)
