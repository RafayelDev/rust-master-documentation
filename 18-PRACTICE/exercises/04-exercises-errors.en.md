---
id: exercises-errors
type: exercise
title: "Exercises: error handling"
level: beginner
status: review
edition: 2024
source_hash: "7b7914f8552b"
---

# Exercises: error handling

Tasks for the chapter ["Error handling"](../../06-ERROR-HANDLING/README.en.md): `Result`, the `?` operator, custom error types, conversions between them. The goal of each task is for an error to reach a place where it can be handled meaningfully, losing nothing on the way.

## Tasks

### 1. Parsing a pair of numbers

```rust
fn parse_pair(s: &str) -> Result<(i32, i32), String> {
    todo!()
}
```

The string looks like `"12,-7"`. The function returns a pair of numbers or an error message that shows what went wrong: no comma, or the left or right number failed to parse.

Done when: the function has no `unwrap` or `expect`, and `parse_pair("12;7")` and `parse_pair("12,x")` give different, clear messages.

### 2. A custom error type

Replace `String` in task 1 with an enum:

```rust
#[derive(Debug)]
enum PairError {
    MissingComma,
    BadNumber { part: &'static str, source: std::num::ParseIntError },
}
```

Implement `Display` and `std::error::Error` (with the `source` method) for it.

Done when: calling code can `match` on the kind of error, and `println!("{err}")` prints clear text, for example `правое число: invalid digit found in string`.

### 3. A sum from a file

Write `fn sum_file(path: &str) -> Result<i64, Box<dyn std::error::Error>>` that reads a file with a number on each line and returns the sum. Skip empty lines.

Done when: a missing file gives an error with the OS's reason, the line `abc` gives the line number, and the function itself is a chain of calls with `?`, without a `match` at every step.

### 4. An application error through From

There are two lower-level functions: one returns `std::io::Error`, the other `PairError` from task 2. Describe an `enum AppError` with a variant for each and implement `From` for both so that `?` works for both in a function returning `Result<_, AppError>`.

Done when: the code has no `map_err` at all, and a `match` on `AppError` in `main` prints different messages for different causes.

### 5. Errors in an iterator

For the strings `["1", "2", "x", "4"]` get:

- `Result<Vec<i32>, ParseIntError>`: the whole list or the first error;
- a `Vec<i32>` of only the numbers that parsed;
- the number of lines that failed.

Done when: the first is a single `collect()`, the second uses `filter_map` or `flatten`, and you can explain why `collect` into a `Result` stops at the first error.

## Sources

- [The Rust Programming Language, chapter 9](https://doc.rust-lang.org/book/ch09-00-error-handling.html)
- [`std::error::Error` documentation](https://doc.rust-lang.org/std/error/trait.Error.html)
- [Rust by Example: Error handling](https://doc.rust-lang.org/rust-by-example/error.html)
