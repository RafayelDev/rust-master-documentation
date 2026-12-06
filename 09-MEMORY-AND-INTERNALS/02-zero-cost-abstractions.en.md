---
id: zero-cost-abstractions
type: lesson
title: "Zero-cost abstractions in practice"
level: intermediate
status: review
prerequisites: [iterators, generics, closures]
edition: 2024
source_hash: "0b62444e2227"
---

# Zero-cost abstractions in practice

The zero-cost principle, formulated by Bjarne Stroustrup for C++, says: what you don't use costs nothing, and what you do use you couldn't write better by hand. Rust follows it in iterators, closures, generics, `Option<&T>`. This lesson shows what exactly that means, how to verify it, and where an abstraction does have a cost.

## What you will learn

- What "zero cost" means and what it doesn't guarantee.
- How to check what code compiles to by emitting assembly.
- Which abstractions cost something: trait objects, `Rc`, `RefCell`, bounds checks.

## Iterators and a loop

The two functions below do the same thing:

```rust
fn sum_squares_loop(xs: &[i64]) -> i64 {
    let mut total = 0;
    let mut i = 0;
    while i < xs.len() {
        if xs[i] % 2 == 0 {
            total += xs[i] * xs[i];
        }
        i += 1;
    }
    total
}

fn sum_squares_iter(xs: &[i64]) -> i64 {
    xs.iter().filter(|&&x| x % 2 == 0).map(|&x| x * x).sum()
}

let data: Vec<i64> = (1..=10).collect();
println!("{} {}", sum_squares_loop(&data), sum_squares_iter(&data));
```

```output
220 220
```

`filter`, `map` and `sum` are generic functions that take closures. When compiled with optimization, each is monomorphized for the specific closure, the calls are inlined, and the chain becomes a single loop. The Rust book cites a measurement in which the iterator version is as fast as a hand-written loop. The iterator version even avoids the `xs[i]` bounds checks that an indexed loop must prove away or perform.

## How to check for yourself

Optimization is a property of the build, not of the source code. Claims about speed are checked in two ways:

1. Look at the assembly: `cargo rustc --release -- --emit asm` or the Compiler Explorer site (godbolt.org), where you can compare two functions side by side.
2. Measure: benchmarks are covered in the lesson [Benchmarks](../13-TESTING-AND-QUALITY/06-benchmarks.en.md).

In a debug build (`cargo run` without `--release`) there's no inlining, and the iterator version is noticeably slower than the loop. Don't draw performance conclusions from a debug build.

## What's free

- Generics: a copy of the code per type, a direct call.
- Closures passed to generic functions: a struct with the captured variables, the call is inlined.
- Newtype wrappers: `struct Meters(f64)` is just an `f64` at run time.
- `Option<&T>`, `Option<Box<T>>`, `Option<NonZeroU32>`: the same size as `T`, thanks to [niche optimization](04-niche-optimization.en.md).
- Zero-sized types and `PhantomData`.

## What costs something

- `dyn Trait`: an indirect call through a table, no inlining.
- `Rc` and `Arc`: a counter, atomic for `Arc`.
- `RefCell`: a borrow counter check on every `borrow`.
- `Box`, `Vec`, `String`: heap allocation.
- Bounds checks on `v[i]` indexing, if the compiler couldn't prove the index is valid.
- Overflow checks in a debug build.

"Zero cost" doesn't mean "free in every respect": compile time and binary size grow with the number of monomorphized copies.

## Common mistakes

Rewriting iterators into indexed loops "for speed" without measuring. Often the result is the same or worse.

Comparing performance in a debug build.

Assuming an abstraction is free because it's "from the standard library". `Rc<RefCell<T>>` is convenient but not free.

## Exercises

1. Compare the assembly of `sum_squares_loop` and `sum_squares_iter` in Compiler Explorer with `-C opt-level=3`.
2. Rewrite `sum_squares_iter` with `fold` and check whether the compiled result changed.
3. Make a version that takes a `&dyn Fn(i64) -> bool` for the filter, and see what changes in the assembly.

## Sources

- [The Rust Programming Language, 13.4. Comparing Performance: Loops vs. Iterators](https://doc.rust-lang.org/book/ch13-04-performance.html)
- [Compiler Explorer](https://godbolt.org/)
- [The rustc book: Codegen options](https://doc.rust-lang.org/rustc/codegen-options/index.html)
