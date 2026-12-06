---
id: generics
type: lesson
title: "Generics"
level: beginner
status: review
prerequisites: [structs, enums, functions]
edition: 2024
source_hash: "510eebf0b467"
---

# Generics

A function that finds the largest element in a `&[i32]` and a function that does the same for a `&[f64]` differ only in the type. A generic parameter `T` lets you write it once. You have already used generic types: `Vec<T>`, `Option<T>`, `HashMap<K, V>`.

## What you will learn

- Declare generic functions, structs, enums and methods.
- Understand why a generic function almost always needs a bound on `T`.
- Specify the type explicitly with the turbofish `::<>` when the compiler can't infer it.

## A generic function

```rust
fn largest<T: PartialOrd>(items: &[T]) -> Option<&T> {
    let mut best = items.first()?;
    for item in items {
        if item > best {
            best = item;
        }
    }
    Some(best)
}

println!("{:?}", largest(&[3, 7, 2]));
println!("{:?}", largest(&[1.5, -0.5]));
println!("{:?}", largest(&["груша", "яблоко", "айва"]));
println!("{:?}", largest::<u8>(&[]));
```

```output
Some(7)
Some(1.5)
Some("яблоко")
None
```

`<T: PartialOrd>` declares a type parameter and requires that values of `T` can be compared. Without this bound the compiler won't let you write `item > best`: it knows nothing about an arbitrary `T` except that it's some type. Bounds are covered in detail in the lesson [Trait bounds and where clauses](03-trait-bounds.en.md).

In the last call the slice is empty and `T` can't be inferred from it. Writing `largest::<u8>` sets the type explicitly; the `::<>` syntax is called the turbofish.

## Generic structs and enums

```rust
#[derive(Debug)]
struct Range<T> {
    start: T,
    end: T,
}

impl<T: PartialOrd + Copy> Range<T> {
    fn contains(&self, value: T) -> bool {
        self.start <= value && value < self.end
    }
}

impl Range<f64> {
    fn length(&self) -> f64 {
        self.end - self.start
    }
}

let hours = Range { start: 9, end: 18 };
let temp = Range { start: -5.0, end: 12.5 };
println!("{} {}", hours.contains(18), temp.contains(0.0));
println!("{}", temp.length());
```

```output
false true
17.5
```

`impl<T> Range<T>` declares methods for every `T` that satisfies the bounds. `impl Range<f64>` is for one concrete type only: `Range<i32>` has no `length` method.

Both fields of `Range<T>` have the same type. `Range { start: 1, end: 2.0 }` won't compile. If you need different types, declare two parameters: `struct Pair<A, B> { a: A, b: B }`.

Enums are made generic the same way. `Option<T>` and `Result<T, E>` from the standard library are ordinary generic enums:

```rust
enum Tree<T> {
    Leaf(T),
    Node(Box<Tree<T>>, Box<Tree<T>>),
}

fn sum(tree: &Tree<i32>) -> i32 {
    match tree {
        Tree::Leaf(v) => *v,
        Tree::Node(l, r) => sum(l) + sum(r),
    }
}

let t = Tree::Node(Box::new(Tree::Leaf(1)), Box::new(Tree::Node(Box::new(Tree::Leaf(2)), Box::new(Tree::Leaf(3)))));
println!("{}", sum(&t));
```

```output
6
```

## What it costs

Generic code is no slower than code written by hand. The compiler creates a separate copy of the function for each set of types it's called with; this process is called monomorphization. The call `largest(&[3, 7, 2])` works with `i32` directly, without runtime type checks. On the other hand, compile time and binary size grow with the number of copies. More in the lesson [Monomorphization and dynamic dispatch](../09-MEMORY-AND-INTERNALS/03-monomorphization-and-dispatch.en.md).

## Common mistakes

Writing a generic function without bounds and being surprised by E0369 (`binary operation > cannot be applied to type T`) or E0599 (no method). The compiler suggests which trait to add to `T`.

Making something generic that is used with one type. A parameter `T` is worth introducing when there are at least two real type arguments.

Confusing `impl<T> Foo<T>` with `impl Foo<T>`. In the second case `T` must be a concrete type with that name, and the compiler reports E0412.

## Exercises

1. Write `fn min_max<T: PartialOrd + Copy>(items: &[T]) -> Option<(T, T)>`.
2. Declare `struct Stack<T>` with `push`, `pop` and `peek` methods on top of `Vec<T>`.
3. Add a method `fn sum(&self) -> i64` available only on `Stack<i64>`.

## Sources

- [The Rust Programming Language, 10.1. Generic Data Types](https://doc.rust-lang.org/book/ch10-01-syntax.html)
- [Rust by Example: Generics](https://doc.rust-lang.org/rust-by-example/generics.html)
- [The Rust Reference: Generic parameters](https://doc.rust-lang.org/reference/items/generics.html)
