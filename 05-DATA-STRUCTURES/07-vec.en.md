---
id: vec
type: lesson
title: "Vectors: Vec<T>"
level: beginner
status: review
prerequisites: [slices]
edition: 2024
source_hash: "1d1de214bf7b"
---

# Vectors: `Vec<T>`

`Vec<T>` is a growable array on the heap and the most used collection in Rust. Elements are stored contiguously, so indexing is fast and iteration makes good use of the CPU cache. If you aren't sure which collection to pick, start with a vector.

## What you will learn

- Create a vector, add, read and remove elements.
- Understand the difference between length and capacity and when allocation happens.
- Pick the right method: `get` or an index, `remove` or `swap_remove`, `retain`, `sort_by_key`, `dedup`.

## Creating and accessing

```rust
let mut temps: Vec<f64> = Vec::new();
temps.push(21.5);
temps.push(19.0);
temps.extend([23.1, 18.4]);

let fixed = vec![0u8; 4];
let words = vec!["a", "b", "c"];

println!("{temps:?} {fixed:?} {words:?}");
println!("{} {:?} {:?}", temps[0], temps.get(1), temps.get(10));
println!("{:?} {:?}", temps.first(), temps.last());
```

```output
[21.5, 19.0, 23.1, 18.4] [0, 0, 0, 0] ["a", "b", "c"]
21.5 Some(19.0) None
Some(21.5) Some(18.4)
```

`v[i]` panics when out of bounds, `v.get(i)` returns an `Option`. Use an index when going out of bounds means a bug in the program; use `get` when the index came from outside.

## Length and capacity

```rust
let mut v = Vec::with_capacity(4);
println!("len {} cap {}", v.len(), v.capacity());
for i in 0..5 {
    v.push(i);
}
println!("len {} cap {}", v.len(), v.capacity() >= 5);
v.truncate(2);
v.shrink_to_fit();
println!("{v:?} len {} cap {}", v.len(), v.capacity());
```

```output
len 0 cap 4
len 5 cap true
[0, 1] len 2 cap 2
```

The length is how many elements the vector holds, the capacity is how many fit into the memory already allocated. When the capacity runs out, `push` allocates a bigger buffer (usually twice as big), moves the elements there and frees the old one. Two consequences follow: on average `push` is cheap, and references to elements become invalid after a `push`. That's exactly why the compiler forbids holding a reference to an element during a `push`.

If the number of elements is known in advance, create the vector with `Vec::with_capacity(n)`: there will be no reallocations.

## Removing and changing

```rust
let mut tasks = vec!["write", "test", "review", "deploy", "test"];
let removed = tasks.remove(1);
println!("{removed} {tasks:?}");

let last = tasks.swap_remove(0);
println!("{last} {tasks:?}");

tasks.retain(|t| *t != "test");
println!("{tasks:?}");

let mut nums = vec![5, 3, 3, 9, 1, 9];
nums.sort();
nums.dedup();
println!("{nums:?} {}", nums.contains(&9));
println!("{:?}", nums.binary_search(&5));
```

```output
test ["write", "review", "deploy", "test"]
write ["test", "review", "deploy"]
["review", "deploy"]
[1, 3, 5, 9] true
Ok(2)
```

- `remove(i)` shifts all following elements: the cost is proportional to the length.
- `swap_remove(i)` puts the last element in the removed one's place: fast, but the order changes.
- `retain(f)` removes every element for which `f` is false, in one pass.
- `dedup` removes adjacent duplicates, so it is called after `sort`.
- `binary_search` only works on a sorted vector.

## Sorting

```rust
#[derive(Debug)]
struct Player {
    name: &'static str,
    score: u32,
}

let mut players = vec![
    Player { name: "Ann", score: 30 },
    Player { name: "Bob", score: 50 },
    Player { name: "Cid", score: 30 },
];
players.sort_by_key(|p| std::cmp::Reverse(p.score));
let names: Vec<_> = players.iter().map(|p| p.name).collect();
println!("{names:?}");
```

```output
["Bob", "Ann", "Cid"]
```

`sort` and `sort_by_key` are stable: elements with equal keys keep their original order (Ann stayed before Cid). `sort_unstable` is faster and doesn't allocate, but doesn't guarantee the order of equal elements. For `f64` use `sort_by(|a, b| a.total_cmp(b))`.

## Common mistakes

Removing elements in an index loop: after `remove(i)` the indices shift and the next element is skipped. Use `retain`.

Holding a reference to an element and calling `push`: error E0502, covered in the lesson [References and borrowing](../04-OWNERSHIP-SYSTEM/04-references-and-borrowing.en.md).

Searching a large vector with `contains` inside a loop. Every call walks the whole vector. If lookups are frequent, sort and use `binary_search`, or keep the data in a `HashSet`.

## Exercises

1. Remove all negative values from a vector of numbers and double the rest, using `retain` and `iter_mut`.
2. Sort a vector of strings by length, and alphabetically for equal lengths.
3. Measure how many times `capacity` changes while pushing 1000 elements into `Vec::new()`.

## Sources

- [The Rust Programming Language, 8.1. Storing Lists of Values with Vectors](https://doc.rust-lang.org/book/ch08-01-vectors.html)
- [`std::vec::Vec`](https://doc.rust-lang.org/std/vec/struct.Vec.html)
- [Primitive type `slice`: sorting](https://doc.rust-lang.org/std/primitive.slice.html#method.sort)
