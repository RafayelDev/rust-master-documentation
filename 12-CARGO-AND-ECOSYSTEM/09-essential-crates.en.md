---
id: essential-crates
type: lesson
title: "A tour of essential crates"
level: beginner
status: review
prerequisites: [dependencies-and-semver]
edition: 2024
source_hash: "61b408b8363c"
---

# A tour of essential crates

The Rust standard library is deliberately small: it has no JSON, HTTP, regular expressions or random number generator. These tasks are handled by crates the community long ago chose as de facto standards. The table below is a starting point, not an exhaustive catalog: before adding a dependency, check its activity and license.

## What you will learn

- Know the crates that show up in almost every project.
- Understand which crate to pick for a typical task.
- Evaluate a dependency before adding it.

## Map by task

| Task | Crate | Lesson |
|---|---|---|
| Serialization (JSON, TOML, YAML) | `serde`, `serde_json`, `toml` | [Serde](../16-SPECIALIZATIONS/backend/01-serde.en.md) |
| Errors in a library | `thiserror` | [thiserror and anyhow](../06-ERROR-HANDLING/05-thiserror-and-anyhow.en.md) |
| Errors in an application | `anyhow`, `eyre` | [thiserror and anyhow](../06-ERROR-HANDLING/05-thiserror-and-anyhow.en.md) |
| Command-line arguments | `clap` | [CLI with clap](../16-SPECIALIZATIONS/systems/01-cli-with-clap.en.md) |
| Async runtime | `tokio` | [Tokio](../10-CONCURRENCY-AND-ASYNC/10-tokio.en.md) |
| HTTP client | `reqwest` | — |
| HTTP server | `axum` | [HTTP with axum](../16-SPECIALIZATIONS/backend/02-http-with-axum.en.md) |
| Logs and tracing | `tracing`, `tracing-subscriber` | [tracing](../16-SPECIALIZATIONS/backend/04-observability-with-tracing.en.md) |
| Parallel iterators | `rayon` | [Rayon](../10-CONCURRENCY-AND-ASYNC/07-rayon.en.md) |
| Regular expressions | `regex` | — |
| Random numbers | `rand` | — |
| Date and time | `chrono`, `time`, `jiff` | — |
| Unique identifiers | `uuid` | — |
| Databases | `sqlx`, `diesel`, `rusqlite` | [sqlx](../16-SPECIALIZATIONS/backend/03-databases-with-sqlx.en.md) |
| Property testing | `proptest` | [proptest](../13-TESTING-AND-QUALITY/04-property-testing.en.md) |
| Benchmarks | `criterion` | [criterion](../13-TESTING-AND-QUALITY/06-benchmarks.en.md) |
| Byte buffers | `bytes` | — |
| Lazy initialization | `std::sync::LazyLock` (std) | — |

The last row is an example of crates moving into the standard library. `lazy_static` and `once_cell` used to be mandatory dependencies; since Rust 1.80, `LazyLock` and `OnceLock` from `std` replace them.

```rust
use std::collections::HashMap;
use std::sync::LazyLock;

static UNITS: LazyLock<HashMap<&'static str, u64>> = LazyLock::new(|| {
    println!("инициализация");
    HashMap::from([("KB", 1 << 10), ("MB", 1 << 20), ("GB", 1 << 30)])
});

println!("старт");
println!("{}", UNITS["MB"]);
println!("{}", UNITS["KB"]);
```

```output
старт
инициализация
1048576
1024
```

The table is filled on first access and exactly once, even if several threads access it.

## How to evaluate a dependency

Before `cargo add`, it's worth answering a few questions:

- When was the last release, and how quickly are issues answered? A crate with no updates in three years may be finished or may be abandoned; open bugs tell you which.
- How many dependencies does it pull in? `cargo tree -p name` after adding shows the full tree.
- Does it use `unsafe`, and how is that justified? This matters for crates that handle networking or data parsing.
- What's the license? `cargo deny check licenses` checks all dependencies against an allow list.

To find crates, use [crates.io](https://crates.io), [lib.rs](https://lib.rs) with categories and rankings, and [blessed.rs](https://blessed.rs), a community list of recommended crates.

## Common mistakes

Adding a crate for one function you could write in ten lines. Every dependency is code you haven't read, plus compile time.

Pulling in outdated crates from old articles: `lazy_static` instead of `LazyLock`, `failure` instead of `thiserror`, `structopt` instead of `clap` with derive.

Enabling `features = ["full"]` out of habit. For Tokio this noticeably increases build time; enable only what you need.

## Exercises

1. Run `cargo tree --depth 1` in your project and find each direct dependency's purpose in the table above.
2. Replace `lazy_static` or `once_cell` in old code with `LazyLock`.
3. Choose a date library from the three in the table and justify the choice with the criteria from the evaluation section.

## Sources

- [crates.io](https://crates.io)
- [std::sync::LazyLock](https://doc.rust-lang.org/std/sync/struct.LazyLock.html)
- [The Cargo Book: `cargo tree`](https://doc.rust-lang.org/cargo/commands/cargo-tree.html)
