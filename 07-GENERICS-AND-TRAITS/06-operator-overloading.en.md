---
id: operator-overloading
type: lesson
title: "Operator overloading"
level: intermediate
status: review
prerequisites: [traits, standard-traits]
edition: 2024
source_hash: "6bcf7a0e8682"
---

# Operator overloading

`a + b` in Rust is a call to `Add::add(a, b)`. By implementing a trait from `std::ops` for your type you get the operator: vectors add with `+`, matrices are indexed with `m[(i, j)]`. You can't create new operators, only give meaning to existing ones.

## What you will learn

- Implement arithmetic operators and their compound forms (`+=`).
- Implement an operator for references so the operands aren't moved.
- Overload indexing and unary minus.

## Add and AddAssign

```rust
use std::ops::{Add, AddAssign, Mul};

#[derive(Debug, Clone, Copy, PartialEq)]
struct Vec2 {
    x: f64,
    y: f64,
}

impl Add for Vec2 {
    type Output = Vec2;
    fn add(self, rhs: Vec2) -> Vec2 {
        Vec2 { x: self.x + rhs.x, y: self.y + rhs.y }
    }
}

impl AddAssign for Vec2 {
    fn add_assign(&mut self, rhs: Vec2) {
        self.x += rhs.x;
        self.y += rhs.y;
    }
}

impl Mul<f64> for Vec2 {
    type Output = Vec2;
    fn mul(self, k: f64) -> Vec2 {
        Vec2 { x: self.x * k, y: self.y * k }
    }
}

let mut pos = Vec2 { x: 0.0, y: 0.0 };
let vel = Vec2 { x: 1.5, y: -0.5 };
pos += vel * 2.0;
println!("{:?}", pos + vel);
```

```output
Vec2 { x: 4.5, y: -1.5 }
```

The associated type `Output` is the type of the result. It doesn't have to match the operand types: `Mul<f64> for Vec2` multiplies a vector by a number. The reverse order, `2.0 * vel`, needs a separate implementation of `Mul<Vec2> for f64`.

`Vec2` implements `Copy`, so `vel` can be used after the addition. For types without `Copy` things are different.

## Operators for references

`Add::add` takes its operands by value. For a type with heap data, `a + b` moves both operands:

```rust
use std::ops::Add;

#[derive(Debug)]
struct Poly(Vec<i64>);

impl Add for &Poly {
    type Output = Poly;
    fn add(self, rhs: &Poly) -> Poly {
        let n = self.0.len().max(rhs.0.len());
        let get = |p: &Poly, i: usize| p.0.get(i).copied().unwrap_or(0);
        Poly((0..n).map(|i| get(self, i) + get(rhs, i)).collect())
    }
}

let p = Poly(vec![1, 2, 3]);
let q = Poly(vec![10, 20]);
let r = &p + &q;
println!("{r:?} {p:?}");
```

```output
Poly([11, 22, 3]) Poly([1, 2, 3])
```

An implementation for `&Poly` lets you write `&p + &q`, and `p` stays available. The standard library does the same: `String` has `Add<&str>`, and numeric types implement operators for all four combinations of values and references.

## Index and Neg

```rust
use std::ops::{Index, IndexMut, Neg};

struct Grid {
    w: usize,
    cells: Vec<i32>,
}

impl Index<(usize, usize)> for Grid {
    type Output = i32;
    fn index(&self, (row, col): (usize, usize)) -> &i32 {
        &self.cells[row * self.w + col]
    }
}

impl IndexMut<(usize, usize)> for Grid {
    fn index_mut(&mut self, (row, col): (usize, usize)) -> &mut i32 {
        &mut self.cells[row * self.w + col]
    }
}

#[derive(Debug, Clone, Copy)]
struct Money(i64);

impl Neg for Money {
    type Output = Money;
    fn neg(self) -> Money {
        Money(-self.0)
    }
}

let mut g = Grid { w: 3, cells: vec![0; 6] };
g[(1, 2)] = 7;
println!("{} {}", g[(1, 2)], g.cells[5]);
println!("{:?}", -Money(150));
```

```output
7 7
Money(-150)
```

`Index` returns a reference, not a value: `g[(1, 2)]` is dereferenced automatically. Going out of bounds here panics in `Vec`, just as with the standard collections.

## What can't be overloaded

`&&`, `||`, `=` and `.` can't be overloaded. The comparisons `==` and `<` go through `PartialEq` and `PartialOrd` from the lesson [Standard traits](04-standard-traits.en.md), not through `std::ops`. The `?` operator is governed by the `Try` trait, which is still unstable.

## Common mistakes

Giving an operator a non-obvious meaning. `+` for joining paths or `*` for a Cartesian product will surprise the reader; a named method is clearer.

Implementing `Add` only for values on a type without `Copy`. Then every `a + b` destroys `a` and `b`, and the user has to sprinkle `.clone()` around.

Forgetting `AddAssign`. Without it, `a += b` doesn't compile even if `Add` exists: Rust doesn't derive one from the other.

## Exercises

1. Implement `Sub` and `Neg` for `Vec2`.
2. Add `Mul<Vec2> for f64` so that `2.0 * v` works.
3. Implement `Add<&Poly> for Poly`, reusing the left operand's memory.

## Sources

- [The Rust Programming Language, 20.2. Advanced Traits: Default Generic Type Parameters and Operator Overloading](https://doc.rust-lang.org/book/ch20-02-advanced-traits.html#default-generic-type-parameters-and-operator-overloading)
- [`std::ops`](https://doc.rust-lang.org/std/ops/index.html)
- [Rust by Example: Operator Overloading](https://doc.rust-lang.org/rust-by-example/trait/ops.html)
