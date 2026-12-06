---
id: borrow-checker-patterns
type: lesson
title: "Working with the borrow checker"
level: intermediate
status: review
prerequisites: [lifetimes-basics]
edition: 2024
source_hash: "f00234c712ab"
---

# Working with the borrow checker

Once the ownership rules make sense, errors E0499, E0502 and E0505 still show up, only in more complex code. A method changes one field of a struct and reads another, a loop updates vector elements using data from the same vector, a graph of objects refers to itself. Each of these situations has a technique that needs no `unsafe` and rarely needs `clone()`.

## What you will learn

- Shorten borrows and reorder operations.
- Borrow struct fields separately.
- Use indices instead of references and `std::mem::take` instead of copying.
- Decide when interior mutability or `Rc` is needed.

## Finish reading before changing

Most often it is enough to compute the needed value, store it in a variable and only then change things:

```rust
let mut scores = vec![10, 40, 25];
let max = *scores.iter().max().unwrap();
scores.push(max * 2);
println!("{scores:?}");
```

```output
[10, 40, 25, 80]
```

`max` is a copy of the number, not a reference to an element. The borrow needed by `iter().max()` ended on the same line. The borrow checker takes into account where a reference is used for the last time (this is called non-lexical lifetimes, NLL), so reordering lines is usually enough.

## Borrow fields, not the whole struct

A method with `&mut self` borrows the whole struct. If a method needs access to two fields at once, access the fields directly:

```rust
struct Inventory {
    items: Vec<u32>,
    log: Vec<String>,
}

impl Inventory {
    fn restock(&mut self) {
        for item in self.items.iter_mut() {
            if *item < 5 {
                *item += 10;
                self.log.push(format!("пополнено до {item}"));
            }
        }
    }
}

let mut inv = Inventory { items: vec![3, 8, 1], log: Vec::new() };
inv.restock();
println!("{:?} {:?}", inv.items, inv.log);
```

```output
[13, 8, 11] ["пополнено до 13", "пополнено до 11"]
```

The compiler sees that `self.items` and `self.log` are different fields and lets you change them at the same time. But if you move the logging into a method `fn note(&mut self, ...)`, calling `self.note(...)` inside the loop won't compile: the method borrows all of `self`, including the `items` being iterated. Solutions: pass only the needed field to a function (`fn note(log: &mut Vec<String>, ...)`), or split the struct into parts.

## Indices instead of references

If collection elements refer to each other, store indices:

```rust
struct Node {
    name: &'static str,
    parent: Option<usize>,
}

let tree = vec![
    Node { name: "root", parent: None },
    Node { name: "src", parent: Some(0) },
    Node { name: "main.rs", parent: Some(1) },
];

let mut path = Vec::new();
let mut current = Some(2);
while let Some(i) = current {
    path.push(tree[i].name);
    current = tree[i].parent;
}
path.reverse();
println!("{}", path.join("/"));
```

```output
root/src/main.rs
```

An index holds no borrow, so the vector can be changed by adding nodes. The price is that an index may become invalid if its element is removed. Many game engines (ECS) and compilers are built on this approach; crates such as `slotmap` protect against stale indices.

## Take a value and put it back

Sometimes you need to call a function that takes a value by ownership, but the value sits in a field reachable only through `&mut`. You can't move it out (E0507), and `clone()` is expensive. `std::mem::take` takes the value and leaves the default value in its place:

```rust
use std::mem;

struct Buffer {
    pending: Vec<String>,
    sent: usize,
}

fn send_all(batch: Vec<String>) -> usize {
    batch.len()
}

impl Buffer {
    fn flush(&mut self) {
        let batch = mem::take(&mut self.pending);
        self.sent += send_all(batch);
    }
}

let mut b = Buffer { pending: vec!["a".into(), "b".into()], sent: 0 };
b.flush();
println!("{} {}", b.pending.len(), b.sent);
```

```output
0 2
```

`mem::replace(&mut x, new)` does the same with any new value, and `Option::take()` takes the contents of an `Option`, leaving `None`.

## When the rules aren't enough

Some data structures don't fit the one owner, references inward model: a graph where a node has several parents, or a cache that changes inside a method taking `&self`. For them there is `Rc<T>` (several owners) and `RefCell<T>` (borrow checking at run time). The lesson Interior mutability: Cell and RefCell in chapter 08 explains how to use them. Reach for them when the techniques above don't help, not right away.

## Common mistakes

Cloning to make the error go away. First try reordering lines, storing the value in a variable or splitting borrows by field.

Moving code into a method with `&mut self` and getting E0499 where everything used to compile. Remember that a method borrows the whole struct. Write a helper function that takes only the fields it needs.

Storing in a struct a reference to another field of the same struct. Such a self-referential struct is impossible in safe Rust. Store an index or an offset instead of a reference.

## Exercises

1. Rewrite `restock` so that a separate function does the logging. Make it compile without `clone()`.
2. Add a function to the tree from the example that returns all children of a node by index.
3. Implement `fn rename(&mut self, old: &str, new: &str)` for a `Vec<String>` wrapper that replaces a string in place with `mem::replace` and returns the old one.

## Sources

- [The Rust Programming Language, 4.2. References and Borrowing](https://doc.rust-lang.org/book/ch04-02-references-and-borrowing.html)
- [`std::mem::take`](https://doc.rust-lang.org/std/mem/fn.take.html), [`std::mem::replace`](https://doc.rust-lang.org/std/mem/fn.replace.html)
- [RFC 2094: non-lexical lifetimes](https://rust-lang.github.io/rfcs/2094-nll.html)
