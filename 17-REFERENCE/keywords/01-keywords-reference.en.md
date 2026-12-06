---
id: keywords-reference
type: reference
title: "Rust keywords"
status: review
source_hash: "5d54c38cf592"
---

# Rust keywords

Every Rust 2024 keyword with a short description. Strict keywords can't be used as names. Reserved keywords don't mean anything yet but are taken too. Weak keywords become keywords only in a particular context.

## Strict keywords

| Word | Meaning |
|---|---|
| `as` | A type cast (`x as u8`), renaming on import (`use a::B as C`) |
| `async` | An async function, block or closure; returns a `Future` (since the 2018 edition) |
| `await` | Waiting on a `Future`: `fut.await` (since the 2018 edition) |
| `break` | Leave a loop, including with a value from `loop` and by label |
| `const` | A constant, a const function, a const generic parameter, a `const { }` block |
| `continue` | Go to the next loop iteration |
| `crate` | The root of the current crate in paths; `pub(crate)` |
| `dyn` | A trait object: `Box<dyn Trait>` (since the 2018 edition) |
| `else` | The branch of `if`, and also `let ... else` |
| `enum` | An enum |
| `extern` | An external function block, a function ABI (`extern "C" fn`), `extern crate` |
| `false`, `true` | Boolean literals |
| `fn` | A function, a function pointer type |
| `for` | A loop over an iterator; `impl Trait for Type`; higher-ranked bounds `for<'a>` |
| `if` | A condition, a guard in a `match` arm |
| `impl` | An implementation block; `impl Trait` in arguments and return types |
| `in` | Part of `for x in iter`; `pub(in path)` |
| `let` | A variable declaration, `if let`, `while let`, `let ... else` |
| `loop` | An infinite loop |
| `match` | Pattern matching |
| `mod` | A module |
| `move` | A closure or async block takes ownership of captured values |
| `mut` | A mutable variable, a `&mut` reference, a `*mut` pointer |
| `pub` | Visibility: `pub`, `pub(crate)`, `pub(super)` |
| `ref` | Bind by reference in a pattern: `Some(ref x)` |
| `return` | Return from a function |
| `self` | The method receiver; the current module in paths |
| `Self` | The type the `impl` or trait is written for |
| `static` | A global variable; the `'static` lifetime |
| `struct` | A struct |
| `super` | The parent module |
| `trait` | A trait |
| `type` | A type alias, an associated type |
| `unsafe` | An unsafe block, function, trait or impl; `unsafe extern`; `#[unsafe(...)]` |
| `use` | An import; `use<..>` for capturing parameters in `impl Trait` |
| `where` | Bounds on generic parameters |
| `while` | A loop with a condition |

## Reserved

`abstract`, `become`, `box`, `do`, `final`, `gen`, `macro`, `override`, `priv`, `try`, `typeof`, `unsized`, `virtual`, `yield`.

`try` is reserved since the 2018 edition, `gen` since the 2024 edition (for future generators). Code that used these words as names has to be rewritten or switched to raw identifiers when moving to a new edition. `cargo fix --edition` does this automatically.

## Weak keywords

| Word | Where it's a keyword |
|---|---|
| `'static` | A lifetime; no other label can have this name |
| `macro_rules` | Declaring a declarative macro |
| `union` | Declaring a union: `union U { ... }` |
| `safe` | Inside an `unsafe extern` block: declare a function that's safe to call (since the 2024 edition) |
| `raw` | In `&raw const x` and `&raw mut x`: a raw pointer without an intermediate reference |

## Raw identifiers

If a name matches a keyword (for example, a `type` field in JSON or a `match` function in a library on a different edition), it's written with the `r#` prefix:

```rust
#[derive(Debug)]
struct Token {
    r#type: &'static str,
    value: u32,
}

fn r#match(t: &Token) -> bool {
    t.r#type == "number"
}

let t = Token { r#type: "number", value: 7 };
println!("{:?} {}", t, r#match(&t));
```

```output
Token { type: "number", value: 7 } true
```

`Debug` prints the field name without `r#`. `crate`, `self`, `super` and `Self` can't be raw.

## Sources

- [The Rust Reference: Keywords](https://doc.rust-lang.org/reference/keywords.html)
- [The Rust Programming Language: Appendix A — Keywords](https://doc.rust-lang.org/book/appendix-01-keywords.html)
- [Rust Edition Guide: gen keyword](https://doc.rust-lang.org/edition-guide/rust-2024/gen-keyword.html)
