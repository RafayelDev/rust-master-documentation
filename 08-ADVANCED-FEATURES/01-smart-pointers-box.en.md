---
id: smart-pointers-box
type: lesson
title: "Box<T> and recursive types"
level: intermediate
status: review
prerequisites: [stack-and-heap, enums]
edition: 2024
source_hash: "871b580e5d17"
---

# `Box<T>` and recursive types

`Box<T>` puts a value on the heap and owns it: when the `Box` goes out of scope, the value is destroyed and the memory is freed. The `Box` itself is a single pointer. It's used in three cases: for recursive types, for trait objects, and to avoid copying a large value on a move.

## What you will learn

- Create values on the heap with `Box::new` and work with them like ordinary values.
- Declare recursive types: lists, trees, expressions.
- Understand what the `Deref` and `Drop` traits do to turn `Box` into a smart pointer.

## A recursive type

An enum that contains itself has infinite size, and the compiler won't accept it:

```rust,compile_fail,E0072
enum Expr {
    Num(f64),
    Add(Expr, Expr),
}
```

`Box` breaks the recursion: instead of a nested `Expr`, a fixed-size pointer is stored.

```rust
enum Expr {
    Num(f64),
    Add(Box<Expr>, Box<Expr>),
    Mul(Box<Expr>, Box<Expr>),
    Neg(Box<Expr>),
}

use Expr::*;

fn eval(e: &Expr) -> f64 {
    match e {
        Num(n) => *n,
        Add(a, b) => eval(a) + eval(b),
        Mul(a, b) => eval(a) * eval(b),
        Neg(a) => -eval(a),
    }
}

fn show(e: &Expr) -> String {
    match e {
        Num(n) => n.to_string(),
        Add(a, b) => format!("({} + {})", show(a), show(b)),
        Mul(a, b) => format!("{} * {}", show(a), show(b)),
        Neg(a) => format!("-{}", show(a)),
    }
}

// 2 * (3 + -1)
let e = Mul(Box::new(Num(2.0)), Box::new(Add(Box::new(Num(3.0)), Box::new(Neg(Box::new(Num(1.0)))))));
println!("{} = {}", show(&e), eval(&e));
println!("{}", size_of::<Expr>());
```

```output
2 * (3 + -1) = 4
24
```

`Expr` is 24 bytes on a 64-bit platform: the largest variant holds two 8-byte pointers, and the discriminant with alignment takes another 8. The depth of the tree doesn't affect the size.

`eval(a)` takes a `&Expr`, while `a` has type `&Box<Expr>`. The compiler converts one into the other through `Deref`; this is called deref coercion.

## Deref and Drop

`Box<T>` implements `Deref<Target = T>`, so `*b` gives a `T`, and `T`'s methods can be called directly on the `Box`. `Drop` frees the memory. Your own wrapper type can do the same:

```rust
use std::ops::Deref;

struct Logged<T: std::fmt::Debug> {
    value: T,
}

impl<T: std::fmt::Debug> Deref for Logged<T> {
    type Target = T;
    fn deref(&self) -> &T {
        &self.value
    }
}

impl<T: std::fmt::Debug> Drop for Logged<T> {
    fn drop(&mut self) {
        println!("освобождаю {:?}", self.value);
    }
}

{
    let name = Logged { value: String::from("отчёт") };
    println!("длина {}", name.len());
    let b = Box::new(5);
    println!("{}", *b + 1);
}
println!("конец блока");
```

```output
длина 10
6
освобождаю "отчёт"
конец блока
```

`name.len()` found the `String::len` method through `Deref`. The length is 10 because the string is stored in UTF-8 and each Cyrillic letter takes two bytes.

## Large values and trait objects

A move copies the value byte by byte. For a megabyte array that's noticeable, while for a `Box<[u8; 1_000_000]>` only the pointer moves. The second common case is `Box<dyn Trait>`, covered in the lesson [Trait objects and dyn](../07-GENERICS-AND-TRAITS/07-trait-objects.en.md).

Note that `Box::new([0u8; 1_000_000])` in a debug build may first create the array on the stack and then copy it to the heap. For very large buffers, `vec![0u8; n].into_boxed_slice()` is more reliable.

## Common mistakes

Wrapping everything in a `Box` out of habit from languages where objects live on the heap. In Rust values live on the stack by default, and a `Box` is needed only for one of the reasons above.

Writing `Box<Vec<T>>`. A `Vec` already stores its data on the heap; the extra `Box` adds a second pointer indirection.

Expecting recursive dropping of a long list to always be safe. `Drop` for a list of a million `Box` nodes is called recursively and can overflow the stack. In such cases you write your own `Drop` with a loop.

## Exercises

1. Add a `Div` variant to `Expr` and make `eval` return `Option<f64>` so that division by zero gives `None`.
2. Declare a binary search tree `enum Tree { Leaf, Node(Box<Tree>, i32, Box<Tree>) }` with `insert` and `contains` methods.
3. Implement `Drop` with a loop for a singly linked list and test it on a list of a million elements.

## Sources

- [The Rust Programming Language, 15.1. Using Box<T> to Point to Data on the Heap](https://doc.rust-lang.org/book/ch15-01-box.html)
- [The Rust Programming Language, 15.2. Treating Smart Pointers Like Regular References with Deref](https://doc.rust-lang.org/book/ch15-02-deref.html)
- [`std::boxed::Box`](https://doc.rust-lang.org/std/boxed/struct.Box.html)
- [Learning Rust With Entirely Too Many Linked Lists](https://rust-unofficial.github.io/too-many-lists/)
