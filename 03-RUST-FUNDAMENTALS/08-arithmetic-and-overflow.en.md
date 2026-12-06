---
id: arithmetic-and-overflow
type: lesson
title: "Arithmetic, casts and overflow"
level: intermediate
status: review
prerequisites: [scalar-types]
edition: 2024
source_hash: "c7a330e1b2ca"
---

# Arithmetic, casts and overflow

`255u8 + 1` panics in a debug build and gives 0 in an optimized one. This is not a compiler bug but a deliberate choice: debug builds catch overflow, and release builds turn the checks off for speed. If your program cares about what happens on overflow, you have to say so explicitly by picking the right method.

## What you will learn

- Explain how overflow behaves in the `dev` and `release` profiles.
- Choose between `checked_*`, `wrapping_*`, `saturating_*` and `overflowing_*`.
- Convert numbers with `as`, `From` and `TryFrom`, and know where `as` loses data.
- Understand how division and remainder work for negative numbers.

## Overflow

```rust,should_panic
fn add_one(x: u8) -> u8 {
    x + 1
}
println!("{}", add_one(255));
```

In the `dev` profile this program panics with `attempt to add with overflow`. In the `release` profile overflow checks are off, and the result wraps modulo 2⁸: you get 0. Neither case is undefined behavior; the release behavior is controlled by the `overflow-checks` setting of the Cargo profile.

If the overflow is visible at compile time, for example `let x: u8 = 255 + 1;`, the compiler refuses to build the program.

## Explicit methods

Every integer type has four families of methods. They behave the same in any profile:

```rust
let a: u8 = 250;
println!("{:?}", a.checked_add(10));
println!("{:?}", a.checked_add(5));
println!("{}", a.wrapping_add(10));
println!("{}", a.saturating_add(10));
println!("{:?}", a.overflowing_add(10));
```

```output
None
Some(255)
4
255
(4, true)
```

- `checked_*` returns an `Option`: `None` on overflow. Use it when overflow means bad input.
- `wrapping_*` wraps the result modulo the type's range. It is needed for hashes, checksums and pseudo-random generators.
- `saturating_*` stops at the type's bound. Handy for counters, volume, screen coordinates.
- `overflowing_*` returns the result and an overflow flag.

For code where nearly everything should wrap, there is the wrapper type `std::num::Wrapping<T>` with ordinary operators.

## Division and remainder

Integer division rounds toward zero, and the remainder `%` takes the sign of the dividend:

```rust
println!("{} {}", 7 / 2, -7 / 2);
println!("{} {}", 7 % 3, -7 % 3);
println!("{}", (-7_i32).rem_euclid(3));
```

```output
3 -3
1 -1
2
```

If you need a non-negative remainder, for example for an index into a ring buffer, use `rem_euclid`. Integer division by zero panics in any profile; `checked_div` returns `None`.

<!-- editorial: disable-next-line STY018 From и TryFrom — имена трейтов -->
## Conversions: as, From, TryFrom

`From` and `Into` are implemented only for lossless conversions: `u8` to `u32`, `i32` to `i64`, `u32` to `f64`.

```rust
let small: u8 = 200;
let wide = u32::from(small);
let also_wide: i64 = i32::MAX.into();
println!("{wide} {also_wide}");
```

```output
200 2147483647
```

If the value might not fit, use `TryFrom`. It returns a `Result`:

```rust
let big: i64 = 300;
let r = u8::try_from(big);
println!("{r:?}");
let ok = u8::try_from(42_i64);
println!("{ok:?}");
```

```output
Err(TryFromIntError(PosOverflow))
Ok(42)
```

The `as` operator always converts, silently:

```rust
println!("{}", 300_i32 as u8);
println!("{}", -1_i32 as u32);
println!("{}", 3.99_f64 as i32);
println!("{}", 1e10_f64 as i32);
println!("{}", f64::NAN as i32);
```

```output
44
4294967295
3
2147483647
0
```

When narrowing integers `as` drops the high bits, when changing sign it reinterprets the bits, and it truncates floats toward zero and saturates them at the type's bounds. None of these cases panics. So `as` fits where data loss is impossible or intended, while user input and network data call for `try_from`.

## Common mistakes

Testing the program only in debug and not noticing that in release overflow silently gives a wrong result. If overflow is possible, handle it explicitly with `checked_*`, or turn on `overflow-checks = true` in the release profile.

Subtracting unsigned numbers: `a.len() - b.len()` panics if `b` is longer. Use `a.len().saturating_sub(b.len())` or `checked_sub`, or compare the lengths first.

Writing `x as usize` for a value that may be negative. `-1_i32 as usize` gives a huge number rather than an error. Write `usize::try_from(x)`.

## Exercises

1. Write `fn average(a: u32, b: u32) -> u32` that never overflows for any values. Hint: `a / 2 + b / 2 + (a % 2 + b % 2) / 2` or `(a & b) + ((a ^ b) >> 1)`.
2. Compute the factorials from 1 to 25 in `u64` with `checked_mul` and find the first one that doesn't fit.
3. Implement an index into a ring buffer of length 8 that works correctly for an offset of −3.

## Sources

- [The Rust Programming Language, 3.2. Data Types: Integer Overflow](https://doc.rust-lang.org/book/ch03-02-data-types.html#integer-overflow)
- [The Rust Reference: Arithmetic and logical binary operators](https://doc.rust-lang.org/reference/expressions/operator-expr.html#arithmetic-and-logical-binary-operators)
- [The Rust Reference: Type cast expressions](https://doc.rust-lang.org/reference/expressions/operator-expr.html#type-cast-expressions)
- [`i32::checked_add`](https://doc.rust-lang.org/std/primitive.i32.html#method.checked_add)
