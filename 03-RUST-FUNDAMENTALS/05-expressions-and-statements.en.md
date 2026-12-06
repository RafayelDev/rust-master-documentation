---
id: expressions-and-statements
type: lesson
title: "Expressions and statements"
level: beginner
status: review
prerequisites: [functions]
edition: 2024
source_hash: "6f22deafb246"
---

# Expressions and statements

In Rust almost everything is an expression: a block, `if`, `match`, `loop`. Every expression has a value and a type. So instead of a ternary operator you write `if`, and instead of a temporary mutable variable, a block that computes the value.

## What you will learn

- Tell expressions apart from statements.
- Use a block, `if` and `match` as values.
- Understand where the `()` type in compiler messages comes from.

## Two kinds of statements

A statement performs an action and returns no value. Rust essentially has two kinds:

- a `let` statement: `let x = 5;`;
- an expression with a semicolon: `x += 1;`, `println!("...");`. The semicolon discards the expression's value.

Declarations of functions, structs and other items can also appear inside a block, but they have no value.

Since `let` is a statement, it can't be used as a value. `let a = (let b = 1);` doesn't compile, and Rust has no chained assignment `a = b = 1` either.

## A block as an expression

A block `{ ... }` evaluates to the value of its last expression:

```rust
let raw = "  8080 ";
let port: u16 = {
    let trimmed = raw.trim();
    trimmed.parse().unwrap_or(80)
};
println!("{port}");
```

```output
8080
```

The variable `trimmed` exists only inside the block. Outside there is one ready value, `port`, and it doesn't need `mut`.

## if as an expression

```rust
let temperature = -3;
let state = if temperature < 0 { "лёд" } else if temperature < 100 { "вода" } else { "пар" };
println!("{state}");
```

```output
лёд
```

All branches must have the same type. An `if` without `else` has type `()`, so it can't be assigned to a variable when a value is needed.

## match as an expression

```rust
let code = 404;
let text = match code {
    200 => "OK",
    301 | 302 => "Redirect",
    400..=499 => "Client error",
    _ => "Other",
};
println!("{code}: {text}");
```

```output
404: Client error
```

`match` checks that every possible value is handled. Without the last `_` arm the code won't compile: an integer can take values that aren't covered. `match` is covered in detail in the lesson Pattern matching: match, if let, let else in the chapter [Data structures](../05-DATA-STRUCTURES/README.en.md).

## The () type and the ! type

The value `()` comes from a block that ends with a statement, from assignment and from a function without a return value. When the compiler says `expected i32, found ()`, there is almost always an extra semicolon or an `if` without `else` somewhere.

The expressions `return`, `break`, `continue` and `panic!()` have the special type `!` (never): they produce no value because control never comes back to that point. Such an expression is compatible with any type, so it can be placed in a `match` arm:

```rust
fn parse_flag(s: &str) -> bool {
    match s {
        "yes" | "true" => true,
        "no" | "false" => false,
        other => panic!("неизвестное значение: {other}"),
    }
}
println!("{}", parse_flag("yes"));
```

```output
true
```

## Common mistakes

`if` branches of different types:

```rust,compile_fail,E0308
let n = 5;
let label = if n > 0 { "positive" } else { n };
```

One branch returns `&str`, the other `i32`. Bring them to one type, for example `n.to_string()` and `String::from("positive")`.

Expecting a value from an `if` without `else`. Such an `if` has type `()`. Add an `else`, or use `Option`: `let x = if cond { Some(v) } else { None };`.

Putting a semicolon after a block whose value you need: `let port = { ... };` is correct, the semicolon there ends the `let`. But a semicolon inside the block after the last expression turns the block's value into `()`.

## Exercises

1. Rewrite code with a mutable variable without `mut`, using `if` as an expression: `let mut sign = "+"; if x < 0 { sign = "-"; }`.
2. Write a `match` that returns the number of days for a month number (ignoring leap years), and check that without the `_` arm the code doesn't compile.
3. Compute the sum of the squares of 1 to 10 in a block so that only the final variable is visible outside it.

## Sources

- [The Rust Programming Language, 3.3. Functions: Statements and Expressions](https://doc.rust-lang.org/book/ch03-03-how-functions-work.html#statements-and-expressions)
- [The Rust Reference: Statements and expressions](https://doc.rust-lang.org/reference/statements-and-expressions.html)
- [The Rust Reference: Never type](https://doc.rust-lang.org/reference/types/never.html)
