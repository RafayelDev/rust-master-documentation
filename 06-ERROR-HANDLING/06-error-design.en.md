---
id: error-design
type: lesson
title: "Designing errors for libraries and applications"
level: advanced
status: review
prerequisites: [thiserror-and-anyhow]
edition: 2024
source_hash: "63301985663b"
---

# Designing errors for libraries and applications

An error type is part of the public API. It changes less often than functions, and every change breaks someone else's `match`. This lesson collects the decisions you have to make in design: how many error types to have, what to expose in them, how to keep compatibility, and where to turn errors into messages for a person.

## What you will learn

- Identify the boundaries where errors change type.
- Protect an error enum from breaking changes with `#[non_exhaustive]`.
- Hide implementation details behind an opaque error type.
- Separate the message for the user from the diagnostics for the developer.

## One type per module, not per function

An error type for every function is precise, but the calling code drowns in conversions. A single type for the whole crate is simpler, but it gains variants a given function never returns. A workable compromise is one type per module or per group of related operations: `config::Error`, `storage::Error`, `http::Error`.

The module boundary is where a lower-level error becomes a higher-level one. `storage` doesn't return the database driver's error to the outside: it wraps it in its own variant and keeps it as the `source`.

## #[non_exhaustive]

Adding a variant to a public enum is a breaking change: users' exhaustive `match` stops compiling. The `#[non_exhaustive]` attribute requires users to write a `_` arm in advance:

```rust
mod storage {
    #[derive(Debug)]
    #[non_exhaustive]
    pub enum Error {
        NotFound { key: String },
        Conflict,
    }
}

fn describe(e: &storage::Error) -> &'static str {
    match e {
        storage::Error::NotFound { .. } => "нет записи",
        storage::Error::Conflict => "конфликт версий",
        #[allow(unreachable_patterns)]
        _ => "другая ошибка хранилища",
    }
}

println!("{}", describe(&storage::Error::Conflict));
```

```output
конфликт версий
```

Inside its own crate the attribute changes nothing, which is why the `_` arm here is marked `allow`. In another crate leaving it out is error E0004. Now the author of `storage` can add a `Timeout` variant in a minor release.

## An opaque error

If users need only the kinds of errors and not the internals, publish a struct with a `kind()` method. That's how `std::io::Error` works:

```rust
use std::fmt;

#[derive(Debug, Clone, Copy, PartialEq, Eq)]
#[non_exhaustive]
pub enum ErrorKind {
    NotFound,
    InvalidInput,
}

#[derive(Debug)]
pub struct Error {
    kind: ErrorKind,
    detail: String,
}

impl Error {
    pub fn kind(&self) -> ErrorKind {
        self.kind
    }
}

impl fmt::Display for Error {
    fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        write!(f, "{}", self.detail)
    }
}

impl std::error::Error for Error {}

fn find_user(id: u32) -> Result<String, Error> {
    if id == 0 {
        return Err(Error { kind: ErrorKind::InvalidInput, detail: "id не может быть 0".into() });
    }
    Err(Error { kind: ErrorKind::NotFound, detail: format!("пользователь {id} не найден") })
}

let err = find_user(7).unwrap_err();
if err.kind() == ErrorKind::NotFound {
    println!("404: {err}");
}
```

```output
404: пользователь 7 не найден
```

The fields of `Error` are private, so the internal representation can change: add the original error, switch to a `Box` to make `Result` smaller. Users see only `kind()` and `Display`.

## Two audiences

An error has two readers. The program's user needs a short message with no internals and a hint about what to do. The developer needs the whole chain of causes and sometimes a `Backtrace`. Don't mix them: an HTTP server's response shouldn't contain the text of an SQL query, and the log shouldn't contain only “something went wrong”.

The typical boundary is the top-level handler. It logs the whole error (`{err:?}` or the `source` chain) and gives the user a message chosen by `kind()` or by variant.

## What not to do in a library

- Don't panic on bad input data. A panic is acceptable only when an invariant is broken that the caller can't break on their own.
- Don't print errors to `stderr` and don't call `process::exit`. Deciding what to show the user is the application's job.
- Don't return `anyhow::Error` or `Box<dyn Error>` from public functions if the user may need to tell errors apart.
- Don't make a variant holding an external crate's type public without need: `Db(sqlx::Error)` ties your version to the version of `sqlx`.

## Common mistakes

Listing every internal cause in the error type. A user of `config` shouldn't need to know that `toml` is used inside if there's nothing they can do about it.

Forgetting `#[non_exhaustive]` in the first version. Adding it later is itself a breaking change.

Making the error type large. `Result<T, E>` is at least as big as `E`, and a function returning a large error copies it on every return. Clippy warns about this with the `result_large_err` lint; the fix is a `Box` inside the error.

## Exercises

1. Take a library module from your project and write down which errors its callers handle differently. Compare that with the list of variants.
2. Turn an error enum into an opaque struct with `kind()` and check that the calling code compiles.
3. Write a top-level handler that prints one line to the user and writes the whole `source` chain to `stderr`.

## Sources

- [Rust API Guidelines: Interoperability (C-GOOD-ERR)](https://rust-lang.github.io/api-guidelines/interoperability.html#error-types-are-meaningful-and-well-behaved-c-good-err)
- [The Rust Reference: The non_exhaustive attribute](https://doc.rust-lang.org/reference/attributes/type_system.html#the-non_exhaustive-attribute)
- [`std::io::Error`](https://doc.rust-lang.org/std/io/struct.Error.html)
- [Clippy: result_large_err](https://rust-lang.github.io/rust-clippy/master/index.html#result_large_err)
