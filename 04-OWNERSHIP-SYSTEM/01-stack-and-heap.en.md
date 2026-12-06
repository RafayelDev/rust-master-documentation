---
id: stack-and-heap
type: lesson
title: "The stack and the heap"
level: beginner
status: review
prerequisites: [compound-types]
edition: 2024
source_hash: "582bdc50cbae"
---

# The stack and the heap

The ownership rules exist to manage heap memory without a garbage collector. To see why they look the way they do, it helps to know where values live, on the stack or on the heap, and how the two differ in cost.

## What you will learn

- Explain how the stack and the heap work and how allocation differs between them.
- Tell where the data of `i32`, `[u8; 4]`, `String` and `Vec<T>` is stored.
- Understand why ownership problems arise for values with data on the heap.

## The stack

The stack is a memory area each thread gets when it starts. When a function is called, a frame for its local variables is reserved on the stack; when it returns, the frame is released. Allocating and freeing come down to changing one register, the stack pointer, so they cost almost nothing.

The stack's limitation is that the size of every variable must be known at compile time. `i32`, `f64`, `bool`, `[u8; 4]` and a tuple `(u32, char)` fit. A string whose length depends on user input does not.

The stack is small: by default the main thread gets a few megabytes (the exact size depends on the OS), and threads created with `std::thread::spawn` get 2 MiB. Deep recursion or a huge array on the stack causes a stack overflow, and the program aborts.

## The heap

The heap is a shared memory area for data whose size is known only at run time or which must outlive the function that created it. The program asks the allocator for a block of the needed size and gets a pointer. A heap allocation is more expensive than a stack one: the allocator searches for a suitable free block and keeps records, and the data is then read through a pointer.

The heap's main difficulty is freeing. A block has to be returned exactly once and never used afterwards. In C the programmer does this by calling `free`; in Java and Go the garbage collector does it. In Rust it is the owner of the value, when it goes out of scope.

## What lives where

A `String` has two parts. On the stack there are three machine words: a pointer to the buffer, the length and the capacity. The bytes of the string are on the heap.

```rust
use std::mem::size_of;

let s = String::from("hello");
println!("String на стеке: {} байт", size_of::<String>());
println!("длина {}, ёмкость {}", s.len(), s.capacity());
println!("Vec<u64> на стеке: {} байт", size_of::<Vec<u64>>());
println!("[u8; 4] на стеке: {} байт", size_of::<[u8; 4]>());
println!("Box<[u8; 1000]> на стеке: {} байт", size_of::<Box<[u8; 1000]>>());
```

```output
String на стеке: 24 байт
длина 5, ёмкость 5
Vec<u64> на стеке: 24 байт
[u8; 4] на стеке: 4 байт
Box<[u8; 1000]> на стеке: 8 байт
```

The output is for a 64-bit platform. The size of `String` and `Vec` on the stack doesn't depend on the amount of data: all the contents are on the heap. `Box<T>` is the simplest way to put a value on the heap: only a pointer stays on the stack.

A struct made of numbers lives entirely on the stack. A struct with a `String` field lives on the stack, but through that field it owns a block on the heap.

## Why this matters for ownership

Suppose a `String` value were copied bit by bit, like an `i32`. Two variables would hold the same pointer to the heap buffer. When both go out of scope, the buffer is freed twice. If one of them frees the buffer earlier, the other points into freed memory.

Rust solves this with a rule: a value has one owner, and assigning a `String` moves ownership instead of copying the pointer. Values that live entirely on the stack and own nothing are copied, because a copy is safe. The next lesson, [Ownership rules](02-ownership-rules.en.md), covers this.

## Common mistakes

Thinking that everything created with `let` lives on the stack. `let v = vec![0; 1_000_000];` puts 24 bytes on the stack and a million elements on the heap.

Thinking the heap is slow in general. Frequent small allocations are slow, but reading an already allocated buffer is no slower than reading an array on the stack. The lesson Fewer allocations in chapter 14 explains how to reduce the number of allocations.

Putting large arrays on the stack: `let buf = [0u8; 16 * 1024 * 1024];` in a thread with a 2 MiB stack aborts the program. Use `vec![0u8; n]`.

## Exercises

1. Print `size_of` for `Option<Box<i32>>`, `Option<i32>` and `&str`. Why does `&str` take two words?
2. Create `String::with_capacity(100)`, push 5 bytes into it and print `len` and `capacity`.
3. Write a recursive function without an exit condition and run it. What does the stack overflow message look like?

## Sources

- [The Rust Programming Language, 4.1. What Is Ownership? (The Stack and the Heap)](https://doc.rust-lang.org/book/ch04-01-what-is-ownership.html#the-stack-and-the-heap)
- [`std::mem::size_of`](https://doc.rust-lang.org/std/mem/fn.size_of.html)
- [`std::thread`: Stack size](https://doc.rust-lang.org/std/thread/index.html#stack-size)
