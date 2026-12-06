---
id: trait-bounds
type: lesson
title: "Trait bounds and where clauses"
level: intermediate
status: review
prerequisites: [traits]
edition: 2024
source_hash: "fe02e4cbc7db"
---

# Trait bounds and where clauses

A bound `T: Trait` tells the compiler what type `T` can do, and that's all you can do with its values inside the function. When there are several bounds, the signature no longer fits on a line, and they move into a `where` block.

## What you will learn

- Combine bounds with `+` and move them into `where`.
- Bound not only parameters but types built from them.
- Add methods only for those `T` that satisfy a bound.

## Several bounds

```rust
use std::collections::HashMap;
use std::fmt::Display;
use std::hash::Hash;

fn top<K, V>(counts: &HashMap<K, V>, n: usize) -> Vec<String>
where
    K: Display + Ord,
    V: Display + Ord,
{
    let mut items: Vec<(&K, &V)> = counts.iter().collect();
    items.sort_by(|a, b| b.1.cmp(a.1).then(a.0.cmp(b.0)));
    items.into_iter().take(n).map(|(k, v)| format!("{k}={v}")).collect()
}

fn count<T: Hash + Eq + Clone>(items: &[T]) -> HashMap<T, usize> {
    let mut map = HashMap::new();
    for item in items {
        *map.entry(item.clone()).or_insert(0) += 1;
    }
    map
}

let words = ["да", "нет", "да", "может", "нет", "да"];
println!("{:?}", top(&count(&words), 2));
```

```output
["да=3", "нет=2"]
```

`where` adds nothing to the meaning; it only improves readability. Short bounds (`T: Hash + Eq + Clone`) are convenient right in the angle brackets, long ones in `where`.

Each bound is a requirement on the caller and a permission for the function body. `count` calls `clone`, so it requires `Clone`; it puts elements into a `HashMap`, so it requires `Hash + Eq`. Extra bounds narrow the range of types the function can be called with, so add only the ones you need.

## Bounds on type expressions

On the left of the colon in `where` there can be not just a parameter but any type that contains it:

```rust
use std::fmt::Debug;

fn show_all<I>(items: I) -> String
where
    I: IntoIterator,
    I::Item: Debug,
{
    items.into_iter().map(|x| format!("{x:?}")).collect::<Vec<_>>().join(" ")
}

println!("{}", show_all(vec![1, 2, 3]));
println!("{}", show_all(["a", "b"]));
println!("{}", show_all(Some(4.5)));
```

```output
1 2 3
"a" "b"
4.5
```

`I::Item: Debug` bounds the associated item type, not the iterator itself. This way the function accepts a vector, an array, an `Option`, and anything that turns into an iterator with debuggable elements.

## Conditional methods

A bound on an `impl` block makes its methods available only for some types:

```rust
struct Pair<T> {
    a: T,
    b: T,
}

impl<T> Pair<T> {
    fn swap(self) -> Pair<T> {
        Pair { a: self.b, b: self.a }
    }
}

impl<T: PartialOrd + Copy> Pair<T> {
    fn max(&self) -> T {
        if self.a >= self.b { self.a } else { self.b }
    }
}

let p = Pair { a: 3, b: 8 }.swap();
println!("{} {} {}", p.a, p.b, p.max());

let names = Pair { a: String::from("x"), b: String::from("y") }.swap();
println!("{}", names.a);
```

```output
8 3 8
y
```

`Pair<String>` has `swap` but not `max`: `String` doesn't implement `Copy`. Trying to call `names.max()` leads to E0599 with an explanation of which bound isn't satisfied.

## Common mistakes

Putting a bound on the struct definition: `struct Cache<K: Hash + Eq, V>`. Then it has to be repeated in every `impl` and every function that mentions `Cache<K, V>`. Bounds are usually written only on the `impl` blocks and functions that need them.

Requiring `Clone` when a reference is enough. `fn print_all<T: Display>(items: &[T])` doesn't need `Clone`: the elements can be read by reference.

Writing `T: Ord + PartialOrd + Eq + PartialEq`. `Ord` already requires the other three through supertraits, so `T: Ord` is enough.

## Exercises

1. Write `fn dedup_sorted<T: Ord + Clone>(items: &[T]) -> Vec<T>` and check whether you can drop `Clone` by returning `Vec<&T>`.
2. Rewrite `top` so it accepts any `IntoIterator<Item = (K, V)>`, not only a `HashMap`.
3. Add a method `fn describe(&self) -> String` to `Pair<T>` that is available only when `T: Display`.

## Sources

- [The Rust Programming Language, 10.2. Traits as Parameters](https://doc.rust-lang.org/book/ch10-02-traits.html#traits-as-parameters)
- [The Rust Reference: Trait and lifetime bounds](https://doc.rust-lang.org/reference/trait-bounds.html)
- [Rust by Example: Where clauses](https://doc.rust-lang.org/rust-by-example/generics/where.html)
