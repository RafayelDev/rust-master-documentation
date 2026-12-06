---
id: exercises-traits
type: exercise
title: "Exercises: generics and traits"
level: intermediate
status: review
edition: 2024
source_hash: "c8a07ade1a2a"
---

# Exercises: generics and traits

Tasks for the chapter ["Generics and traits"](../../07-GENERICS-AND-TRAITS/README.en.md): generic functions and structs, bounds, standard traits, trait objects, iterators. In each task, first decide where you need static dispatch and where dynamic.

## Tasks

### 1. A generic minimum and maximum

```rust
fn min_max<T: PartialOrd + Copy>(items: &[T]) -> Option<(T, T)> {
    todo!()
}
```

In a single pass the function returns the smallest and largest elements, or `None` for an empty slice.

Done when: the function works for `i32`, `f64` and `char` unchanged, and you can explain why `PartialOrd` is needed here rather than `Ord`, and what to do if the elements aren't `Copy`.

### 2. A trait for shapes

Describe a `Shape` trait with the methods `area(&self) -> f64` and `name(&self) -> String`, and implement it for `Circle` and `Rect`. Sum the areas of shapes from a `Vec<Box<dyn Shape>>`. Then add a default method `describe` that returns a string like `круг: 3.14`.

Done when: a new shape can be added without changing the summing function, and `describe` is implemented only in the trait.

### 3. Type-safe units

Make the types `Meters(f64)` and `Seconds(f64)`. Implement `Add` for `Meters + Meters` and `Div<Seconds>` for `Meters`, returning `MetersPerSecond(f64)`. Implement `Display` for all three.

Done when: `Meters(100.0) / Seconds(9.58)` prints as `10.44 м/с`, and `Meters(1.0) + Seconds(1.0)` doesn't compile.

### 4. Your own iterator

```rust
struct Countdown {
    from: u32,
}
```

Implement `Iterator` for `Countdown`: it yields the numbers from `from` down to 1. Then, without adding new methods, get from it the sum of even numbers for `from = 10` and a vector of the squares of the first three elements.

Done when: you implemented only `next`, and `sum`, `filter`, `map` and `take` came for free. Explain where they came from.

### 5. From and TryFrom

For a `Percent(u8)` type with values from 0 to 100, implement `TryFrom<i32>` with an error for out-of-range values, and `From<Percent> for f64` (50 → 0.5).

Done when: `Percent::try_from(150)` returns an error, `let p: Percent = 42.try_into()?` works, and `f64::from(p)` gives `0.42`.

## Sources

- [The Rust Programming Language, chapter 10](https://doc.rust-lang.org/book/ch10-00-generics.html)
- [The Rust Programming Language, chapter 18: trait objects](https://doc.rust-lang.org/book/ch18-02-trait-objects.html)
- [`std::ops` documentation](https://doc.rust-lang.org/std/ops/index.html)
