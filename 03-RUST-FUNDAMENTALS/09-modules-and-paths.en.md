---
id: modules-and-paths
type: lesson
title: "Modules, paths and visibility"
level: beginner
status: review
prerequisites: [functions]
edition: 2024
source_hash: "f0f51602d1e7"
---

# Modules, paths and visibility

When `main.rs` grows to several hundred lines, the code is split into modules. A module groups functions, types and constants under one name and decides what of it is visible from outside. Everything is private by default: a module's item is available only inside that module and its descendants.

## What you will learn

- Declare modules in one file and in separate files.
- Refer to items by path and shorten paths with `use`.
- Control visibility with `pub`, `pub(crate)` and `pub(super)`.

## A module in one file

```rust
mod geometry {
    pub struct Rect {
        pub width: f64,
        pub height: f64,
    }

    impl Rect {
        pub fn area(&self) -> f64 {
            self.width * self.height
        }
    }

    pub fn unit_square() -> Rect {
        Rect { width: side(), height: side() }
    }

    fn side() -> f64 {
        1.0
    }
}

fn main() {
    let r = geometry::Rect { width: 2.0, height: 3.5 };
    println!("{}", r.area());
    println!("{}", geometry::unit_square().area());
}
```

```output
7
1
```

`mod geometry { ... }` declares a module. From outside, its items are reached through `geometry::`. The function `side` isn't marked `pub`, so `main` can't call `geometry::side()`, while `unit_square` inside the module uses it freely.

For a struct, visibility is set separately for the type itself and for each field. If even one field is private, the struct can't be created with a literal outside the module: you need a constructor such as `Rect::new`. That way the module can guarantee, for example, that the width is never negative.

## Modules in files

In a real project a module moves into a file. The declaration stays in the parent, and the contents move:

```text
src/
├── main.rs          // mod config; mod net;
├── config.rs        // contents of the config module
└── net/
    ├── mod.rs       // or src/net.rs; contains mod http;
    └── http.rs      // the net::http module
```

<!-- editorial: ignore-reason a multi-file example; the block alone does not compile -->
```rust,ignore
// src/main.rs
mod config;
mod net;

fn main() {
    let cfg = config::load();
    net::http::serve(&cfg);
}
```

The line `mod config;` without a body tells the compiler that the module's contents are in `config.rs` next to the current file. A nested module `net::http` can live in either of two equivalent places: `src/net.rs` together with a `src/net/` directory, or `src/net/mod.rs`. New projects usually pick the first so the editor doesn't end up with a dozen tabs named `mod.rs`.

A file not mentioned in any `mod` is invisible to the compiler, even if it sits in `src/`.

## Paths and use

A path to an item starts in one of these ways:

- `crate::` from the root of the current crate;
- `super::` from the parent module;
- `self::` from the current module;
- the name of an external crate, such as `std::`.

`use` creates a short name:

```rust
use std::collections::HashMap;
use std::fmt::{self, Display};

struct Celsius(f64);

impl Display for Celsius {
    fn fmt(&self, f: &mut fmt::Formatter) -> fmt::Result {
        write!(f, "{:.1}°C", self.0)
    }
}

let mut temps = HashMap::new();
temps.insert("Москва", Celsius(-4.0));
println!("{}", temps["Москва"]);
```

```output
-4.0°C
```

By convention functions are imported up to their parent module (`use std::mem;` and then `mem::swap`), so the reader sees where the function comes from. Types, traits and enums are imported by full path (`use std::collections::HashMap;`). When names clash, `as` helps: `use std::fmt::Result as FmtResult;`.

`pub use` re-exports an item: it becomes available under a new path. Libraries use this to build a convenient public API without exposing their internal module structure.

## Visibility levels

| Syntax | Where the item is visible |
|---|---|
| (nothing) | in the current module and its descendants |
| `pub(super)` | also in the parent module |
| `pub(crate)` | in the whole current crate |
| `pub` | everywhere the parent module is visible, including other crates |

`pub(crate)` is a common choice for helper functions in an application: they are needed in several modules but shouldn't become part of a library's public API.

## Common mistakes

Creating `src/utils.rs` and trying to call `utils::f()` without `mod utils;` in `main.rs` or `lib.rs`. The compiler doesn't know about the file and reports E0433 for an unresolved path.

Forgetting `pub`:

```rust,compile_fail,E0603
mod auth {
    fn check(token: &str) -> bool {
        token.len() == 32
    }
}

fn main() {
    println!("{}", auth::check("abc"));
}
```

Error E0603 says the function is private. Add `pub` to `check` if it is really needed outside.

Writing `mod config;` in several files. Each module is declared exactly once; everywhere else it is reached through a path or `use`.

## Exercises

1. Move the `geometry` module from the example into `src/geometry.rs` and check that the program builds.
2. Make the fields of `Rect` private and add a constructor `Rect::new` that returns `None` for negative sides.
3. Create a module `net` with a nested `http`, and a function in `http` that calls a private function of `net` through `super::`.

## Sources

- [The Rust Programming Language, 7. Managing Growing Projects with Packages, Crates, and Modules](https://doc.rust-lang.org/book/ch07-00-managing-growing-projects-with-packages-crates-and-modules.html)
- [The Rust Reference: Modules](https://doc.rust-lang.org/reference/items/modules.html)
- [The Rust Reference: Visibility and privacy](https://doc.rust-lang.org/reference/visibility-and-privacy.html)
- [The Rust Reference: Use declarations](https://doc.rust-lang.org/reference/items/use-declarations.html)
