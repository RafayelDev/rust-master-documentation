---
id: move-copy-clone
type: lesson
title: "Move, Copy and Clone"
level: beginner
status: review
prerequisites: [ownership-rules]
edition: 2024
source_hash: "a3e26428f657"
---

# Move, Copy and Clone

The assignment `let b = a;` in Rust does one of two things. If the type implements `Copy`, the value is copied and both variables are valid. If not, the value is moved, and `a` can no longer be used. To get an independent copy of a value that isn't `Copy`, you call `clone()`, and that operation is always visible in the code.

## What you will learn

- Tell whether a value is moved or copied on assignment, when passed to a function and when returned.
- Explain the difference between `Copy` and `Clone`, and why `String` can't be `Copy`.
- Implement `Copy` and `Clone` for your own types with `derive`.
- Move values out of struct fields and collection elements.

## Move

```rust,compile_fail,E0382
let names = vec![String::from("Ann"), String::from("Bob")];
let moved = names;
println!("{}", names.len());
```

After `let moved = names;` the vector's owner is `moved`. Physically three words on the stack were copied (pointer, length, capacity), and the buffer on the heap stayed where it was. The compiler treats `names` as invalid, so there will be no double free.

A move happens wherever a value is handed over: on assignment, when an argument is passed to a function, when a value is returned, when a `move` closure captures it, when it is put into a collection.

## Copy

A type with the `Copy` trait is copied bit by bit, and the original variable stays valid:

```rust
let a = 42;
let b = a;
let p = (1.5, true);
let q = p;
println!("{a} {b} {p:?} {q:?}");
```

```output
42 42 (1.5, true) (1.5, true)
```

`Copy` is implemented by all numbers, `bool`, `char`, shared references `&T`, and tuples and arrays of `Copy` types. A mutable reference `&mut T` is not `Copy`: two copies would break the rule of a single mutable reference.

A type can be `Copy` only if a bitwise copy is safe and all its fields are `Copy` too. `String` and `Vec` can't be `Copy`: copying the pointer would lead to a double free. A type that implements `Drop` can't be `Copy` either.

## Clone

`Clone` is explicit copying. For `String` and `Vec`, `clone()` allocates a new buffer on the heap and copies the data into it:

```rust
let original = vec![1, 2, 3];
let mut copy = original.clone();
copy.push(4);
println!("{original:?} {copy:?}");
```

```output
[1, 2, 3] [1, 2, 3, 4]
```

Changes to the copy don't touch the original. The cost of `clone()` depends on the type: for `Rc<T>` it is a counter increment, for `Vec<String>` it is an allocation for the vector and for every string.

Every `Copy` type must also implement `Clone`, but not the other way round. The difference is who decides: `Copy` happens implicitly, `clone()` is written by hand, and expensive copying is always visible in the code.

## Your own types

```rust
#[derive(Debug, Clone, Copy, PartialEq)]
struct Point {
    x: f64,
    y: f64,
}

#[derive(Debug, Clone)]
struct Track {
    title: String,
    points: Vec<Point>,
}

let start = Point { x: 0.0, y: 0.0 };
let same = start;
let route = Track { title: "утро".into(), points: vec![start, same] };
let backup = route.clone();
println!("{} {} {}", route.points.len(), backup.title, start == same);
```

```output
2 утро true
```

`Point` consists of two `f64`, so it can get `Copy`. `Track` contains a `String` and a `Vec`, so only `Clone`. Adding `Copy` to small all-numeric types is common practice. For types that may grow, add `Copy` with care: if a `String` field appears later, you'll have to remove `Copy`, and that breaks the code of every user of the type.

## Moving out of a field and out of a collection

A field can be moved out of a struct if the struct as a whole is no longer needed:

```rust
struct Request {
    url: String,
    body: String,
}

let req = Request { url: "/api".into(), body: "{}".into() };
let url = req.url;
println!("{url} {}", req.body);
```

```output
/api {}
```

After `req.url` is moved, `req` can't be used as a whole, but the remaining fields are still available. This is called a partial move.

You can't move out of a vector by index: `let s = v[0];` for a `Vec<String>` gives error E0507, because it would leave a hole in place of the element. There are methods for this: `v.remove(0)` and `v.swap_remove(0)` take the element out, `std::mem::take(&mut v[0])` takes the value and leaves an empty string in its place, `v.into_iter()` hands out all elements one by one.

## Common mistakes

Using a variable after passing it to a function. If the function doesn't need ownership, take a reference. If it does, and the caller still needs the value, call `clone()` explicitly at the call site.

Putting `.clone()` everywhere the compiler reports E0382. Every needless `clone()` of a string or vector is an allocation and a copy. First check whether a reference would do.

Trying to move an element out of a vector by index:

```rust,compile_fail,E0507
let v = vec![String::from("a"), String::from("b")];
let first = v[0];
println!("{first}");
```

Take a reference `&v[0]`, clone `v[0].clone()`, or take the element out with `remove`.

## Exercises

1. Decide for each type whether it is `Copy`: `(i32, &str)`, `[String; 2]`, `&mut i32`, `Option<u8>`, `Option<String>`.
2. Write `fn longest(words: Vec<String>) -> String` that returns the longest word without calling `clone()`.
3. Declare a struct `Rgb(u8, u8, u8)` with `Copy` and a struct `Palette` with a `Vec<Rgb>`. Which traits can be derived for `Palette`?

## Sources

- [The Rust Programming Language, 4.1. What Is Ownership?](https://doc.rust-lang.org/book/ch04-01-what-is-ownership.html)
- [`std::marker::Copy`](https://doc.rust-lang.org/std/marker/trait.Copy.html)
- [`std::clone::Clone`](https://doc.rust-lang.org/std/clone/trait.Clone.html)
- [`std::mem::take`](https://doc.rust-lang.org/std/mem/fn.take.html)
