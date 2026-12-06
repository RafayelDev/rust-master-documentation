---
id: thiserror-and-anyhow
type: lesson
title: "thiserror and anyhow"
level: intermediate
status: review
prerequisites: [error-trait-and-conversion]
edition: 2024
source_hash: "cf60dbb891b8"
---

# thiserror and anyhow

In the previous lesson an error type with two variants took about forty lines: `Display`, `Error::source`, two `From` impls. The `thiserror` crate generates this code from attributes. The `anyhow` crate solves a different problem: it gives an application a single error type to which you can add context at each level.

## What you will learn

- Describe a library's error type with `thiserror`.
- Add context to application errors with `anyhow::Context`.
- Choose between them: `thiserror` for code whose errors the caller inspects, `anyhow` for code that only reports them.

## Adding the crates

```toml
[dependencies]
thiserror = "2"
anyhow = "1"
```

Both crates are maintained by the same author, they don't depend on each other, and they are often used together: the project's libraries on `thiserror`, the binary crate on `anyhow`.

## thiserror

<!-- editorial: ignore-reason the example uses the external thiserror crate; the check compiles blocks without dependencies -->
```rust,ignore
use std::num::ParseIntError;
use thiserror::Error;

#[derive(Debug, Error)]
pub enum LoadError {
    #[error("не удалось прочитать {path}")]
    Io {
        path: String,
        #[source]
        source: std::io::Error,
    },
    #[error("в файле не число")]
    Parse(#[from] ParseIntError),
    #[error("лимит {0} больше допустимого {max}", max = 1000)]
    TooLarge(u32),
}

pub fn load_limit(path: &str) -> Result<u32, LoadError> {
    let text = std::fs::read_to_string(path)
        .map_err(|source| LoadError::Io { path: path.to_string(), source })?;
    let n: u32 = text.trim().parse()?;
    if n > 1000 {
        return Err(LoadError::TooLarge(n));
    }
    Ok(n)
}
```

What `derive(Error)` generates:

- `#[error("...")]` becomes the `Display` implementation. The string can refer to fields by name (`{path}`) or by index (`{0}`).
- `#[source]` marks the field that `Error::source` returns. A field named `source` is marked automatically.
- `#[from]` additionally generates `From<ParseIntError> for LoadError`, so `?` in `load_limit` works without `map_err`.
- `#[error(transparent)]` forwards `Display` and `source` to the inner error. This is handy for a wrapper variant that adds no message of its own.

The result is an ordinary type: the public API shows no trace of `thiserror`, and the calling code matches on variants as before.

## anyhow

<!-- editorial: ignore-reason the example uses the external anyhow crate; the check compiles blocks without dependencies -->
```rust,ignore
use anyhow::{bail, Context, Result};

struct Config {
    port: u16,
}

fn load_config(path: &str) -> Result<Config> {
    let text = std::fs::read_to_string(path)
        .with_context(|| format!("не удалось прочитать {path}"))?;
    let port = text
        .trim()
        .parse::<u16>()
        .context("порт должен быть числом от 0 до 65535")?;
    if port < 1024 {
        bail!("порт {port} зарезервирован");
    }
    Ok(Config { port })
}

fn main() -> Result<()> {
    let config = load_config("server.conf").context("запуск сервера")?;
    println!("порт {}", config.port);
    Ok(())
}
```

- `anyhow::Result<T>` is `Result<T, anyhow::Error>`. Any error that implements `std::error::Error + Send + Sync + 'static` converts into `anyhow::Error`.
- `.context(...)` and `.with_context(|| ...)` wrap the error in a new message, and the original becomes its cause. The second form builds the string only on error.
- `bail!(...)` is `return Err(anyhow!(...))`.
- When `main` returns `Err`, `anyhow` prints the top-level message followed by the list of causes under a `Caused by:` heading. If `server.conf` is missing, the first line is the startup message, followed by the read failure for `server.conf` and the OS error text.

`Context` also works for `Option`: `map.get(key).context("нет ключа")?` turns `None` into an error with a message.

If the caller still needs to know the error's type, there is `err.downcast_ref::<std::io::Error>()`. But if such checks show up in several places, that code needs its own error type.

## What to choose

| Situation | Tool |
|---|---|
| A library published on crates.io | `thiserror` or a manual implementation |
| An internal module whose errors are handled by kind | `thiserror` |
| A binary crate: CLI, service, script | `anyhow` |
| Tests and examples | `anyhow` or `Box<dyn Error>` |

`anyhow::Error` in a library's public API takes away the user's ability to `match`. That's the main reason not to use it there.

## Common mistakes

Writing `#[from]` for every inner type. Two I/O operations in one function produce the same `Io` variant, and you can't tell which one failed. For such cases a `source` field and an explicit `map_err` with context work better.

Putting the cause's text into `#[error("ошибка чтения: {0}")]` for a variant with `#[from]`. `anyhow` and other reports print the cause again in the chain.

Calling `.context()` with the same phrase at every level. Context should answer the question of what was being done, not repeat that an error occurred.

## Exercises

1. Rewrite `LoadError` from the previous lesson with `thiserror` and compare the amount of code.
2. Write a CLI on `anyhow` that reads two files and adds the numbers from them. Make sure an error shows which file is to blame.
3. Find a place in your project where errors are compared by text and replace the string with an enum.

## Sources

- [thiserror documentation](https://docs.rs/thiserror)
- [anyhow documentation](https://docs.rs/anyhow)
- [`std::error::Error`](https://doc.rust-lang.org/std/error/trait.Error.html)
