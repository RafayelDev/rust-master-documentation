---
id: niche-optimization
type: lesson
title: "Niche optimization and the size of Option"
level: advanced
status: review
prerequisites: [memory-layout, option]
edition: 2024
source_hash: "a52985691fe5"
---

# Niche optimization and the size of Option

`Option<&T>` takes 8 bytes, the same as `&T`. The compiler doesn't need a separate field to tell `None` from `Some`: a reference is never null, and the null address is free to mean `None`. Such invalid values are called niches, and using them for the discriminant is niche optimization.

## What you will learn

- Which types have niches and why.
- How to use `NonZeroU32` and similar types so that `Option` costs nothing.
- How niches work in nested enums.

## Niches in standard types

```rust
use std::num::NonZeroU32;

println!("&u8: {} -> Option: {}", size_of::<&u8>(), size_of::<Option<&u8>>());
println!("Box: {} -> Option: {}", size_of::<Box<u8>>(), size_of::<Option<Box<u8>>>());
println!("u32: {} -> Option: {}", size_of::<u32>(), size_of::<Option<u32>>());
println!("NonZeroU32: {} -> Option: {}", size_of::<NonZeroU32>(), size_of::<Option<NonZeroU32>>());
println!("bool: {} -> Option: {}", size_of::<bool>(), size_of::<Option<bool>>());
println!("Vec: {} -> Option: {}", size_of::<Vec<u8>>(), size_of::<Option<Vec<u8>>>());
```

```output
&u8: 8 -> Option: 8
Box: 8 -> Option: 8
u32: 4 -> Option: 8
NonZeroU32: 4 -> Option: 4
bool: 1 -> Option: 1
Vec: 24 -> Option: 24
```

The output was obtained on a 64-bit platform.

- References, `Box`, `Rc`, `NonNull` are never null.
- `bool` uses only the values 0 and 1 out of 256 possible; it has 254 niches.
- `char` can't exceed `0x10FFFF`.
- Enums without data use only a few discriminant values.
- `Vec` and `String` contain a non-null pointer, so `Option<Vec<T>>` costs nothing either.

All 2³² values of `u32` are valid, there's no niche, and `Option<u32>` takes 8 bytes: 4 for the value, the rest is the discriminant plus alignment.

## NonZero for identifiers

If zero isn't a meaningful value, `NonZeroU32` lets you store an `Option` with no extra bytes:

```rust
use std::num::NonZeroU32;

#[derive(Debug, Clone, Copy, PartialEq)]
struct UserId(NonZeroU32);

impl UserId {
    fn new(raw: u32) -> Option<Self> {
        NonZeroU32::new(raw).map(UserId)
    }
}

struct Row {
    author: UserId,
    reviewer: Option<UserId>,
}

println!("{:?} {:?}", UserId::new(0), UserId::new(42));
println!("{}", size_of::<Row>());
```

```output
None Some(UserId(42))
8
```

`NonZeroU32::new(0)` returns `None`, so an invalid value can't get into the type. The `Row` struct takes 8 bytes instead of 12: `Option<UserId>` uses zero as `None`.

## Nested enums

The compiler finds niches both inside fields and in unused discriminant values:

```rust
#[allow(dead_code)]
enum Shape {
    Circle(f32),
    Square(f32),
    Empty,
}

println!("{} {}", size_of::<Shape>(), size_of::<Option<Shape>>());
println!("{}", size_of::<Option<Option<bool>>>());
println!("{}", size_of::<Result<Box<u8>, ()>>());
```

```output
8 8
1
8
```

`Shape`'s discriminant takes a separate byte and uses three values out of 256. `Option<Shape>` takes a fourth for `None` and doesn't grow. `Option<Option<bool>>` fits in one byte: values 0 and 1 are the `bool`, 2 is the inner `None`, 3 is the outer one.

## What is guaranteed

The documentation guarantees that `Option<T>` has the same size as `T` for `&T`, `&mut T`, `Box<T>`, `NonNull<T>`, `NonZero*`, function pointers and a few others. For enums and complex cases the optimization is performed but not formally promised: it may improve or change in future versions. If the layout matters for FFI, use only the guaranteed cases.

## Common mistakes

Storing an identifier in an `Option<u64>` when the database never hands out zero. `Option<NonZeroU64>` saves 8 bytes per field, which is noticeable in large arrays.

Creating a `NonZeroU32` with `unsafe { NonZeroU32::new_unchecked(x) }` without checking `x`. A zero inside a `NonZero` is undefined behavior.

Relying on a specific size of `Option` of your own enum in FFI. The guarantee covers only the types listed in the documentation.

## Exercises

1. Compare the size of a `Vec<Option<u64>>` and a `Vec<Option<NonZeroU64>>` with a million elements.
2. Declare an enum of 255 data-less variants and find the size of an `Option` of it. Then add a 256th variant.
3. Find the representation section in the `Option` documentation and list the types with a guaranteed optimization.

## Sources

- [`std::option`: Representation](https://doc.rust-lang.org/std/option/index.html#representation)
- [`std::num::NonZero`](https://doc.rust-lang.org/std/num/struct.NonZero.html)
- [The Rust Reference: Type layout](https://doc.rust-lang.org/reference/type-layout.html)
- [The Rustonomicon: Data Representation in Rust](https://doc.rust-lang.org/nomicon/repr-rust.html)
