---
id: compound-types
type: lesson
title: "Tuples and arrays"
level: beginner
status: review
prerequisites: [scalar-types]
edition: 2024
source_hash: "9992b864d9a0"
---

# Tuples and arrays

A tuple groups several values of different types, an array groups several values of one type. Both have a fixed size known at compile time and are stored entirely where they are declared, usually on the stack. If the number of elements changes at run time, you need a vector, `Vec<T>`; it has its own lesson in chapter 05.

## What you will learn

- Create tuples, access their fields and destructure them with `let`.
- Return several values from a function.
- Create arrays, iterate over them and understand when indexing panics.

## Tuples

```rust
let pixel: (u32, u32, &str) = (640, 480, "red");
println!("{} {} {}", pixel.0, pixel.1, pixel.2);

let (x, y, color) = pixel;
println!("{color} в точке ({x}, {y})");
```

```output
640 480 red
red в точке (640, 480)
```

Tuple fields are accessed by number with a dot: `pixel.0`. Destructuring with `let (x, y, color)` spreads the tuple into variables. Unneeded fields are skipped with an underscore: `let (x, _, _) = pixel;`.

Most often a tuple is used to return several values from a function without declaring a struct for it:

```rust
fn min_max(values: &[i32]) -> (i32, i32) {
    let mut lo = values[0];
    let mut hi = values[0];
    for &v in values {
        lo = lo.min(v);
        hi = hi.max(v);
    }
    (lo, hi)
}

let (lo, hi) = min_max(&[4, -2, 9, 0]);
println!("{lo}..{hi}");
```

```output
-2..9
```

Once the fields carry meaning that needs explaining, replace the tuple with a struct with named fields: `result.0` reads worse than `result.min`.

The empty tuple `()` is called unit. It is the value returned by functions that return nothing and by expressions such as assignment.

## Arrays

```rust
let primes = [2, 3, 5, 7, 11];
let zeros = [0u8; 4];
println!("{} {:?}", primes.len(), zeros);

let mut total = 0;
for p in primes {
    total += p;
}
println!("{total} {}", primes[2]);
```

```output
5 [0, 0, 0, 0]
28 5
```

An array type is written `[T; N]`: `primes` has type `[i32; 5]`. The length is part of the type, so `[i32; 5]` and `[i32; 6]` are different types. `[0u8; 4]` creates an array of four identical elements.

Indexing checks bounds. If the index is known at compile time and is out of range, the program doesn't compile. If it is computed at run time, an out-of-bounds access causes a panic, not a read of someone else's memory:

```rust,should_panic
let data = [10, 20, 30];
let i = data.len();
println!("{}", data[i]);
```

When going out of bounds is a normal situation rather than a bug, use `get`. It returns an `Option`:

```rust
let data = [10, 20, 30];
println!("{:?} {:?}", data.get(1), data.get(7));
```

```output
Some(20) None
```

Arrays are most often passed to functions as a slice `&[T]`: such a function accepts an array of any length and a vector. Slices have their own lesson, Slices, in the chapter [Ownership system](../04-OWNERSHIP-SYSTEM/README.en.md).

## Common mistakes

Trying to add an element to an array. An array has no `push`: its size is fixed. If the size changes, use a `Vec`.

Passing a large array by value. A `[u8; 1_000_000]` is copied entirely on every pass, and a thread's stack is only a few megabytes by default. Pass `&[u8]`, or keep such data in a `Vec` or a `Box`.

Indexing an array with an `i32` variable. The index must be a `usize`, just as for a vector.

## Exercises

1. Write a function that takes a tuple `(f64, f64)` with a point's coordinates and returns the distance to the origin.
2. Create an array of the 12 months with the number of days in each and add them up in a loop.
3. Rewrite `min_max` so that for an empty slice it returns `None` instead of panicking.

## Sources

- [The Rust Programming Language, 3.2. Data Types: Compound Types](https://doc.rust-lang.org/book/ch03-02-data-types.html#compound-types)
- [The Rust Reference: Tuple types](https://doc.rust-lang.org/reference/types/tuple.html)
- [The Rust Reference: Array types](https://doc.rust-lang.org/reference/types/array.html)
