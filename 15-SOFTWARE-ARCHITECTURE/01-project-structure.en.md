---
id: project-structure
type: lesson
title: "Project structure"
level: intermediate
status: review
prerequisites: [packages-and-crates, workspaces, modules-and-paths]
edition: 2024
source_hash: "619e1e8f74f0"
---

# Project structure

The Rust compiler doesn't impose a folder structure, and Cargo only requires `src/main.rs` or `src/lib.rs`. So structural decisions are yours, and their cost shows up a year later: when a test can't reach the function it needs, when a change in one module rebuilds everything, when a newcomer can't tell where order processing lives. This lesson proposes a layout that grows with the project.

## What you will learn

- Split code into modules by domain, not by technical layer.
- Control visibility so modules communicate through a narrow interface.
- Understand when it's time to move from modules to crates.
- Keep chores in `xtask` rather than in shell scripts.

## Start: one package

```text
invoicer/
├── Cargo.toml
├── src/
│   ├── main.rs          # argument parsing, wiring dependencies, startup
│   ├── lib.rs           # pub mod ...; the public API for tests and main
│   ├── billing/
│   │   ├── mod.rs       # pub use: what the module exposes
│   │   ├── invoice.rs
│   │   └── tax.rs
│   ├── customers/
│   │   ├── mod.rs
│   │   └── repository.rs
│   └── config.rs
└── tests/
    └── invoice_flow.rs
```

Modules are named after what the code does (`billing`, `customers`), not what kind of code it is (`models`, `services`, `utils`). When the tax calculation rule changes, you go to `billing/tax.rs`; with a layered layout you'd have to touch `models/invoice.rs`, `services/invoice_service.rs` and `handlers/invoice.rs`.

## Visibility as a boundary

A module's `mod.rs` decides what's visible from outside:

```rust
mod billing {
    mod tax {
        pub(crate) fn vat(amount_cents: u64, rate_percent: u64) -> u64 {
            amount_cents * rate_percent / 100
        }
    }

    pub struct Invoice {
        lines: Vec<(String, u64)>,
    }

    impl Invoice {
        pub fn new() -> Self {
            Self { lines: Vec::new() }
        }

        pub fn add(&mut self, item: &str, cents: u64) -> &mut Self {
            self.lines.push((item.to_string(), cents));
            self
        }

        pub fn total_with_vat(&self, rate_percent: u64) -> u64 {
            let net: u64 = self.lines.iter().map(|(_, c)| c).sum();
            net + tax::vat(net, rate_percent)
        }
    }
}

let mut inv = billing::Invoice::new();
inv.add("хостинг", 120_000).add("домен", 15_000);
println!("{}", inv.total_with_vat(20));
```

```output
162000
```

Outside the module, only `Invoice` and its methods are available. The `lines` field and the `tax::vat` function are hidden: they can be renamed or rewritten without touching the rest of the code. The default rule is to make items private and open them up as needed; `pub(crate)` is handy for what neighboring modules need but library users don't.

## When to split into crates

Modules are cheap, while each new crate requires its own `Cargo.toml`, a public API and linking time. It's worth moving to a workspace when at least one reason appears:

- The build got slow, and changes usually affect one part. A crate is a unit of compilation, and its neighbors aren't rebuilt.
- You need a hard dependency boundary: domain logic must not know about HTTP and the database. In a separate crate without those dependencies, breaking the rule is physically impossible.
- Part of the code is needed by other programs: a CLI and a server share one core.

A typical layout of such a workspace: `crates/app-core` (domain, no I/O), `crates/app-db`, `crates/app-http`, `crates/app-cli`. Dependencies point toward the core, not away from it.

## xtask

Tasks like code generation, release preparation or running several checks in a row are often written as bash scripts that don't work on Windows. The `xtask` convention is a separate package in the workspace with a Rust executable and an alias in `.cargo/config.toml`:

```toml
[alias]
xtask = "run --package xtask --"
```

After that, `cargo xtask release` works on any platform that has Cargo.

## Common mistakes

A `utils` or `common` module where everything that didn't find a home ends up. Six months later it holds hundreds of lines of unrelated code. For each function, look for the module it belongs to by meaning.

Making everything `pub` so it "doesn't get in the way". The module boundary stops meaning anything, and any change can break code in an unexpected place.

Splitting a small project into a dozen crates up front. Modules first; crates when one of the reasons above appears.

## Exercises

1. Rework your project's layout from layers (`models`, `services`) into domain modules and see how many files a typical change touches before and after.
2. Go through the `pub` items in the project and make private everything that isn't needed outside its module. Check the build and tests.
3. Add an `xtask` package with a command that runs `cargo fmt --check`, `cargo clippy` and `cargo test` in turn.

## Sources

- [The Rust Programming Language, 7. Managing Growing Projects](https://doc.rust-lang.org/book/ch07-00-managing-growing-projects-with-packages-crates-and-modules.html)
- [The Rust Reference: Visibility and privacy](https://doc.rust-lang.org/reference/visibility-and-privacy.html)
- [The Cargo Book: Workspaces](https://doc.rust-lang.org/cargo/reference/workspaces.html)
- [cargo-xtask](https://github.com/matklad/cargo-xtask)
