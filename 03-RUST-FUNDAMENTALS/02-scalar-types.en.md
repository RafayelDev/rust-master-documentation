---
id: scalar-types
type: lesson
title: "Scalar types: numbers, bool, char"
level: beginner
status: review
prerequisites: [variables-and-mutability]
edition: 2024
source_hash: "b51c6d7deb9f"
---

# Scalar types: numbers, bool, char

A scalar type holds a single value: an integer, a floating-point number, a boolean or a character. The size of every type is known in advance and doesn't depend on the platform, except for `isize` and `usize`. So Rust has no question of how many bytes an `int` has: the size is in the type's name.

## What you will learn

- Choose an integer type by range and sign.
- Understand why indices and lengths have type `usize`.
- Write numeric literals in different bases and with type suffixes.
- Tell a `char` apart from a byte and from a string.

## Integers

| Size | Signed | Unsigned |
|---|---|---|
| 8 bits | `i8` | `u8` |
| 16 bits | `i16` | `u16` |
| 32 bits | `i32` | `u32` |
| 64 bits | `i64` | `u64` |
| 128 bits | `i128` | `u128` |
| pointer size | `isize` | `usize` |

If the type isn't written and can't be inferred from context, an integer literal gets type `i32`. `usize` is the size of an address on the platform (64 bits on x86-64), so it measures collection lengths and indices: `Vec::len` returns `usize`, and a vector can only be indexed with `usize`.

The bounds of each type are available as constants:

```rust
println!("{} {}", i8::MIN, i8::MAX);
println!("{}", u32::MAX);
println!("{}", u64::BITS);
```

```output
-128 127
4294967295
64
```

## Literals

```rust
let million = 1_000_000;
let mask = 0b1111_0000;
let color = 0xff_80_00;
let perms = 0o755;
let byte = b'A';
let big = 10_u64;
println!("{million} {mask} {color} {perms} {byte} {big}");
```

```output
1000000 240 16744448 493 65 10
```

Underscores are ignored and exist only for readability. The prefixes `0b`, `0o`, `0x` give binary, octal and hexadecimal notation. `b'A'` is a byte holding the character's code, of type `u8`. A suffix such as `_u64` sets the literal's type right in the literal.

## Floating-point numbers

`f64` (the default) and `f32` follow the IEEE 754 standard. Division by zero doesn't panic for them; it gives infinity or NaN:

```rust
let x = 0.1_f64 + 0.2;
println!("{x}");
println!("{}", x == 0.3);
println!("{}", (x - 0.3).abs() < 1e-10);
println!("{}", 1.0_f64 / 0.0);
println!("{}", (0.0_f64 / 0.0).is_nan());
```

```output
0.30000000000000004
false
true
inf
true
```

Comparing fractional numbers with `==` after computation is unreliable: a binary fraction can't represent `0.1` exactly. Compare with a tolerance. Precision is covered in detail in the lesson Numerics and precision in the high-performance section of chapter 16.

NaN is not equal to anything, not even itself. That's why `f64` implements only `PartialEq` and `PartialOrd`, not `Eq` and `Ord`, and a `Vec<f64>` can't be sorted with `sort`. For that there is `sort_by(|a, b| a.total_cmp(b))`.

## bool

`bool` takes the values `true` and `false` and occupies one byte. Conditions in `if` and `while` must have type `bool`; numbers don't turn into booleans automatically, and `if count { ... }` doesn't compile.

## char

`char` is a single Unicode character (strictly, a Unicode scalar value), 4 bytes. A literal is written in single quotes:

```rust
let letters = ['z', 'ж', '∞', '🦀'];
for c in letters {
    println!("{c} U+{:04X} байт в UTF-8: {}", c as u32, c.len_utf8());
}
```

```output
z U+007A байт в UTF-8: 1
ж U+0436 байт в UTF-8: 2
∞ U+221E байт в UTF-8: 3
🦀 U+1F980 байт в UTF-8: 4
```

In memory a `char` always takes 4 bytes, while in a string the same character is encoded in UTF-8 and takes one to four. So a string is not an array of `char`, and you can't get the n-th character of a string in constant time. Strings have their own lesson, Strings: String, &str and UTF-8, in the chapter [Data structures](../05-DATA-STRUCTURES/README.en.md).

## Common mistakes

Storing a length or an index in `i32` and getting E0308 when indexing. An index must be a `usize`. Either store a `usize` from the start or convert explicitly: `v[i as usize]` or `usize::try_from(i)`. Conversions are covered in the lesson [Arithmetic, casts and overflow](08-arithmetic-and-overflow.en.md).

Mixing types in arithmetic:

```rust,compile_fail,E0308
let a: i32 = 10;
let b: i64 = 20;
let sum = a + b;
```

Rust doesn't widen types implicitly, even without loss of precision. Write `i64::from(a) + b`.

Confusing `'a'` and `"a"`. The first is a `char`, the second is a string slice `&str`. A function expecting a `char` won't accept a string.

## Exercises

1. Print `u8::MAX`, `i16::MIN` and `i128::MAX`. Which of them doesn't fit into an `i64`?
2. Add `0.1` ten times in a loop and compare the result with `1.0` using `==` and using a tolerance.
3. Sort `vec![2.5, -1.0, 9.75]` with `sort_by` and `total_cmp`.

## Sources

- [The Rust Programming Language, 3.2. Data Types](https://doc.rust-lang.org/book/ch03-02-data-types.html)
- [The Rust Reference: Numeric types](https://doc.rust-lang.org/reference/types/numeric.html)
- [The Rust Reference: Literal expressions](https://doc.rust-lang.org/reference/expressions/literal-expr.html)
- [`f64::total_cmp`](https://doc.rust-lang.org/std/primitive.f64.html#method.total_cmp)
