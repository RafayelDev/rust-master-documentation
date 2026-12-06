---
id: unsafe-superpowers
type: lesson
title: "What unsafe allows"
level: advanced
status: review
prerequisites: [references-and-borrowing, traits]
edition: 2024
source_hash: "520e623e5548"
---

# What unsafe allows

The Rust compiler proves memory safety, but not everything that's safe can be proven by it. Calling a function from a C library, working with device registers, implementing `Vec`: all of these need actions whose correctness is known to the programmer, not the compiler. An `unsafe` block allows exactly five such actions and nothing more: borrow checking and type checking inside it work as usual.

## What you will learn

- The five operations `unsafe` allows.
- How `unsafe fn`, an `unsafe` block, `unsafe trait` and `unsafe extern` differ in meaning.
- How to document preconditions with `// SAFETY:` comments and a `# Safety` section.

## Five operations

Inside `unsafe` you can:

1. dereference a raw pointer (`*const T`, `*mut T`);
2. call an `unsafe` function or method, including functions from `extern` blocks;
3. read and write a mutable static variable (`static mut`);
4. implement an `unsafe` trait (`Send`, `Sync`, `GlobalAlloc`);
5. access a field of a `union`.

Everything else (borrows, types, lifetimes) is checked just as strictly as outside `unsafe`. The block doesn't "turn off" the compiler; it only permits operations whose safety you take responsibility for.

## unsafe fn and an unsafe block

```rust
/// Returns an element without a bounds check.
///
/// # Safety
///
/// `index` must be less than `slice.len()`.
unsafe fn get_fast(slice: &[u32], index: usize) -> u32 {
    // SAFETY: the caller guarantees that index < slice.len().
    unsafe { *slice.get_unchecked(index) }
}

fn sum_every_other(xs: &[u32]) -> u32 {
    let mut total = 0;
    let mut i = 0;
    while i < xs.len() {
        // SAFETY: the loop continues only while i < xs.len().
        total += unsafe { get_fast(xs, i) };
        i += 2;
    }
    total
}

println!("{}", sum_every_other(&[1, 10, 2, 20, 3]));
```

```output
6
```

There are two different meanings of the word `unsafe` here:

- `unsafe fn` declares that the function has preconditions the compiler won't check. Responsibility moves to the caller. The preconditions are described in a `# Safety` documentation section.
- `unsafe { ... }` is the place where the programmer asserts "the preconditions hold here". The justification goes in a `// SAFETY:` comment right before the block.

In the 2024 edition the body of an `unsafe fn` isn't automatically an `unsafe` block: dangerous operations inside it also have to be wrapped in `unsafe { }`. That way each such place is visible and commented separately.

## unsafe traits and extern

An `unsafe trait` means that implementing it promises something other `unsafe` code relies on. `unsafe impl Send for T {}` is a promise that `T` can be sent to another thread. A wrong promise leads to undefined behavior in someone else's code that trusted the implementation.

`unsafe extern "C" { ... }` declares functions implemented outside Rust. The compiler doesn't know what they do, so calling them requires `unsafe`. A function inside such a block can be marked `safe fn` if calling it is safe for any arguments. More in the lesson [Calling C from Rust](05-ffi-calling-c.en.md).

## What unsafe doesn't allow

`unsafe` doesn't cancel the language's rules; it moves the duty of following them from the compiler to the programmer. Breaking them inside `unsafe` is still not allowed: two active `&mut` to the same data, reading uninitialized memory, an unaligned reference are all undefined behavior. The compiler optimizes code assuming these never happen, and the result can be anything. More in the lesson [Undefined behavior and Miri](04-undefined-behavior-and-miri.en.md).

## Common mistakes

Writing `unsafe` to get around a borrow error. That usually ends in undefined behavior, while the right solution exists in safe Rust.

Making large `unsafe` blocks. The smaller the block, the easier it is to check its justification; ideally one operation per block.

Declaring a function safe when it contains `unsafe` whose correctness depends on the arguments. If the caller can pass data that breaks the invariant, the function must be an `unsafe fn`.

## Exercises

1. Find the `# Safety` section in the documentation for `slice::get_unchecked` and compare it with the comment in the example.
2. Rewrite `sum_every_other` without `unsafe` using `step_by` and explain why there won't be bounds checks there either.
3. Enable the `#![deny(clippy::undocumented_unsafe_blocks)]` lint in your project and see which blocks it finds.

## Sources

- [The Rust Programming Language, 20.1. Unsafe Rust](https://doc.rust-lang.org/book/ch20-01-unsafe-rust.html)
- [The Rust Reference: Unsafety](https://doc.rust-lang.org/reference/unsafety.html)
- [The Rustonomicon: What Unsafe Can Do](https://doc.rust-lang.org/nomicon/what-unsafe-does.html)
- [The Rust Edition Guide: unsafe_op_in_unsafe_fn warning](https://doc.rust-lang.org/edition-guide/rust-2024/unsafe-op-in-unsafe-fn.html)
