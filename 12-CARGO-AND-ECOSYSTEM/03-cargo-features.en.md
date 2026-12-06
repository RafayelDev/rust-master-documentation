---
id: cargo-features
type: lesson
title: "Cargo features"
level: intermediate
status: review
prerequisites: [dependencies-and-semver]
edition: 2024
source_hash: "7dfe465cc600"
---

# Cargo features

A feature is a named flag that enables part of a crate's code and possibly extra dependencies. That way a date library doesn't have to pull in `serde` until it's needed, and an HTTP client can build without TLS. The user picks features in their own `Cargo.toml`, and the crate's code checks them with `#[cfg(feature = "...")]`.

## What you will learn

- Declare features and optional dependencies.
- Write code under `#[cfg(feature = "...")]`.
- Understand why features must be additive.
- Check the build with different feature sets.

## Declaration

```toml
[package]
name = "geo-units"
version = "0.3.0"
edition = "2024"

[dependencies]
serde = { version = "1", features = ["derive"], optional = true }

[features]
default = ["std"]
std = []
serde = ["dep:serde"]
fast-math = []
```

- `default` is enabled unless the user writes `default-features = false`.
- `std = []` is a flag with no dependencies, only for conditional compilation.
- `serde = ["dep:serde"]` enables the optional dependency. The `dep:` prefix keeps the dependency name from automatically becoming a feature of the same name.

The user adds it like this:

```toml
[dependencies]
geo-units = { version = "0.3", default-features = false, features = ["serde"] }
```

## Code under a feature

```rust
#[derive(Debug, Clone, Copy)]
#[cfg_attr(feature = "serde", derive(serde::Serialize, serde::Deserialize))]
pub struct Meters(pub f64);

impl Meters {
    #[cfg(feature = "fast-math")]
    pub fn sqrt(self) -> f64 {
        // an approximate algorithm
        self.0.sqrt()
    }

    #[cfg(not(feature = "fast-math"))]
    pub fn sqrt(self) -> f64 {
        self.0.sqrt()
    }
}

let m = Meters(16.0);
println!("{}", m.sqrt());
println!("serde включён: {}", cfg!(feature = "serde"));
```

```output
4
serde включён: false
```

`#[cfg_attr(feature = "serde", ...)]` adds the attribute only when the feature is on, so without it the crate doesn't depend on `serde`. The `cfg!` macro returns a `bool` at compile time: handy for logs and tests, but both branches of the code still have to compile.

## Features are additive

In one dependency tree a crate is built once. If `a` enabled the `serde` feature of `geo-units` and `b` enabled `fast-math`, Cargo builds `geo-units` with both. Hence the main rule: enabling a feature only adds capabilities and never breaks code that worked without it.

Bad examples that break this rule:

- two mutually exclusive features (`backend-openssl` and `backend-rustls`) that don't compile together;
- a feature that removes a public function;
- a `no-std` feature that turns off the standard library. The right way is the opposite: a `std` feature that adds it.

If mutual exclusion is unavoidable, make a clear compile error:

<!-- editorial: ignore-reason the example shows the reaction to a feature combination that can't be enabled in a standalone block -->

```rust,ignore
#[cfg(all(feature = "backend-openssl", feature = "backend-rustls"))]
compile_error!("включите только один TLS-бэкенд");
```

## Checking combinations

```text
cargo build --no-default-features
cargo build --all-features
cargo test --features serde
cargo tree -e features        # who enabled which feature
```

In CI it's worth building at least three variants: without default features, with defaults, and with all of them. For a full sweep there's the third-party `cargo-hack` (`cargo hack check --feature-powerset`).

## Common mistakes

Adding a feature for every small thing. Each feature doubles the number of possible configurations, and usually only two of them get checked.

Forgetting `dep:` and getting an implicit feature named after the dependency, which users start enabling directly.

Testing only with `--all-features`. Code without features breaks unnoticed: for example, an import used only under `#[cfg]` produces a warning or an error in another configuration.

## Exercises

1. Add a `serde` feature with `cfg_attr` on a struct to your crate and check the build with and without it.
2. Run `cargo tree -e features -i serde` in a large project and find who enables `serde`.
3. Turn a `no-std` feature into an additive `std` feature.

## Sources

- [The Cargo Book: Features](https://doc.rust-lang.org/cargo/reference/features.html)
- [The Rust Reference: Conditional compilation](https://doc.rust-lang.org/reference/conditional-compilation.html)
