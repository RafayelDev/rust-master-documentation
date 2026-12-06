---
id: memory-layout
type: lesson
title: "Memory layout: size, alignment, repr"
level: intermediate
status: review
prerequisites: [structs, enums, stack-and-heap]
edition: 2024
source_hash: "0c25a392b9a7"
---

# Memory layout: size, alignment, repr

`size_of::<(u8, u32, u8)>()` returns 8, although the useful data is six bytes. The difference is alignment: a processor reads a `u32` faster (and on some platforms only) from an address that's a multiple of four. This lesson explains how the compiler lays out fields, why field order in Rust may differ from declaration order, and how to set the layout explicitly with `#[repr]`.

## What you will learn

- Find a type's size and alignment with `size_of` and `align_of`.
- Understand where padding bytes come from and how Rust reduces them.
- Choose between `repr(Rust)`, `repr(C)`, `repr(transparent)` and `repr(u8)`.

## Size and alignment

```rust
use std::mem::{align_of, size_of};

println!("u8: {} {}", size_of::<u8>(), align_of::<u8>());
println!("u32: {} {}", size_of::<u32>(), align_of::<u32>());
println!("u64: {} {}", size_of::<u64>(), align_of::<u64>());
println!("(u8, u32): {} {}", size_of::<(u8, u32)>(), align_of::<(u8, u32)>());
println!("[u16; 3]: {}", size_of::<[u16; 3]>());
println!("(): {}", size_of::<()>());
```

```output
u8: 1 1
u32: 4 4
u64: 8 8
(u8, u32): 8 4
[u16; 3]: 6
(): 0
```

A type's alignment is the number its address must be divisible by. A compound type's alignment equals the largest alignment of its fields, and its size is always a multiple of its alignment. That's why `(u8, u32)` takes 8 bytes: 1 byte of data, 3 bytes of padding, 4 bytes of `u32`. The type `()` and structs without fields have zero size.

## Field reordering

By default (`repr(Rust)`) the compiler is free to reorder fields to reduce padding. `repr(C)` forbids reordering and lays out fields in declaration order, as a C compiler does:

```rust
use std::mem::size_of;

struct Packed {
    a: u8,
    b: u32,
    c: u8,
}

#[repr(C)]
struct InOrder {
    a: u8,
    b: u32,
    c: u8,
}

println!("{} {}", size_of::<Packed>(), size_of::<InOrder>());
```

```output
8 12
```

In `InOrder` the layout is: `a`, three bytes of padding, `b`, `c`, and three more bytes of padding at the end so the size is divisible by 4. In `Packed` the compiler put `b` first, then `a` and `c`, leaving two bytes of padding. The specific order under `repr(Rust)` isn't guaranteed and may change between compiler versions; you can't rely on it.

## Kinds of repr

| Attribute | What it does | When you need it |
|---|---|---|
| `repr(Rust)` | Layout at the compiler's discretion | The default |
| `repr(C)` | Order and alignment as in C | FFI, mapping structs onto memory or a file |
| `repr(transparent)` | Same layout as the single field | Wrappers passed over FFI |
| `repr(u8)`, `repr(i32)`… | Sets the type of an enum's discriminant | FFI, serialization, `as` casts of variants |
| `repr(align(N))` | Raises alignment to N | Separating per-thread data across cache lines |
| `repr(packed)` | Removes padding | Binary formats; references to fields are forbidden |

```rust
#[repr(u8)]
#[derive(Debug, Clone, Copy)]
enum Opcode {
    Nop = 0x00,
    Load = 0x10,
    Store = 0x20,
}

#[repr(align(64))]
struct CacheLine([u8; 8]);

println!("{} {:#04x}", size_of::<Opcode>(), Opcode::Store as u8);
println!("{} {}", size_of::<CacheLine>(), align_of::<CacheLine>());
```

```output
1 0x20
64 64
```

`repr(packed)` saves space, but fields in such a struct may end up unaligned. You can't create a reference to them (error E0793): reading from an unaligned address through an ordinary reference is undefined behavior. The field has to be copied: `let v = { s.field };`.

## Common mistakes

Passing a struct without `repr(C)` to C. Rust's field order may not match what C expects, and the function reads garbage.

Reading a struct from a file via `transmute` or a pointer, relying on the `repr(Rust)` layout. Use `repr(C)` with explicit byte-order handling, or parse by hand.

Adding `repr(packed)` to save a few bytes in ordinary code. Unaligned access is slower on many processors, and the restrictions on references complicate the code.

## Exercises

1. Compute the size of `struct S { a: u8, b: u64, c: u16 }` with and without `repr(C)`, then check with `size_of`.
2. Reorder the fields of a `repr(C)` struct so its size becomes minimal.
3. Find the size of `Option<Opcode>` and explain the result after reading the lesson [Niche optimization](04-niche-optimization.en.md).

## Sources

- [The Rust Reference: Type layout](https://doc.rust-lang.org/reference/type-layout.html)
- [The Rustonomicon: Data Representation in Rust](https://doc.rust-lang.org/nomicon/data.html)
- [`std::mem::size_of`](https://doc.rust-lang.org/std/mem/fn.size_of.html)
- [Error code E0793](https://doc.rust-lang.org/error_codes/E0793.html)
