---
id: traits
type: lesson
title: "Traits"
level: beginner
status: review
prerequisites: [generics, methods-and-impl]
edition: 2024
source_hash: "d8a7cc8fd960"
---

# Traits

A trait describes a set of methods a type promises to provide. `Display` promises that a value can be formatted for a person, `Iterator` that elements can be taken out of a value one by one. A function that takes "any type with `Display`" works with numbers and with your own structs alike.

## What you will learn

- Declare a trait and implement it for your types.
- Give a method a default implementation.
- Accept any type implementing a trait in a function: `impl Trait` and a generic parameter.
- Return `impl Trait`.

## Declaring and implementing

```rust
trait Shape {
    fn area(&self) -> f64;
    fn name(&self) -> String {
        String::from("фигура")
    }
}

struct Circle {
    r: f64,
}

struct Rect {
    w: f64,
    h: f64,
}

impl Shape for Circle {
    fn area(&self) -> f64 {
        std::f64::consts::PI * self.r * self.r
    }
    fn name(&self) -> String {
        format!("круг r={}", self.r)
    }
}

impl Shape for Rect {
    fn area(&self) -> f64 {
        self.w * self.h
    }
}

fn describe(s: &impl Shape) -> String {
    format!("{}: {:.2}", s.name(), s.area())
}

println!("{}", describe(&Circle { r: 1.0 }));
println!("{}", describe(&Rect { w: 2.0, h: 3.5 }));
```

```output
круг r=1: 3.14
фигура: 7.00
```

`Rect` doesn't implement `name`, so it uses the default version. A default method can call other methods of the trait, even ones without an implementation: by the time it's called, the type must provide them.

## A trait as a parameter

`&impl Shape` is shorthand for a generic parameter with a bound. These two signatures are equivalent:

```rust
trait Shape {
    fn area(&self) -> f64;
}

fn total_a(a: &impl Shape, b: &impl Shape) -> f64 {
    a.area() + b.area()
}

fn total_b<T: Shape, U: Shape>(a: &T, b: &U) -> f64 {
    a.area() + b.area()
}
```

The full form is needed when two parameters must have the same type (`fn same<T: Shape>(a: &T, b: &T)`) or when the type has to be given at the call site with `::<>`.

## Returning impl Trait

```rust
fn evens(limit: u32) -> impl Iterator<Item = u32> {
    (0..limit).filter(|n| n % 2 == 0)
}

let v: Vec<u32> = evens(10).collect();
println!("{v:?}");
```

```output
[0, 2, 4, 6, 8]
```

The real return type is `Filter<Range<u32>, {closure}>`, and you can't write it by name: a closure has no name. `impl Iterator<Item = u32>` tells the caller "this is some iterator over `u32`" and hides the rest. The function still returns one concrete type: you can't return different iterators from different branches (error E0308). That needs trait objects, covered in the lesson [Trait objects and dyn](07-trait-objects.en.md).

## Implementing foreign traits

Most often you implement standard traits rather than your own:

```rust
use std::fmt;

struct Celsius(f64);

impl fmt::Display for Celsius {
    fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        write!(f, "{:.1} °C", self.0)
    }
}

let t = Celsius(21.456);
println!("{t}");
let s = t.to_string();
println!("{}", s.len());
```

```output
21.5 °C
8
```

By implementing `Display`, the type gets `to_string()` for free: the standard library has a blanket implementation of `ToString` for all types with `Display`. Blanket implementations are covered in the lesson [GATs, supertraits and blanket implementations](12-advanced-traits.en.md).

The string `"21.5 °C"` takes 8 bytes, not 7: the degree sign is encoded as two bytes in UTF-8.

## A restriction: the orphan rule

You can implement a trait for a type only if the trait or the type is declared in your crate. `impl Display for Vec<i32>` won't compile (E0117): neither `Display` nor `Vec` is yours. The workaround is to wrap the foreign type in your own struct. Details are in the lesson [Coherence and the orphan rule](11-coherence-and-orphan-rule.en.md).

## Common mistakes

Calling a trait method without importing the trait. If the trait is declared in another module, you need `use module::Shape`, otherwise the compiler reports E0599 and suggests what to import.

Making a trait for a single type "for the future". A trait pays off when there are at least two implementations, a test one included.

Putting too many methods in a trait. Small traits are easier to implement and combine: `Read` and `Write` are separate in the standard library.

## Exercises

1. Add a `perimeter` method to `Shape` and implement it for `Circle` and `Rect`.
2. Write a function `fn largest_area(shapes: &[Rect]) -> Option<&Rect>`, then make it generic over any `Shape`.
3. Implement `Display` for `Rect` in the format `2×3.5`.

## Sources

- [The Rust Programming Language, 10.2. Traits](https://doc.rust-lang.org/book/ch10-02-traits.html)
- [Rust by Example: Traits](https://doc.rust-lang.org/rust-by-example/trait.html)
- [The Rust Reference: Traits](https://doc.rust-lang.org/reference/items/traits.html)
