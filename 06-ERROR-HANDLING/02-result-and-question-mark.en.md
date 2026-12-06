---
id: result-and-question-mark
type: lesson
title: "Result and the ? operator"
level: beginner
status: review
prerequisites: [panic]
edition: 2024
source_hash: "bb0c7be0ce4c"
---

# Result and the ? operator

A function that can fail returns `Result<T, E>`: either `Ok(value)` or `Err(error)`. The calling code can't take the value without deciding what to do with the error. The `?` operator makes the most common choice, passing the error on, in a single character.

## What you will learn

- Return a `Result` and handle it with `match`, `if let` and methods.
- Propagate errors upward with the `?` operator.
- Return a `Result` from `main`.
- Convert errors with `map_err` and `ok_or`.

## Result

```rust
use std::num::ParseIntError;

fn parse_pair(s: &str) -> Result<(i32, i32), ParseIntError> {
    let (a, b) = s.split_once(',').unwrap_or((s, "0"));
    let x = match a.trim().parse::<i32>() {
        Ok(v) => v,
        Err(e) => return Err(e),
    };
    let y = match b.trim().parse::<i32>() {
        Ok(v) => v,
        Err(e) => return Err(e),
    };
    Ok((x, y))
}

println!("{:?}", parse_pair("3, 4"));
println!("{:?}", parse_pair("3, x"));
```

```output
Ok((3, 4))
Err(ParseIntError { kind: InvalidDigit })
```

`Result` is an enum with two variants, like `Option`, except that failure carries a value, a description of the error. If the result of a function returning `Result` is ignored, the compiler warns `unused_must_use`.

## The ? operator

The construct `match ... Err(e) => return Err(e)` repeats so often that there is an operator for it:

```rust
use std::num::ParseIntError;

fn parse_pair(s: &str) -> Result<(i32, i32), ParseIntError> {
    let (a, b) = s.split_once(',').unwrap_or((s, "0"));
    let x = a.trim().parse::<i32>()?;
    let y = b.trim().parse::<i32>()?;
    Ok((x, y))
}

fn sum_pairs(lines: &[&str]) -> Result<i32, ParseIntError> {
    let mut total = 0;
    for line in lines {
        let (x, y) = parse_pair(line)?;
        total += x + y;
    }
    Ok(total)
}

println!("{:?}", sum_pairs(&["1,2", "3,4"]));
println!("{:?}", sum_pairs(&["1,2", "oops"]));
```

```output
Ok(10)
Err(ParseIntError { kind: InvalidDigit })
```

`expression?` extracts the value from `Ok`, and on `Err` immediately returns the error from the current function. If the function's error type is different, `?` tries to convert it through `From`; the lesson [The Error trait and error conversion](04-error-trait-and-conversion.en.md) covers this.

`?` works only in functions that themselves return a `Result` (or an `Option`, for `Option`). In a function returning `()` the compiler reports E0277.

## Result methods

```rust
let good: Result<i32, String> = Ok(5);
let bad: Result<i32, String> = Err("нет данных".into());

println!("{:?} {:?}", good.as_ref().map(|v| v * 2), bad.as_ref().map(|v| v * 2));
println!("{} {}", good.clone().unwrap_or(0), bad.clone().unwrap_or(0));
println!("{:?}", bad.as_ref().map_err(|e| e.chars().count()));
println!("{:?}", good.as_ref().ok());
println!("{}", bad.is_err());

let port: Result<u16, String> = "70000".parse::<u16>().map_err(|e| format!("порт: {e}"));
println!("{port:?}");
let first: Result<char, &str> = "".chars().next().ok_or("пустая строка");
println!("{first:?}");
```

```output
Ok(10) Err("нет данных")
5 0
Err(10)
Some(5)
true
Err("порт: number too large to fit in target type")
Err("пустая строка")
```

- `map` and `map_err` transform the success value or the error.
- `and_then` continues the chain with an operation that can also fail.
- `unwrap_or`, `unwrap_or_else` and `unwrap_or_default` substitute a value on error.
- `ok()` turns a `Result` into an `Option`, discarding the error; `ok_or` on `Option` does the reverse.

## Result in main

`main` can return a `Result`. If it returns `Err`, the program prints the error with `Debug` and exits with a non-zero code:

```rust
use std::fs;

fn main() -> Result<(), Box<dyn std::error::Error>> {
    let text = fs::read_to_string("Cargo.toml").unwrap_or_default();
    let lines = text.lines().count();
    let limit: usize = "100".parse()?;
    println!("{}", lines <= limit);
    Ok(())
}
```

```output
true
```

`Box<dyn std::error::Error>` accepts an error of any type, so `?` in such a `main` works with errors from different functions. For applications this is a convenient starting point; the lesson [thiserror and anyhow](05-thiserror-and-anyhow.en.md) shows how to do better.

## Common mistakes

Using `?` in a function that returns `()`:

```rust,compile_fail,E0277
fn load() {
    let n: i32 = "5".parse()?;
    println!("{n}");
}
```

Change the result type to `Result<(), ...>`, or handle the error on the spot.

Losing the error's context. `ParseIntError { kind: InvalidDigit }` doesn't say which file or which line. Add context with `map_err` or your own error type.

Turning every error into a `String`. It is convenient at first, but the calling code can then tell file not found from permission denied only by comparing strings. For libraries, define your own error type (lesson [Custom error types](03-custom-error-types.en.md)).

## Exercises

1. Write `fn read_number(path: &str) -> Result<i64, String>` that reads a file and parses its contents as a number. Use `?` and `map_err`.
2. Rewrite `sum_pairs` with iterators and `collect::<Result<Vec<_>, _>>()`.
3. Write a `main` that returns a `Result` and check the program's exit code on error (`echo $?` or `$LASTEXITCODE`).

## Sources

- [The Rust Programming Language, 9.2. Recoverable Errors with Result](https://doc.rust-lang.org/book/ch09-02-recoverable-errors-with-result.html)
- [`std::result`](https://doc.rust-lang.org/std/result/index.html)
- [The Rust Reference: The question mark operator](https://doc.rust-lang.org/reference/expressions/operator-expr.html#the-question-mark-operator)
