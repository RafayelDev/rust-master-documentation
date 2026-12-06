---
id: procedural-macros
type: lesson
title: "Procedural macros"
level: advanced
status: review
prerequisites: [declarative-macros, traits]
edition: 2024
source_hash: "d10c335af1e9"
---

# Procedural macros

`#[derive(Serialize)]`, `#[tokio::main]`, `sqlx::query!` are procedural macros. They are Rust functions that the compiler calls during the build: they receive a token stream and return a new one. Unlike `macro_rules!`, the full power of the language is available inside: you can parse a struct, walk its fields, read attributes, and produce a clear compile error.

## What you will learn

- Tell apart the three kinds of procedural macros: derive, attribute and function-like.
- Create a crate with a procedural macro and write a simple derive using `syn` and `quote`.
- Produce compile errors that point to a location in the user's code.

## Three kinds

| Kind | How it's invoked | What it receives | Example |
|---|---|---|---|
| Derive | `#[derive(Name)]` on a struct or enum | The type definition; adds code without changing the original | `serde::Serialize` |
| Attribute | `#[name(args)]` on an item | The arguments and the item itself; replaces the item | `#[tokio::main]` |
| Function-like | `name!(...)` | The tokens inside the parentheses | `sqlx::query!` |

## A separate crate

A procedural macro lives in its own crate of a special kind:

```toml
# describe-derive/Cargo.toml
[package]
name = "describe-derive"
version = "0.1.0"
edition = "2024"

[lib]
proc-macro = true

[dependencies]
syn = "2"
quote = "1"
proc-macro2 = "1"
```

Such a crate can export only macros. The trait the derive generates code for is usually declared in a regular crate next to it, which re-exports the macro.

## A derive macro

Let's write `#[derive(Describe)]`, which generates a method listing the field names:

<!-- editorial: ignore-reason procedural macro code needs a crate with proc-macro = true and the syn and quote dependencies; the check compiles blocks without dependencies -->
```rust,ignore
use proc_macro::TokenStream;
use quote::quote;
use syn::{parse_macro_input, Data, DeriveInput, Fields};

#[proc_macro_derive(Describe)]
pub fn derive_describe(input: TokenStream) -> TokenStream {
    let ast = parse_macro_input!(input as DeriveInput);
    let name = &ast.ident;

    let fields = match &ast.data {
        Data::Struct(s) => match &s.fields {
            Fields::Named(named) => named.named.iter().map(|f| f.ident.as_ref().unwrap().to_string()).collect::<Vec<_>>(),
            _ => Vec::new(),
        },
        _ => {
            return syn::Error::new_spanned(&ast.ident, "Describe поддерживает только структуры")
                .to_compile_error()
                .into();
        }
    };

    let expanded = quote! {
        impl #name {
            pub fn describe() -> String {
                format!("{} {{ {} }}", stringify!(#name), [#(#fields),*].join(", "))
            }
        }
    };
    expanded.into()
}
```

- `syn` parses tokens into a syntax tree: `DeriveInput` holds the type's name, generic parameters, attributes and fields.
- `quote!` builds tokens from a template. `#name` substitutes a variable, `#(#fields),*` repeats elements separated by commas, like `$(...),*` in `macro_rules!`.
- `syn::Error::new_spanned` creates an error tied to a location in the user's code. The compiler underlines the enum's name, not a line inside the macro.

Usage in another crate:

<!-- editorial: ignore-reason the example depends on the describe-derive crate from this lesson -->
```rust,ignore
use describe_derive::Describe;

#[derive(Describe)]
struct User {
    id: u64,
    email: String,
}

fn main() {
    println!("{}", User::describe()); // User { id, email }
}
```

## Attribute and function-like macros

The signatures differ only in the number of inputs:

<!-- editorial: ignore-reason procedural macro code needs a crate with proc-macro = true -->
```rust,ignore
#[proc_macro_attribute]
pub fn timed(args: TokenStream, item: TokenStream) -> TokenStream {
    // args: the contents of #[timed(...)], item: the function under the attribute
    item
}

#[proc_macro]
pub fn sql(input: TokenStream) -> TokenStream {
    // input: everything inside sql!(...)
    input
}
```

An attribute macro replaces the item entirely: if you return an empty stream, the function disappears. That's why such a macro usually parses `item` with `syn::ItemFn`, wraps the body and returns the modified function.

## The cost

Procedural macros slow down the build: the macro crate and `syn` are compiled before the main code, and the macro itself runs on every compilation. Errors in generated code are hard to read. Debugging is convenient with `cargo expand` or with tests using the `trybuild` crate, which checks what errors a macro produces on bad input.

## Common mistakes

Panicking inside the macro on bad input. The user sees "proc macro panicked" with no location. Return a `syn::Error` tied to the tokens.

Generating code with short paths (`Vec`, `Result`). The user may have redefined them; write `::std::vec::Vec`, `::core::result::Result`.

Writing a procedural macro where `macro_rules!` or a generic function would do.

## Exercises

1. Create a workspace with two crates, `describe` and `describe-derive`, and build the example from the lesson.
2. Add support for a `#[describe(skip)]` attribute on a field to `Describe`.
3. Write a `trybuild` test that checks the error message for an enum.

## Sources

- [The Rust Programming Language, 20.5. Procedural Macros for Generating Code from Attributes](https://doc.rust-lang.org/book/ch20-05-macros.html#procedural-macros-for-generating-code-from-attributes)
- [The Rust Reference: Procedural Macros](https://doc.rust-lang.org/reference/procedural-macros.html)
- [syn documentation](https://docs.rs/syn)
- [quote documentation](https://docs.rs/quote)
- [proc-macro-workshop](https://github.com/dtolnay/proc-macro-workshop)
