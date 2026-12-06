---
id: error-trait-and-conversion
type: lesson
title: "The Error trait and error conversion"
level: intermediate
status: review
prerequisites: [custom-error-types]
edition: 2024
source_hash: "0f52e54aa01f"
---

# The Error trait and error conversion

A config loading function reads a file (error `io::Error`) and parses a number (error `ParseIntError`). For `?` to work in it, both errors have to turn into one type. The mechanism for this is the `From` trait, and the `Error` trait with its `source` method lets you keep the original cause and print the whole chain.

## What you will learn

- Implement `From` for your error type so `?` converts errors by itself.
- Keep the original error and return it from `source`.
- Print the chain of causes.
- Use `Box<dyn Error>` and understand its limits.

## From and the ? operator

```rust
use std::fmt;
use std::num::ParseIntError;

#[derive(Debug)]
enum LoadError {
    Io(std::io::Error),
    Parse(ParseIntError),
}

impl fmt::Display for LoadError {
    fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        match self {
            LoadError::Io(_) => write!(f, "не удалось прочитать файл"),
            LoadError::Parse(_) => write!(f, "в файле не число"),
        }
    }
}

impl std::error::Error for LoadError {
    fn source(&self) -> Option<&(dyn std::error::Error + 'static)> {
        match self {
            LoadError::Io(e) => Some(e),
            LoadError::Parse(e) => Some(e),
        }
    }
}

impl From<std::io::Error> for LoadError {
    fn from(e: std::io::Error) -> Self {
        LoadError::Io(e)
    }
}

impl From<ParseIntError> for LoadError {
    fn from(e: ParseIntError) -> Self {
        LoadError::Parse(e)
    }
}

fn load_limit(path: &str) -> Result<u32, LoadError> {
    let text = std::fs::read_to_string(path)?;
    let n = text.trim().parse::<u32>()?;
    Ok(n)
}

fn report(e: &dyn std::error::Error) {
    print!("ошибка: {e}");
    let mut cause = e.source();
    while let Some(c) = cause {
        print!(" <- {c}");
        cause = c.source();
    }
    println!();
}

std::fs::write("limit.txt", "12a").unwrap();
match load_limit("limit.txt") {
    Ok(n) => println!("{n}"),
    Err(e) => report(&e),
}
std::fs::remove_file("limit.txt").unwrap();
```

```output
ошибка: в файле не число <- invalid digit found in string
```

`?` calls `From::from` on the error if its type differs from the function's error type. That's why `load_limit` has no `map_err` at all. The `source` method returns the cause, and `report` walks the chain to the end.

Note that `Display` for `LoadError` doesn't include the cause's text. The message of each level describes only that level, and whoever prints assembles the chain. Otherwise the same phrase appears in the output twice.

## Context

`From` loses information: an `io::Error` doesn't show which file failed to open. If you need context, add it explicitly rather than through `From`:

```rust
#[derive(Debug)]
struct ReadError {
    path: String,
    source: std::io::Error,
}

impl std::fmt::Display for ReadError {
    fn fmt(&self, f: &mut std::fmt::Formatter<'_>) -> std::fmt::Result {
        write!(f, "не удалось прочитать {}", self.path)
    }
}

impl std::error::Error for ReadError {
    fn source(&self) -> Option<&(dyn std::error::Error + 'static)> {
        Some(&self.source)
    }
}

fn read(path: &str) -> Result<String, ReadError> {
    std::fs::read_to_string(path).map_err(|source| ReadError { path: path.to_string(), source })
}

let err = read("no-such-file.txt").unwrap_err();
println!("{err}");
println!("{:?}", err.source.kind());
```

```output
не удалось прочитать no-such-file.txt
NotFound
```

## Box<dyn Error>

When you don't need to tell errors apart, you can return `Box<dyn std::error::Error>`. The standard library has `From` for it from any type implementing `Error`, and from `&str` and `String`. So `?` works with any errors at once:

```rust
use std::error::Error;

fn run() -> Result<u32, Box<dyn Error>> {
    let a: u32 = "40".parse()?;
    if a > 100 {
        return Err("слишком много".into());
    }
    let b: u32 = "2".parse()?;
    Ok(a + b)
}

println!("{:?}", run().map_err(|e| e.to_string()));
```

```output
Ok(42)
```

The price is that the calling code sees only the message. You can check for a specific type with `e.downcast_ref::<ParseIntError>()`, but that's already a sign you need your own error type. `Box<dyn Error>` is good in `main`, in tests and in small programs. If the error crosses threads, write `Box<dyn Error + Send + Sync>`.

## Common mistakes

Implementing `From` for `String` in a library's error type so that `?` accepts strings. That brings string errors back through the back door.

Implementing `From<io::Error>` and then being unable to say which I/O operation failed. If a function has several file operations, add context with `map_err`.

Returning from `source` an error already printed in `Display`. Pick one: either include the cause's text in the message, or expose it through `source`.

## Exercises

1. Add an `Empty` variant to `LoadError` for an empty file and check for it in `load_limit`.
2. Rewrite `load_limit` so that a read error contains the file path.
3. Write a function that takes a `&dyn Error` and returns the depth of its chain of causes.

## Sources

- [The Rust Programming Language, 9.2. Propagating Errors](https://doc.rust-lang.org/book/ch09-02-recoverable-errors-with-result.html#propagating-errors)
- [`std::error::Error::source`](https://doc.rust-lang.org/std/error/trait.Error.html#method.source)
- [`std::convert::From`](https://doc.rust-lang.org/std/convert/trait.From.html)
- [Rust by Example: Boxing errors](https://doc.rust-lang.org/rust-by-example/error/multiple_error_types/boxing_errors.html)
