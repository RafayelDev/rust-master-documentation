---
id: reading-documentation
type: lesson
title: "Documentation: rustup doc, docs.rs, cargo doc"
level: beginner
status: review
prerequisites: [first-project]
edition: 2024
source_hash: "da73d55bec0a"
---

<!-- editorial: disable-next-line TRM004 cargo doc is a command name in the curriculum title -->
# Documentation: rustup doc, docs.rs, cargo doc

The documentation of every Rust crate looks the same: rustdoc generates it from comments in the code. Once you can read one page, you can read any: the standard library, a crate from crates.io and your own project.

## What you will learn

- Find the documentation for the standard library, an external crate and your own project.
- Read a type's page: methods, trait implementations, signatures.
- Use rustdoc search, including search by type.

## Three sources

`rustup doc --std` opens the local copy of the standard library documentation. It matches the installed compiler version and works offline.

[docs.rs](https://docs.rs/) hosts documentation for every version of every crate on crates.io. The address is built from the name: `https://docs.rs/serde`, or `https://docs.rs/serde/1.0.200` for a specific version.

`cargo doc --open` builds the documentation for your project together with all dependencies at exactly the versions recorded in `Cargo.lock`, and opens it in a browser:

```console
$ cargo doc --open
 Documenting hello v0.1.0 (/home/user/hello)
    Finished `dev` profile [unoptimized + debuginfo] target(s) in 0.48s
   Generated /home/user/hello/target/doc/hello/index.html
```

This is the most accurate source: on docs.rs it is easy to open the wrong version.

## How to read a type's page

Open the page for [`Vec`](https://doc.rust-lang.org/std/vec/struct.Vec.html). At the top are the description and examples. Below come the sections:

- Implementations: the type's own methods (`push`, `len`, `retain`). On the right each shows the Rust version where it became stable.
- Methods from `Deref<Target = [T]>`: methods available through automatic dereferencing. For `Vec` this is all of the slice functionality: `sort`, `iter`, `binary_search`. Beginners often don't find `sort` in the first section and decide it doesn't exist.
- Trait Implementations: the traits the type implements, such as `Clone`, `Debug`, `IntoIterator`, `From<&[T]>`. This shows, for example, what a `Vec` can be converted into with `into`.
- Auto Trait Implementations: `Send`, `Sync` and other traits the compiler infers by itself.

The Source link on each item opens the source code. Reading the standard library sources is worthwhile: they are well commented.

## The signature as documentation

A method's signature often answers the question before the description does:

```rust
let v = vec![3, 1, 2];
let first: Option<&i32> = v.first();
let mut w = v.clone();
w.sort();
println!("{first:?} {w:?}");
```

```output
Some(3) [1, 2, 3]
```

`fn first(&self) -> Option<&T>` says three things: the method doesn't change the vector (`&self`), may return nothing (`Option`) and returns a reference, not a copy (`&T`). `fn sort(&mut self)` changes the slice in place and returns nothing, so `let sorted = v.sort();` gives `()`.

## Search

Press `S` or `/` on any rustdoc page to jump to search. Besides names, search understands types: the query `Vec<T> -> usize` finds `len` and `capacity`, and `str -> String` finds functions that make a string from a slice. This helps when you know what you need to get but not the method's name.

## Common mistakes

Reading the latest version of a crate on docs.rs when `Cargo.lock` has an older one. Methods you don't have give E0599. Check the version in the address, or use `cargo doc`.

Looking for a slice method in the Implementations section of `Vec` or `String`. The `str` methods of `String` and the `[T]` methods of `Vec` are in the Methods from `Deref` section.

Skipping the Panics section of a method's description. For example, `Vec::remove` panics on an index past the end of the vector, and that is stated exactly there.

## Exercises

1. Find the method in the `String` documentation that removes whitespace from both ends of a string. Which section of the page was it in, and why?
2. Using search by type, find a standard library function with the signature `&str -> Result<i32, _>`.
3. Run `cargo doc --open` in your project and find the standard crates in the list on the left. Which ones are missing, and why?

## Sources

- [The rustdoc book](https://doc.rust-lang.org/rustdoc/)
- [The rustdoc book: Searching](https://doc.rust-lang.org/rustdoc/read-documentation/search.html)
- [docs.rs: About](https://docs.rs/about)
