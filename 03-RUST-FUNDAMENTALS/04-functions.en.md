---
id: functions
type: lesson
title: "Functions"
level: beginner
status: review
prerequisites: [scalar-types]
edition: 2024
source_hash: "d160b8ed1729"
---

# Functions

A function in Rust is declared with `fn`, every parameter must have a type, and the result type is written after an arrow. The compiler won't infer parameter and result types from the function body: the signature is a contract, and it shows what the function takes and gives back without reading the body.

## What you will learn

- Declare functions with parameters and a return value.
- Return a value with the last expression, or early with `return`.
- Explain why a semicolon after the last expression changes the result type.

## Declaring and calling

```rust
fn area(width: f64, height: f64) -> f64 {
    width * height
}

fn print_area(name: &str, w: f64, h: f64) {
    println!("{name}: {:.1}", area(w, h));
}

print_area("кухня", 3.2, 4.0);
print_area("коридор", 1.5, 6.0);
```

```output
кухня: 12.8
коридор: 9.0
```

Function and variable names are written in snake_case. Declaration order in the file doesn't matter: `print_area` may come before `area`.

`print_area` has no arrow, so it returns `()`. Writing `-> ()` is allowed, but not customary.

## Returning a value

A function body is a block, and the value of a block is its last expression without a semicolon. That's why `area` has no `return`: the result of `width * height` is the function's value.

`return` is for exiting early:

```rust
fn first_negative(values: &[i32]) -> Option<usize> {
    for (i, &v) in values.iter().enumerate() {
        if v < 0 {
            return Some(i);
        }
    }
    None
}

println!("{:?}", first_negative(&[3, 8, -1, 4]));
println!("{:?}", first_negative(&[1, 2]));
```

```output
Some(2)
None
```

The accepted style: `return` only for early exits, and the normal result as the last line without a semicolon.

## A semicolon changes the type

If you put a semicolon after the last expression, it turns into a statement, and the block returns `()`:

```rust,compile_fail,E0308
fn square(x: i32) -> i32 {
    x * x;
}
```

The compiler reports `mismatched types: expected i32, found ()` and suggests directly: `remove this semicolon to return this value`. The difference between expressions and statements is covered in the next lesson, [Expressions and statements](05-expressions-and-statements.en.md).

## Parameters: value or reference

A parameter of type `String` or `Vec<T>` takes ownership of the value: after the call the caller can no longer use the variable. If the function only needs to read, take a reference: `&str` instead of `String`, `&[T]` instead of `Vec<T>`. If it needs to change the value, take `&mut`. The lessons [Ownership rules](../04-OWNERSHIP-SYSTEM/02-ownership-rules.en.md) and [References and borrowing](../04-OWNERSHIP-SYSTEM/04-references-and-borrowing.en.md) explain this in detail.

Numbers, `bool` and `char` are copied when passed, so for them it makes no difference, and they are passed by value.

## What Rust doesn't have

There is no function overloading by parameter types: two functions with the same name in one scope won't compile. Use different names instead (`from_str`, `from_bytes`) or generic functions with traits.

There are no default parameters and no named arguments. Functions with many optional parameters take a struct implementing `Default`, or use the builder pattern described in the lesson API design in chapter 15.

## Common mistakes

An extra semicolon at the end of a function is the E0308 error from the example above. If the compiler says it got `()`, check the last line.

A missing parameter type: `fn double(x) -> i32` is a syntax error. Parameter types are always required, even when they seem obvious.

Returning a reference to a local variable: `fn make() -> &str { let s = String::from("x"); &s }`. Such a reference would point to a dropped value. Return a `String`.

## Exercises

1. Write `fn celsius_to_fahrenheit(c: f64) -> f64` and check it on 0, 100 and −40.
2. Write a function that takes `&[i32]` and returns a tuple of the sum and the average. What should it do with an empty slice?
3. Remove the result type `-> f64` from `area` in the example. Which error does the compiler report?

## Sources

- [The Rust Programming Language, 3.3. Functions](https://doc.rust-lang.org/book/ch03-03-how-functions-work.html)
- [The Rust Reference: Functions](https://doc.rust-lang.org/reference/items/functions.html)
