---
id: other-collections
type: lesson
title: "VecDeque, HashSet, BinaryHeap and other collections"
level: intermediate
status: review
prerequisites: [vec, hashmap-and-btreemap]
edition: 2024
source_hash: "dbb57d629484"
---

# VecDeque, HashSet, BinaryHeap and other collections

Vectors and maps cover most tasks. The other standard collections are for tasks with a special shape: a queue filled at one end and drained at the other; a set without repeats; a priority queue. Each does its operation quickly where a vector would take linear time.

## What you will learn

- Use `VecDeque` as a queue and a double-ended queue.
- Store unique values in `HashSet` and `BTreeSet` and perform set operations.
- Take elements by priority from a `BinaryHeap`.
- Understand why `LinkedList` is almost never needed.

## VecDeque

```rust
use std::collections::VecDeque;

let mut queue: VecDeque<&str> = VecDeque::new();
queue.push_back("job1");
queue.push_back("job2");
queue.push_front("urgent");
while let Some(job) = queue.pop_front() {
    print!("{job} ");
}
println!();

let mut last3: VecDeque<i32> = VecDeque::with_capacity(3);
for x in 1..=6 {
    if last3.len() == 3 {
        last3.pop_front();
    }
    last3.push_back(x);
}
println!("{last3:?}");
```

```output
urgent job1 job2 
[4, 5, 6]
```

`VecDeque` is a ring buffer: adding and removing at both ends in constant time. A vector's `remove(0)` shifts every element. Classic uses are a task queue, breadth-first graph traversal and a sliding window of the last N values.

## HashSet and BTreeSet

A set stores each value once:

```rust
use std::collections::{BTreeSet, HashSet};

let visited: HashSet<&str> = ["home", "docs", "home", "blog"].into_iter().collect();
println!("{} {}", visited.len(), visited.contains("docs"));

let a: BTreeSet<i32> = [1, 2, 3, 4].into();
let b: BTreeSet<i32> = [3, 4, 5].into();
println!("{:?}", a.intersection(&b).collect::<Vec<_>>());
println!("{:?}", a.union(&b).collect::<Vec<_>>());
println!("{:?}", a.difference(&b).collect::<Vec<_>>());

let mut seen = HashSet::new();
let dups: Vec<_> = [3, 1, 3, 2, 1].into_iter().filter(|x| !seen.insert(*x)).collect();
println!("{dups:?}");
```

```output
3 true
[3, 4]
[1, 2, 3, 4, 5]
[1, 2]
[3, 1]
```

`insert` returns `false` if the value was already there; duplicate detection is built on that. A `HashSet` is a map without values, a `BTreeSet` is the same but ordered. The choice between them is the same as between `HashMap` and `BTreeMap`.

## BinaryHeap

`BinaryHeap` is a priority queue: `pop` always returns the largest element.

```rust
use std::cmp::Reverse;
use std::collections::BinaryHeap;

let mut heap = BinaryHeap::new();
for p in [3, 9, 1, 7] {
    heap.push(p);
}
println!("{:?} {:?}", heap.pop(), heap.peek());

let mut tasks = BinaryHeap::new();
tasks.push(Reverse((30, "отчёт")));
tasks.push(Reverse((5, "звонок")));
tasks.push(Reverse((15, "письмо")));
while let Some(Reverse((minutes, name))) = tasks.pop() {
    print!("{name}({minutes}) ");
}
println!();
```

```output
Some(9) Some(7)
звонок(5) письмо(15) отчёт(30) 
```

Pushing and popping take logarithmic time. To get the smallest element, wrap values in `std::cmp::Reverse`. Tuples compare by the first field, then by the second, so the priority goes first. A heap is needed in Dijkstra's algorithm, in task schedulers and when finding the k largest elements.

## LinkedList

The standard library has a doubly linked list, `LinkedList`, but it is almost never worth using. Every node is a separate allocation, elements are scattered across the heap, and iteration is slower than for a vector because of cache misses. The standard library documentation itself recommends `Vec` or `VecDeque`. A list is justified only if you frequently need to split and concatenate lists in constant time.

## Summary

| Task | Collection |
|---|---|
| A sequence with access by index | `Vec` |
| A queue, adding and removing at both ends | `VecDeque` |
| Lookup by key | `HashMap` |
| Keys in order, ranges | `BTreeMap` |
| Unique values | `HashSet`, `BTreeSet` |
| Always need the largest or smallest | `BinaryHeap` |

## Common mistakes

Building a queue from a `Vec` with `remove(0)`. Every operation shifts all elements. Use `VecDeque`.

Expecting a `BinaryHeap` to be sorted. Iterating with `iter()` gives an arbitrary order; elements come out in order only through `pop` or `into_sorted_vec`.

Putting `f64` numbers into a `BinaryHeap`. They don't implement `Ord`. Store integers, or wrap the value in a type that implements `Ord` through `total_cmp`.

## Exercises

1. Implement breadth-first traversal with a `VecDeque` for a graph given as adjacency lists `Vec<Vec<usize>>`.
2. Find the words that occur in one text and not in another using `HashSet::difference`.
3. Find the three largest numbers in a vector of a million values, keeping no more than three elements in a `BinaryHeap<Reverse<i32>>`.

## Sources

- [`std::collections`](https://doc.rust-lang.org/std/collections/index.html)
- [`std::collections::VecDeque`](https://doc.rust-lang.org/std/collections/struct.VecDeque.html)
- [`std::collections::BinaryHeap`](https://doc.rust-lang.org/std/collections/struct.BinaryHeap.html)
- [`std::collections::HashSet`](https://doc.rust-lang.org/std/collections/struct.HashSet.html)
