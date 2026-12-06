---
id: monomorphization-and-dispatch
type: lesson
title: "Monomorphization and dynamic dispatch"
level: intermediate
status: review
prerequisites: [generics, trait-objects]
edition: 2024
source_hash: "c00b95d28f32"
---

# Monomorphization and dynamic dispatch

A trait method call compiles in one of two ways. With static dispatch (generics, `impl Trait`) the compiler knows the concrete type and calls the right function directly. With dynamic dispatch (`dyn Trait`) the concrete type is known only at run time, and the function's address is taken from a table. The choice affects speed, binary size and compile time.

## What you will learn

- What monomorphization is and how it grows the amount of code.
- How a virtual method table and a fat pointer work.
- How to reduce the number of copies of a generic function with the "inner non-generic function" technique.

## Monomorphization

```rust
use std::fmt::Display;

fn describe<T: Display>(x: T) -> String {
    format!("<{x}>")
}

println!("{}", describe(1));
println!("{}", describe("a"));
println!("{}", describe(2.5));
```

```output
<1>
<a>
<2.5>
```

The compiler creates three functions: `describe::<i32>`, `describe::<&str>` and `describe::<f64>`. Each works with its own type directly. That's monomorphization: generic code is multiplied by the number of distinct type arguments.

Pros: direct calls, inlining, type-specific optimizations. Cons: each copy is compiled separately, and large generic functions called with a dozen types noticeably increase build time and file size. You can see which copies are created with the `cargo-llvm-lines` tool.

## Dynamic dispatch

```rust
use std::fmt::Display;

fn describe_dyn(x: &dyn Display) -> String {
    format!("<{x}>")
}

let items: [&dyn Display; 3] = [&1, &"a", &2.5];
for x in items {
    print!("{} ", describe_dyn(x));
}
println!();
```

```output
<1> <a> <2.5> 
```

Here there's only one `describe_dyn`. A `&dyn Display` is a fat pointer of two words: the data address and the address of the method table (vtable). The compiler creates a table for each "type and trait" pair; it holds the addresses of the method implementations, the type's size and alignment, and the drop function. A call `x.fmt(...)` reads an address from the table and performs an indirect jump.

The cost of an indirect call is not so much the jump itself as the loss of inlining: the compiler doesn't see the function body and can't optimize it together with the calling code.

## The inner non-generic function

The standard library uses a technique that keeps a convenient generic signature while compiling the main logic once:

```rust
use std::path::Path;

pub fn file_size<P: AsRef<Path>>(path: P) -> std::io::Result<u64> {
    fn inner(path: &Path) -> std::io::Result<u64> {
        Ok(std::fs::metadata(path)?.len())
    }
    inner(path.as_ref())
}

std::fs::write("size-demo.txt", "12345").unwrap();
println!("{:?}", file_size("size-demo.txt").ok());
println!("{:?}", file_size(String::from("size-demo.txt")).ok());
std::fs::remove_file("size-demo.txt").unwrap();
```

```output
Some(5)
Some(5)
```

The generic wrapper is trivial and cheap to monomorphize: it only calls `as_ref`. All the work is in `inner`, which exists as a single instance. That's how `std::fs::read`, `File::open` and other functions taking `AsRef<Path>` are built.

## How to choose

Static dispatch is a sensible default. Dynamic dispatch is chosen when the set of types is known only at run time, when you need a heterogeneous collection, or when monomorphization noticeably bloats the build. In hot loops where every nanosecond matters, measure the difference instead of guessing.

## Common mistakes

Making every function generic "for flexibility". A hundred generic functions called with five types are five hundred functions for the compiler.

Moving code to `dyn` for build speed without checking where the time goes. Start with `cargo build --timings`.

Expecting `dyn Trait` in a hot loop to be as fast as the generic version without measuring.

## Exercises

1. Write a generic function taking `impl AsRef<str>` and rewrite it with an inner function.
2. Install `cargo-llvm-lines` and see which functions in your project produce the most LLVM IR lines.
3. Compare binary sizes for a generic and a `dyn` version of a function called with ten types.

## Sources

- [The Rust Programming Language, 10.1. Performance of Code Using Generics](https://doc.rust-lang.org/book/ch10-01-syntax.html#performance-of-code-using-generics)
- [The Rust Programming Language, 18.2. Trait Objects Perform Dynamic Dispatch](https://doc.rust-lang.org/book/ch18-02-trait-objects.html)
- [The Rust Reference: Trait objects](https://doc.rust-lang.org/reference/types/trait-object.html)
- [cargo-llvm-lines](https://github.com/dtolnay/cargo-llvm-lines)
