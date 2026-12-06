---
id: packages-and-crates
type: lesson
title: "Packages, crates and modules"
level: beginner
status: review
prerequisites: [modules-and-paths, first-project]
edition: 2024
source_hash: "d7bc0a77631e"
---

# Packages, crates and modules

Three words describe three levels of code organization. The smallest is the module, a namespace inside a file or folder. A crate is a unit of compilation: one library or one executable. A package is what one `Cargo.toml` describes: it can contain a library, several programs, examples, tests and benchmarks. This lesson covers how Cargo finds all these parts.

## What you will learn

- Tell apart a package, a crate and a module.
- Keep a library and several executables in one package.
- Know the standard folder layout Cargo uses to find build targets.
- Move logic into a library so it can be tested and reused.

## Package layout

```text
inventory/
├── Cargo.toml
├── src/
│   ├── lib.rs          # library crate inventory
│   ├── main.rs         # executable inventory
│   ├── stock.rs        # module inventory::stock
│   └── bin/
│       ├── import.rs   # executable import
│       └── report/
│           └── main.rs # executable report
├── examples/
│   └── basic.rs        # cargo run --example basic
├── tests/
│   └── api.rs          # integration test
└── benches/
    └── speed.rs        # cargo bench
```

Cargo finds build targets by file location, with no configuration:

| Path | Target | Command |
|---|---|---|
| `src/lib.rs` | A library, at most one per package | `cargo build --lib` |
| `src/main.rs` | An executable named after the package | `cargo run` |
| `src/bin/*.rs`, `src/bin/*/main.rs` | Additional executables | `cargo run --bin import` |
| `examples/*.rs` | Examples | `cargo run --example basic` |
| `tests/*.rs` | Integration tests | `cargo test` |
| `benches/*.rs` | Benchmarks | `cargo bench` |

Each target is a separate crate. Executables and tests use the package's library by name, like an external dependency: `use inventory::stock::Item;`.

## A library plus a thin main

The standard technique: all the logic lives in `lib.rs`, and `main.rs` only parses arguments and calls the library.

```rust
mod inventory {
    pub mod stock {
        #[derive(Debug)]
        pub struct Item {
            pub sku: String,
            pub qty: u32,
        }

        pub fn low_stock(items: &[Item], threshold: u32) -> Vec<&str> {
            items.iter().filter(|i| i.qty < threshold).map(|i| i.sku.as_str()).collect()
        }
    }
}

use inventory::stock::{low_stock, Item};

let items = vec![
    Item { sku: "A-1".into(), qty: 3 },
    Item { sku: "B-2".into(), qty: 40 },
];
println!("{:?}", low_stock(&items, 10));
```

```output
["A-1"]
```

Here the `inventory` module is declared right in the file so the example compiles on its own. In a package this would be `src/lib.rs` with `pub mod stock;` and a file `src/stock.rs`. This structure has three advantages: integration tests see the same library as `main`, the logic can be reused in a second executable, and `main.rs` stays short.

## Explicit targets in Cargo.toml

If the layout is non-standard, targets are described explicitly:

```toml
[lib]
name = "inventory_core"
path = "src/core.rs"

[[bin]]
name = "inv"
path = "src/cli/main.rs"
required-features = ["cli"]
```

`required-features` builds the executable only when the feature is enabled; that's handy so library users don't pull in the CLI's dependencies.

## Common mistakes

Writing the whole program in `main.rs`. Integration tests can't import functions from a binary crate.

Declaring `mod stock;` in both `lib.rs` and `main.rs`. The file is compiled twice, into two different crates, and the types from them are incompatible. In `main.rs`, use the library: `use inventory::stock`.

Confusing a package name with a hyphen and the crate name. The package `text-stats` produces the crate `text_stats`: in Rust paths the hyphen becomes an underscore.

## Exercises

1. Create a package with `lib.rs` and two executables in `src/bin/`, and run each one.
2. Move a function from `main.rs` into the library and write an integration test for it in `tests/`.
3. Add an example to `examples/` and run it with `cargo run --example`.

## Sources

- [The Rust Programming Language, 7.1. Packages and Crates](https://doc.rust-lang.org/book/ch07-01-packages-and-crates.html)
- [The Cargo Book: Package Layout](https://doc.rust-lang.org/cargo/guide/project-layout.html)
- [The Cargo Book: Cargo Targets](https://doc.rust-lang.org/cargo/reference/cargo-targets.html)
