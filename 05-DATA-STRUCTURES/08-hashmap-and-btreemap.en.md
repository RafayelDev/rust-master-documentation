---
id: hashmap-and-btreemap
type: lesson
title: "HashMap and BTreeMap"
level: beginner
status: review
prerequisites: [vec, option]
edition: 2024
source_hash: "cb4d17774f8d"
---

# HashMap and BTreeMap

A map stores key-value pairs and finds a value by its key. The standard library has two maps: `HashMap`, with lookups in constant time on average, and `BTreeMap`, which keeps its keys ordered. Their interfaces are nearly identical, so the choice comes down to one question: do you need key order.

## What you will learn

- Add, read, change and remove entries.
- Use the Entry API for counting and grouping in a single lookup.
- Choose between `HashMap` and `BTreeMap`.
- Use your own types as keys.

## Basic operations

```rust
use std::collections::HashMap;

let mut stock: HashMap<String, u32> = HashMap::new();
stock.insert("apple".to_string(), 12);
stock.insert("pear".to_string(), 4);
let old = stock.insert("apple".to_string(), 15);

println!("{old:?}");
println!("{:?} {:?}", stock.get("apple"), stock.get("plum"));
println!("{}", stock.contains_key("pear"));

if let Some(n) = stock.get_mut("pear") {
    *n -= 1;
}
println!("{}", stock["pear"]);
println!("{:?} {}", stock.remove("pear"), stock.len());
```

```output
Some(12)
Some(15) None
true
3
Some(3) 1
```

`insert` returns the previous value if the key was already present. `get` takes a `&str` even though the keys are `String`: the map looks up by the borrowed form of the key (the `Borrow` trait), and you don't need to create a `String` for a lookup. `map[key]` panics if the key is missing; use it only when a missing key is a bug in the program.

## The Entry API

A common task is to change the value if the key exists, or insert an initial value if not. The naive solution looks the key up twice. `entry` does it in one lookup:

```rust
use std::collections::HashMap;

let text = "the cat and the dog and the bird";
let mut freq: HashMap<&str, usize> = HashMap::new();
for word in text.split_whitespace() {
    *freq.entry(word).or_insert(0) += 1;
}
let mut pairs: Vec<_> = freq.into_iter().collect();
pairs.sort_by(|a, b| b.1.cmp(&a.1).then(a.0.cmp(b.0)));
println!("{pairs:?}");

let mut by_len: HashMap<usize, Vec<&str>> = HashMap::new();
for w in ["ox", "cat", "dog", "bird"] {
    by_len.entry(w.len()).or_default().push(w);
}
println!("{:?}", by_len[&3]);
```

```output
[("the", 3), ("and", 2), ("bird", 1), ("cat", 1), ("dog", 1)]
["cat", "dog"]
```

`entry(k)` returns a slot in the map. `or_insert(v)` inserts `v` if the key is missing and returns a mutable reference to the value. `or_default()` inserts `Default::default()`, `or_insert_with(|| ...)` computes the value only when needed, `and_modify(|v| ...)` changes an existing one.

## Iteration order

`HashMap` iterates in an arbitrary order, and that order changes from run to run: the default hash function (SipHash) gets a random key to resist collision attacks. That's why the pairs in the example above are sorted before printing.

`BTreeMap` keeps keys ordered and can return ranges:

```rust
use std::collections::BTreeMap;

let mut events: BTreeMap<u32, &str> = BTreeMap::new();
events.insert(1430, "встреча");
events.insert(900, "почта");
events.insert(1200, "обед");
events.insert(1800, "спорт");

for (time, what) in &events {
    print!("{time}:{what} ");
}
println!();
for (time, what) in events.range(1000..1500) {
    println!("днём {time} {what}");
}
println!("{:?}", events.first_key_value());
```

```output
900:почта 1200:обед 1430:встреча 1800:спорт 
днём 1200 обед
днём 1430 встреча
Some((900, "почта"))
```

The choice is simple. If you need key order, range queries or reproducible output, use `BTreeMap`. For plain lookup by key, use `HashMap`; on large maps it is usually faster. When hashing speed matters and attack resistance doesn't, use a `HashMap` with another hash function from the `ahash` or `rustc-hash` crates. Measure the result before making such a switch.

## Your own types as keys

A `HashMap` key must implement `Eq` and `Hash`, a `BTreeMap` key must implement `Ord`. For your own types they are derived:

```rust
use std::collections::HashMap;

#[derive(Debug, PartialEq, Eq, Hash, Clone, Copy)]
struct Cell {
    row: i32,
    col: i32,
}

let mut board: HashMap<Cell, char> = HashMap::new();
board.insert(Cell { row: 0, col: 0 }, 'X');
board.insert(Cell { row: 1, col: 1 }, 'O');
println!("{:?}", board.get(&Cell { row: 1, col: 1 }));
```

```output
Some('O')
```

An `f64` can't be a key directly: it doesn't implement `Eq` and `Hash` because of NaN. Store an integer instead (such as a price in cents) or the bit pattern from `f64::to_bits`.

## Common mistakes

Changing a key after insertion. If a key contains a `RefCell` or another internally mutable type and its hash changes, the entry can no longer be found. Keys must be immutable.

Relying on `HashMap` order in tests. A test that compares output with a fixed string will fail at random. Sort the result or use `BTreeMap`.

Writing `if !map.contains_key(&k) { map.insert(k, v); }`. That's two lookups. Write `map.entry(k).or_insert(v);`.

## Exercises

1. Count how many times each letter occurs in a string and print the result alphabetically.
2. Group a list of words by first letter into a `BTreeMap<char, Vec<String>>`.
3. Implement a cache `fn fib(n: u64, cache: &mut HashMap<u64, u64>) -> u64` and compute `fib(90)`.

## Sources

- [The Rust Programming Language, 8.3. Storing Keys with Associated Values in Hash Maps](https://doc.rust-lang.org/book/ch08-03-hash-maps.html)
- [`std::collections::HashMap`](https://doc.rust-lang.org/std/collections/struct.HashMap.html)
- [`std::collections::BTreeMap`](https://doc.rust-lang.org/std/collections/struct.BTreeMap.html)
- [`std::collections`: When should you use which collection?](https://doc.rust-lang.org/std/collections/index.html#when-should-you-use-which-collection)
