---
id: custom-error-types
type: lesson
title: "Custom error types"
level: intermediate
status: review
prerequisites: [result-and-question-mark, enums]
edition: 2024
source_hash: "6ea261c5083e"
---

# Custom error types

`Result<Config, String>` works as long as the error only needs to be shown to a person. As soon as the calling code needs to decide what to do (retry the request, use a default, return 404 or 500 to the user), a string isn't enough. You need a type you can `match` on.

## What you will learn

- Describe a module's errors with an enum that carries data.
- Implement `Display` and `std::error::Error` for it.
- Handle different kinds of errors differently in the calling code.

## An error enum

```rust
use std::fmt;

#[derive(Debug, PartialEq)]
enum ConfigError {
    Missing(&'static str),
    InvalidPort { value: String },
    OutOfRange { field: &'static str, min: u32, max: u32, got: u32 },
}

impl fmt::Display for ConfigError {
    fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        match self {
            ConfigError::Missing(key) => write!(f, "не задан параметр {key}"),
            ConfigError::InvalidPort { value } => write!(f, "некорректный порт: {value:?}"),
            ConfigError::OutOfRange { field, min, max, got } => {
                write!(f, "{field} = {got}, допустимо {min}..={max}")
            }
        }
    }
}

impl std::error::Error for ConfigError {}

struct Config {
    port: u16,
    workers: u32,
}

fn parse(port: Option<&str>, workers: u32) -> Result<Config, ConfigError> {
    let raw = port.ok_or(ConfigError::Missing("port"))?;
    let port = raw
        .parse::<u16>()
        .map_err(|_| ConfigError::InvalidPort { value: raw.to_string() })?;
    if !(1..=64).contains(&workers) {
        return Err(ConfigError::OutOfRange { field: "workers", min: 1, max: 64, got: workers });
    }
    Ok(Config { port, workers })
}

for (p, w) in [(Some("8080"), 4), (None, 4), (Some("http"), 4), (Some("80"), 100)] {
    match parse(p, w) {
        Ok(c) => println!("ok: {}:{}", c.port, c.workers),
        Err(e) => println!("ошибка: {e}"),
    }
}
```

```output
ok: 8080:4
ошибка: не задан параметр port
ошибка: некорректный порт: "http"
ошибка: workers = 100, допустимо 1..=64
```

Each variant carries the data needed to understand the error. `Display` builds the message for a person, `Debug` (through `derive`) is for debugging. The empty implementation of `std::error::Error` makes the type compatible with the rest of the ecosystem: it can be put into a `Box<dyn Error>` and wrapped in other errors.

## Handling by kind

The calling code decides what to do with each kind of error:

```rust
#[derive(Debug)]
enum FetchError {
    NotFound,
    Timeout { after_ms: u64 },
    Server(u16),
}

fn fetch(path: &str) -> Result<String, FetchError> {
    match path {
        "/ok" => Ok("данные".into()),
        "/slow" => Err(FetchError::Timeout { after_ms: 3000 }),
        "/broken" => Err(FetchError::Server(503)),
        _ => Err(FetchError::NotFound),
    }
}

fn fetch_or_default(path: &str) -> Result<String, FetchError> {
    match fetch(path) {
        Err(FetchError::NotFound) => Ok(String::new()),
        Err(FetchError::Timeout { .. }) => fetch(path),
        other => other,
    }
}

println!("{:?}", fetch_or_default("/missing"));
println!("{:?}", fetch_or_default("/broken"));
```

```output
Ok("")
Err(Server(503))
```

A missing resource becomes an empty value, a timeout becomes a retry, and other errors are passed up. With a string error this code would have to compare message texts.

## Struct or enum

An enum fits when the calling code needs to tell kinds of errors apart. If the kind doesn't matter but the message needs details, a struct is enough: `struct ParseError { line: usize, message: String }`. The standard library takes a mixed approach: `std::io::Error` is a struct with a `kind()` method that returns the `ErrorKind` enum. That way the set of kinds can grow without breaking users' code.

## Common mistakes

Forgetting `Display` and trying to implement `Error`. The `Error` trait requires `Debug` and `Display`, and the compiler reports E0277.

Making a single `Other(String)` variant for everything. Six months later half of the errors end up in it, and the type is a string again. Add variants for cases the calling code handles differently.

Putting the text of an inner error into the `Display` message and also returning it from `source`. When the error chain is printed, the text appears twice. The next lesson shows how to link errors properly.

## Exercises

1. Describe the errors of parsing a date in `YYYY-MM-DD` format as an enum: bad format, month out of range, day out of range.
2. Implement `Display` and `Error` for it and write the parsing function.
3. Write a calling function that substitutes the last day of the month for an invalid day and passes other errors up.

## Sources

- [The Rust Programming Language, 9.2. Recoverable Errors with Result](https://doc.rust-lang.org/book/ch09-02-recoverable-errors-with-result.html)
- [`std::error::Error`](https://doc.rust-lang.org/std/error/trait.Error.html)
- [`std::fmt::Display`](https://doc.rust-lang.org/std/fmt/trait.Display.html)
- [`std::io::ErrorKind`](https://doc.rust-lang.org/std/io/enum.ErrorKind.html)
