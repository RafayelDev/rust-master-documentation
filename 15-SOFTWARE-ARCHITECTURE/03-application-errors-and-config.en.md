---
id: application-errors-and-config
type: lesson
title: "Application errors and configuration"
level: intermediate
status: review
prerequisites: [error-design, thiserror-and-anyhow, project-structure]
edition: 2024
source_hash: "26f796618805"
---

# Application errors and configuration

Two tasks that exist in every application and are easy to do badly: what to show when something goes wrong, and where to get the settings. Both are solved at the edges of the program. Errors accumulate context on their way up and turn into a clear message in `main`. Configuration is assembled from several sources at startup and checked as a whole before the program starts working.

## What you will learn

- Separate errors that code handles from errors that are shown to a person.
- Add context to an error without losing its cause.
- Load configuration from a file, environment variables and arguments with a clear precedence.
- Validate configuration at startup and turn it into types where invalid values are impossible.

## Two kinds of errors

An error that code reacts to differently (retry the request, return 404, ask for the password again) is described by an enum with variants: `thiserror` in library crates and domain logic. An error that only needs to be shown or logged is convenient to pass as `anyhow::Error` with a chain of context. In a typical application the former live inside modules, and the latter appear at the boundary: in `main`, an HTTP request handler, or a task.

## Configuration as a type

The loaded strings are immediately turned into a validated struct. From then on the code receives a `Config`, not a `HashMap<String, String>`, and doesn't re-check the values.

```rust
use std::collections::HashMap;
use std::fmt;
use std::time::Duration;

#[derive(Debug)]
struct Config {
    port: u16,
    database_url: String,
    request_timeout: Duration,
}

#[derive(Debug)]
enum ConfigError {
    Missing(&'static str),
    Invalid { key: &'static str, value: String, reason: String },
}

impl fmt::Display for ConfigError {
    fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        match self {
            ConfigError::Missing(key) => write!(f, "не задан параметр {key}"),
            ConfigError::Invalid { key, value, reason } => {
                write!(f, "параметр {key}={value:?}: {reason}")
            }
        }
    }
}

impl std::error::Error for ConfigError {}

/// Builds the configuration from layers: values from later layers override earlier ones.
fn load(layers: &[HashMap<&str, &str>]) -> Result<Config, Vec<ConfigError>> {
    let mut merged: HashMap<&str, &str> = HashMap::new();
    for layer in layers {
        merged.extend(layer.iter().map(|(k, v)| (*k, *v)));
    }

    let mut errors = Vec::new();
    let port = match merged.get("PORT").map(|v| v.parse::<u16>()) {
        Some(Ok(p)) if p != 0 => p,
        Some(_) => {
            let value = merged["PORT"].to_string();
            errors.push(ConfigError::Invalid { key: "PORT", value, reason: "нужно число 1–65535".into() });
            0
        }
        None => 8080,
    };
    let database_url = match merged.get("DATABASE_URL") {
        Some(v) => v.to_string(),
        None => {
            errors.push(ConfigError::Missing("DATABASE_URL"));
            String::new()
        }
    };
    let timeout_secs = merged.get("TIMEOUT_SECS").map_or(Ok(30), |v| v.parse::<u64>());
    let request_timeout = match timeout_secs {
        Ok(s) => Duration::from_secs(s),
        Err(e) => {
            let value = merged["TIMEOUT_SECS"].to_string();
            errors.push(ConfigError::Invalid { key: "TIMEOUT_SECS", value, reason: e.to_string() });
            Duration::ZERO
        }
    };

    if errors.is_empty() {
        Ok(Config { port, database_url, request_timeout })
    } else {
        Err(errors)
    }
}

let file = HashMap::from([("PORT", "8000"), ("DATABASE_URL", "postgres://localhost/app")]);
let env = HashMap::from([("PORT", "9000")]);
println!("{:?}", load(&[file, env]).unwrap());

let broken = HashMap::from([("PORT", "99999"), ("TIMEOUT_SECS", "полминуты")]);
for e in load(&[broken]).unwrap_err() {
    println!("ошибка конфигурации: {e}");
}
```

```output
Config { port: 9000, database_url: "postgres://localhost/app", request_timeout: 30s }
ошибка конфигурации: параметр PORT="99999": нужно число 1–65535
ошибка конфигурации: не задан параметр DATABASE_URL
ошибка конфигурации: параметр TIMEOUT_SECS="полминуты": invalid digit found in string
```

What matters in this example:

- Layers are applied in order: defaults, file, environment variables, command-line arguments. The variable `PORT=9000` overrode the value from the file.
- Validation collects all errors at once instead of stopping at the first. A person configuring the service fixes three parameters in one go, not over three restarts.
- After validation, `Config` holds `u16` and `Duration`, not strings. Code that uses it can't get the port `"abc"`.

In a real project, the `figment` or `config` crates read the layers, and `serde` turns them into a struct. `clap` with the `env` attribute combines arguments and environment variables. The principle is the same: load, validate, convert into types, once at startup.

## Errors at the boundary

In the application's `main`, an error becomes a message and an exit code:

<!-- editorial: ignore-reason needs the anyhow crate and application modules that don't exist in a standalone block -->

```rust,ignore
fn main() -> anyhow::Result<()> {
    let config = config::load().context("не удалось загрузить конфигурацию")?;
    let db = Database::connect(&config.database_url)
        .with_context(|| format!("подключение к {}", config.database_url))?;
    server::run(config, db)
}
```

If `main` returns `Err`, Rust prints the error with `Debug`, and for `anyhow::Error` that's the whole chain: the message, then "Caused by:" with the causes. Each `context` adds what its level knows: which file, which address, which operation. The lower level reports "connection refused", while the user sees what exactly failed to connect.

For an HTTP service the boundary is the request handler: a domain error becomes a response code (`NotFound` to 404, `Validation` to 422), and an unexpected one is logged with its full chain and returns 500 without internal details.

## Secrets

Passwords and tokens must not end up in logs along with the configuration. Don't print the whole `Config` with `{:?}` if it contains secrets, or wrap them in a type with its own `Debug` implementation that prints `"***"`. The `secrecy` crate provides this as a ready-made `SecretString` type.

## Common mistakes

Reading environment variables with `std::env::var` deep inside the code. Configuration spreads across the program, can't be validated at startup, and is hard to substitute in tests.

`unwrap()` when parsing configuration. The service crashes with the message `called Result::unwrap() on an Err value: ParseIntError`, and it's unclear which parameter is to blame.

Losing the cause of an error: `map_err(|_| MyError::Io)`. Keep the original error in the variant or via `#[source]`.

## Exercises

1. Add a `LOG_LEVEL` parameter to the example with allowed values `error`, `warn`, `info`, `debug`, and turn it into an enum.
2. Make a `Secret(String)` type whose `Debug` prints `Secret(***)`, and use it for the database password.
3. Find a place in your application where an error loses context, and add a `context` with the information that was missing while debugging.

## Sources

- [The Rust Programming Language, 9. Error Handling](https://doc.rust-lang.org/book/ch09-00-error-handling.html)
- [The Rust Programming Language, 12.5. Working with Environment Variables](https://doc.rust-lang.org/book/ch12-05-working-with-environment-variables.html)
- [std::process::Termination](https://doc.rust-lang.org/std/process/trait.Termination.html)
- [anyhow crate documentation](https://docs.rs/anyhow)
- [The Twelve-Factor App: Config](https://12factor.net/config)
