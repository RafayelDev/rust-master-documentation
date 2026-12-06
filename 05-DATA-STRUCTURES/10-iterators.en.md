---
id: iterators
type: lesson
title: "Iterators"
level: beginner
status: review
prerequisites: [vec, option]
edition: 2024
source_hash: "d6ab60834997"
---

# Iterators

An iterator is a value that yields elements one at a time through the `next` method. A chain like `orders.iter().filter(...).map(...).sum()` reads as a description of the task, and compiles to the same loop you would write by hand. In idiomatic Rust iterators are more common than index loops.

## What you will learn

- Tell `iter`, `iter_mut` and `into_iter` apart.
- Build chains of adapters (`map`, `filter`, `enumerate`, `zip`, `take`) and consumers (`sum`, `collect`, `fold`, `find`, `any`).
- Understand iterator laziness.
- Collect a result into the collection you need with `collect`.

## The Iterator trait

An iterator is any type that implements the `Iterator` trait with its single required method:

```rust
let v = vec![10, 20];
let mut it = v.iter();
println!("{:?}", it.next());
println!("{:?}", it.next());
println!("{:?}", it.next());
```

```output
Some(10)
Some(20)
None
```

`next` returns `Some(element)` while there are elements and `None` when they run out. A `for` loop calls `next` for you. The dozens of other trait methods (`map`, `filter`, `sum`) are implemented on top of `next`.

## Three ways to get an iterator

| Call | Element type | What happens to the collection |
|---|---|---|
| `v.iter()` | `&T` | stays with its owner, read only |
| `v.iter_mut()` | `&mut T` | elements can be changed in place |
| `v.into_iter()` | `T` | the collection is moved and taken apart |

`for x in &v` is the same as `for x in v.iter()`, `for x in &mut v` as `v.iter_mut()`, and `for x in v` as `v.into_iter()`.

## Adapters and consumers

```rust
struct Order {
    customer: &'static str,
    amount: u32,
    paid: bool,
}

let orders = vec![
    Order { customer: "ann", amount: 120, paid: true },
    Order { customer: "bob", amount: 80, paid: false },
    Order { customer: "ann", amount: 45, paid: true },
    Order { customer: "cid", amount: 300, paid: true },
];

let revenue: u32 = orders.iter().filter(|o| o.paid).map(|o| o.amount).sum();
let big: Vec<&str> = orders.iter().filter(|o| o.amount > 100).map(|o| o.customer).collect();
let has_unpaid = orders.iter().any(|o| !o.paid);
let first_cid = orders.iter().position(|o| o.customer == "cid");
let max = orders.iter().max_by_key(|o| o.amount).map(|o| o.customer);

println!("{revenue} {big:?} {has_unpaid} {first_cid:?} {max:?}");
```

```output
465 ["ann", "cid"] true Some(3) Some("cid")
```

Adapters (`filter`, `map`, `enumerate`, `skip`, `take`, `zip`, `chain`, `rev`, `flat_map`) turn an iterator into another iterator. Consumers (`sum`, `count`, `collect`, `fold`, `min`, `max`, `find`, `any`, `all`, `position`) walk the iterator and produce a result.

## Laziness

Adapters do nothing until the result is demanded:

```rust
let v = vec![1, 2, 3, 4, 5, 6];
let lazy = v.iter().map(|x| {
    println!("обрабатываю {x}");
    x * 10
});
println!("цепочка создана");
let firsts: Vec<i32> = lazy.take(2).collect();
println!("{firsts:?}");
```

```output
цепочка создана
обрабатываю 1
обрабатываю 2
[10, 20]
```

Creating the chain doesn't call the closure. Elements are processed one by one, and `take(2)` stops processing after the second. That's why iterators work with infinite sequences too: `(1..).map(|n| n * n).take_while(|&q| q < 50)`. If you forget to consume a chain, the compiler warns `unused_must_use`: `iterators are lazy and do nothing unless consumed`.

## collect

`collect` gathers elements into any collection, whose type you have to specify:

```rust
use std::collections::{HashMap, HashSet};

let words = ["apple", "avocado", "banana", "blueberry", "cherry"];
let lens: Vec<usize> = words.iter().map(|w| w.len()).collect();
let initials: HashSet<char> = words.iter().filter_map(|w| w.chars().next()).collect();
let index: HashMap<&str, usize> = words.iter().enumerate().map(|(i, w)| (*w, i)).collect();
let joined: String = words.iter().map(|w| &w[..1]).collect();

let mut sorted_initials: Vec<_> = initials.into_iter().collect();
sorted_initials.sort();
println!("{lens:?} {sorted_initials:?} {} {joined}", index["banana"]);

let parsed: Result<Vec<i32>, _> = ["1", "2", "x"].iter().map(|s| s.parse::<i32>()).collect();
println!("{}", parsed.is_err());
```

```output
[5, 7, 6, 9, 6] ['a', 'b', 'c'] 2 aabbc
true
```

The last example matters: an iterator of `Result` values collects into a `Result<Vec<_>, _>` holding either all values or the first error. The same works for `Option`.

## Performance

After optimization an iterator chain usually compiles to the same machine code as a hand-written loop, and sometimes to better code: an iterator over a slice has no bounds check on every step. This is the zero-cost abstraction described in the lesson [Zero-cost abstractions in practice](../09-MEMORY-AND-INTERNALS/02-zero-cost-abstractions.en.md).

## Common mistakes

Calling `collect` without a type: the compiler doesn't know what to collect into and reports E0283 `type annotations needed`. Give the variable a type or use the turbofish: `collect::<Vec<_>>()`.

Collecting an intermediate vector that is immediately iterated again: `v.iter().map(f).collect::<Vec<_>>().iter().sum()`. Remove the `collect` from the middle.

Confusing `iter` and `into_iter` for a vector you still need. After `into_iter()` the vector is moved.

## Exercises

1. Compute the sum of the squares of the odd numbers from 1 to 100 in one chain.
2. Use `zip` to compute the dot product of two vectors of equal length.
3. Parse the string `"3,8,x,15"` into a `Vec<i32>`, skipping malformed items with `filter_map`, and then into a `Result<Vec<i32>, _>` that stops at the first error.

## Sources

- [The Rust Programming Language, 13.2. Processing a Series of Items with Iterators](https://doc.rust-lang.org/book/ch13-02-iterators.html)
- [`std::iter::Iterator`](https://doc.rust-lang.org/std/iter/trait.Iterator.html)
- [`std::iter`](https://doc.rust-lang.org/std/iter/index.html)
