---
id: api-design
type: lesson
title: "API design"
level: intermediate
status: review
prerequisites: [traits, conversion-traits, type-driven-design, dependencies-and-semver]
edition: 2024
source_hash: "2accb8abcc63"
---

# API design

An API is everything a user of your code sees: names, argument types, return values, errors, the traits your types implement. A good API is hard to misuse and easy to evolve without breaking changes. The Rust community collected the conventions in the Rust API Guidelines; this lesson covers the most common ones.

## What you will learn

- Follow naming conventions.
- Accept arguments flexibly and return concrete types.
- Use a builder for types with many parameters.
- Leave room for evolution: `#[non_exhaustive]`, private fields, sealed traits.

## Names

| Pattern | Meaning | Example from std |
|---|---|---|
| `as_*` | A cheap borrow of another kind | `str::as_bytes` |
| `to_*` | An expensive conversion, usually copying | `str::to_lowercase` |
| `into_*` | A conversion that takes ownership | `String::into_bytes` |
| `try_*` | A variant that returns `Result` instead of panicking | `Vec::try_reserve` |
| `*_mut` | A version that returns a mutable reference | `Vec::get_mut` |
| `iter`, `iter_mut`, `into_iter` | Iterators over `&T`, `&mut T`, `T` | `Vec` |
| `with_*` | A constructor with a parameter | `Vec::with_capacity` |

A getter is named after the field without `get_`: `len()`, `name()`. The `get` prefix is reserved for access by key or index, like `HashMap::get`.

## Flexible inputs, concrete outputs

```rust
use std::time::Duration;

#[derive(Debug)]
#[non_exhaustive]
pub enum Protocol {
    Http,
    Https,
}

#[derive(Debug)]
pub struct Client {
    base_url: String,
    timeout: Duration,
    retries: u32,
    protocol: Protocol,
}

#[derive(Debug, Default)]
pub struct ClientBuilder {
    timeout: Option<Duration>,
    retries: Option<u32>,
}

impl Client {
    pub fn builder() -> ClientBuilder {
        ClientBuilder::default()
    }

    pub fn base_url(&self) -> &str {
        &self.base_url
    }
}

impl ClientBuilder {
    pub fn timeout(mut self, t: Duration) -> Self {
        self.timeout = Some(t);
        self
    }

    pub fn retries(mut self, n: u32) -> Self {
        self.retries = Some(n);
        self
    }

    pub fn build(self, base_url: impl Into<String>) -> Result<Client, String> {
        let base_url = base_url.into();
        let protocol = match base_url.split_once("://") {
            Some(("https", _)) => Protocol::Https,
            Some(("http", _)) => Protocol::Http,
            _ => return Err(format!("неизвестная схема в {base_url:?}")),
        };
        Ok(Client {
            base_url,
            timeout: self.timeout.unwrap_or(Duration::from_secs(30)),
            retries: self.retries.unwrap_or(3),
            protocol,
        })
    }
}

let client = Client::builder().timeout(Duration::from_secs(5)).build("https://api.example.com");
println!("{client:?}");
println!("{:?}", Client::builder().build(String::from("ftp://old")));
```

```output
Ok(Client { base_url: "https://api.example.com", timeout: 5s, retries: 3, protocol: Https })
Err("неизвестная схема в \"ftp://old\"")
```

What's deliberate here:

- `build` takes `impl Into<String>`: both `&str` and `String` work, and an owned string doesn't have to be copied.
- `base_url()` returns `&str`, not `&String`: the caller doesn't care how the string is stored inside.
- The fields of `Client` are private. A new field can be added without breaking users' code; with public fields that would be a breaking change.
- The builder stores optional parameters as `Option` and fills in defaults in `build`. A new parameter is added as a method, without changing existing calls.
- `#[non_exhaustive]` on `Protocol` forces code outside the crate to write a `_` arm in `match`. Adding a `Ws` variant in the next version will be compatible.

## Standard traits

Users expect a public type to implement what makes sense for it: `Debug` almost always, `Clone`, `PartialEq`, `Eq`, `Hash`, `Default`, `Display` for types shown to people, `Send` and `Sync` unless there's a reason not to. Adding a trait later is compatible, but removing one isn't, so don't implement `Copy` for a type that may later gain a `String` field.

## Sealed traits

If a trait is public, users can implement it for their own types, and adding a new method without a default implementation breaks their code. To avoid this, the trait is "sealed": it requires a private supertrait that can't be implemented outside the crate.

```rust
mod shape {
    mod private {
        pub trait Sealed {}
    }

    pub trait Shape: private::Sealed {
        fn area(&self) -> f64;
    }

    pub struct Square(pub f64);
    impl private::Sealed for Square {}
    impl Shape for Square {
        fn area(&self) -> f64 {
            self.0 * self.0
        }
    }
}

use shape::Shape;
println!("{}", shape::Square(3.0).area());
```

```output
9
```

## Common mistakes

Taking `&String` or `&Vec<T>` instead of `&str` and `&[T]`. The former restrict the caller for no benefit.

Returning `impl Trait` or `Box<dyn Trait>` where a concrete type could be returned. The user loses access to the type's methods and to the traits you didn't list.

Making fields public for convenience. That locks the type's internals into the public API forever.

## Exercises

1. Go through your library's public functions and replace `&String`, `&Vec<T>` and `String` in arguments with `&str`, `&[T]` and `impl Into<String>` where appropriate.
2. Add `#[non_exhaustive]` to a public struct with public fields and see how creating it from outside the crate changes.
3. Check your library against the Rust API Guidelines checklist and list three items it violates.

## Sources

- [Rust API Guidelines](https://rust-lang.github.io/api-guidelines/)
- [Rust API Guidelines: Checklist](https://rust-lang.github.io/api-guidelines/checklist.html)
- [The Rust Reference: The non_exhaustive attribute](https://doc.rust-lang.org/reference/attributes/type_system.html#the-non_exhaustive-attribute)
- [The Cargo Book: SemVer Compatibility](https://doc.rust-lang.org/cargo/reference/semver.html)
