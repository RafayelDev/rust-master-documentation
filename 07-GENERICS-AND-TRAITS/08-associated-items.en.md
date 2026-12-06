---
id: associated-items
type: lesson
title: "Associated types and constants"
level: intermediate
status: review
prerequisites: [traits, trait-bounds]
edition: 2024
source_hash: "e5c513c69ec1"
---

# Associated types and constants

`Iterator` declares `type Item`, and each implementation picks it once: for `Chars` it's `char`, for `Lines` it's `&str`. That's an associated type. Alongside it, a trait can declare associated constants and functions without `self`. Together they're called associated items.

## What you will learn

- Declare an associated type and tell it apart from a trait's generic parameter.
- Bound an associated type in signatures: `I: Iterator<Item = u32>`.
- Declare an associated constant and use it in generic code.

## An associated type

```rust
trait Parser {
    type Output;
    fn parse(&self, input: &str) -> Option<Self::Output>;
}

struct IntParser;
struct ListParser;

impl Parser for IntParser {
    type Output = i64;
    fn parse(&self, input: &str) -> Option<i64> {
        input.trim().parse().ok()
    }
}

impl Parser for ListParser {
    type Output = Vec<String>;
    fn parse(&self, input: &str) -> Option<Vec<String>> {
        Some(input.split(',').map(|s| s.trim().to_string()).collect())
    }
}

fn parse_all<P: Parser>(p: &P, lines: &[&str]) -> Vec<P::Output> {
    lines.iter().filter_map(|l| p.parse(l)).collect()
}

println!("{:?}", parse_all(&IntParser, &["1", "x", " 42 "]));
println!("{:?}", parse_all(&ListParser, &["a, b", "c"]));
```

```output
[1, 42]
[["a", "b"], ["c"]]
```

`P::Output` in the signature of `parse_all` means "whatever type the implementation chose for `P`". The caller doesn't have to specify it: it's determined by the parser type.

## Associated type or trait parameter

Compare with `trait Parser<Output>`. Then one type could implement `Parser<i64>` and `Parser<String>` at once, and every call would need to say which one is meant. The rule of thumb:

- each implementing type has exactly one suitable output type → an associated type (`Iterator::Item`, `Deref::Target`);
- a type may implement the trait for several arguments → a parameter (`From<T>`, `Add<Rhs>`).

`Add<Rhs>` combines both: `Rhs` is a parameter (you can add different types), `Output` is an associated type (for each `Rhs` there is one result).

## Bounds on an associated type

```rust
fn total<I>(items: I) -> u64
where
    I: IntoIterator<Item = u32>,
{
    items.into_iter().map(u64::from).sum()
}

fn longest<I>(items: I) -> usize
where
    I: Iterator,
    I::Item: AsRef<str>,
{
    items.map(|s| s.as_ref().chars().count()).max().unwrap_or(0)
}

println!("{}", total(vec![u32::MAX, 1]));
println!("{}", longest(["кот", "собака"].into_iter()));
```

```output
4294967296
6
```

`Item = u32` requires the exact type. `I::Item: AsRef<str>` requires only that the type implements the trait: `&str`, `String` and others will do.

## Associated constants

```rust
trait Unit {
    const SYMBOL: &'static str;
    const PER_BASE: f64;

    fn format(value_in_base: f64) -> String {
        format!("{:.2} {}", value_in_base / Self::PER_BASE, Self::SYMBOL)
    }
}

struct Km;
struct Mile;

impl Unit for Km {
    const SYMBOL: &'static str = "км";
    const PER_BASE: f64 = 1000.0;
}

impl Unit for Mile {
    const SYMBOL: &'static str = "mi";
    const PER_BASE: f64 = 1609.344;
}

let meters = 42_195.0;
println!("{}", Km::format(meters));
println!("{}", Mile::format(meters));
println!("{}", u8::MAX);
```

```output
42.20 км
26.22 mi
255
```

`Km` and `Mile` are types without data; all the information is in the constants. `u8::MAX` is also an associated constant, only declared directly in `impl u8`, without a trait. The `format` function doesn't take `self`, so it's called through the type: `Km::format(...)`.

## Common mistakes

Making a trait generic where an associated type is needed. The sign is having to write `Parser<i64>` at every use site even though the type has one implementation.

Writing `I::Item` without an `I: Iterator` bound. The compiler doesn't know where to find `Item` and reports E0220.

Trying to use a trait's associated constant as an array length in generic code: `[u8; T::LEN]`. That doesn't work on stable yet; see the lesson [Const generics](10-const-generics.en.md).

## Exercises

1. Add a `BoolParser` with `Output = bool` that understands `да` and `нет`.
2. Add a `NAME` constant to `Parser` and print it in `parse_all` on a parse failure.
3. Write `fn sum_lengths<I>(items: I) -> usize` that accepts an iterator over anything implementing `AsRef<[u8]>`.

## Sources

- [The Rust Programming Language, 20.2. Associated Types](https://doc.rust-lang.org/book/ch20-02-advanced-traits.html#associated-types)
- [The Rust Reference: Associated items](https://doc.rust-lang.org/reference/items/associated-items.html)
- [Rust by Example: Associated types](https://doc.rust-lang.org/rust-by-example/generics/assoc_items/types.html)
