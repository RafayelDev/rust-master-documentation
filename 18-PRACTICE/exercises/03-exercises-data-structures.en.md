---
id: exercises-data-structures
type: exercise
title: "Exercises: data structures"
level: beginner
status: review
edition: 2024
source_hash: "4d588db381dd"
---

# Exercises: data structures

Tasks for the chapter ["Data structures"](../../05-DATA-STRUCTURES/README.en.md): structs, enums, `Option`, pattern matching, strings, `Vec`, `HashMap`, iterators. Each task is a small piece of a real program, not a puzzle.

## Tasks

### 1. A shopping cart

```rust
#[derive(Debug, Clone, PartialEq)]
struct Item {
    name: String,
    price_cents: u32,
    quantity: u32,
}

struct Cart {
    items: Vec<Item>,
}

impl Cart {
    fn total_cents(&self) -> u32 {
        todo!()
    }

    fn add(&mut self, item: Item) {
        todo!()
    }
}
```

Implement `total_cents` and `add`. If an item with the same name is already there, `add` increases its quantity instead of adding a second line.

Done when: adding "чай × 2" and "чай × 3" gives one line with a quantity of 5, and `total_cents` is a single iterator chain without `mut`.

### 2. Commands from a string

Describe a `Command` enum with the variants `Move { dx: i32, dy: i32 }`, `Say(String)` and `Quit`. Write `fn parse(line: &str) -> Option<Command>` that understands the lines `move 3 -1`, `say привет мир` and `quit`, and returns `None` for anything else.

Done when: `parse("move 3 x")` and `parse("")` return `None` without panicking, and the parsing is a single `match` on the first word.

### 3. A word frequency map

For the text `"the cat and the hat and the bat"` build a `HashMap<&str, usize>` of word frequencies. Print the three most frequent words in descending order of frequency, and alphabetically for equal frequencies.

Done when: the output is the same on every run (`HashMap` iteration order is unspecified, so sorting is required), and the map is filled through `entry().or_insert(0)` or `or_default()`.

### 4. Grouping by key

Given "department — employee" pairs:

```rust
let staff = [("dev", "Аня"), ("ops", "Борис"), ("dev", "Вера"), ("qa", "Глеб"), ("ops", "Дина")];
```

Build a `BTreeMap<&str, Vec<&str>>` and print the departments alphabetically with their employees separated by commas.

Done when: the output starts with the line `dev: Аня, Вера`, and you can explain why a `BTreeMap` is more convenient here than a `HashMap`.

### 5. Window maximums

Write `fn max_in_windows(data: &[i32], k: usize) -> Vec<i32>` that returns the maximum of each window of `k` consecutive elements. For `[1, 3, 2, 5, 4]` and `k = 2` the result is `[3, 3, 5, 5]`.

Done when: the solution uses `windows`, and for `k = 0` and for `k` larger than the slice the function returns an empty vector without panicking.

## Sources

- [The Rust Programming Language, chapters 5, 6 and 8](https://doc.rust-lang.org/book/ch08-00-common-collections.html)
- [`HashMap::entry` documentation](https://doc.rust-lang.org/std/collections/struct.HashMap.html#method.entry)
- [`slice::windows` documentation](https://doc.rust-lang.org/std/primitive.slice.html#method.windows)
