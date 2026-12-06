---
id: rc-and-arc
type: lesson
title: "Rc and Arc: shared ownership"
level: intermediate
status: review
prerequisites: [smart-pointers-box]
edition: 2024
source_hash: "50a05787e859"
---

# Rc and Arc: shared ownership

A value in Rust has one owner. Sometimes that's inconvenient: a graph node is needed by several neighbors, a config is read by ten components, and it's unclear which of them should destroy it. `Rc<T>` solves this with reference counting: each clone increments the counter, each drop decrements it, and the value is freed when the counter reaches zero. `Arc<T>` does the same across threads.

## What you will learn

- Share ownership of a value with `Rc::clone`.
- Tell `Rc` from `Arc` and understand why an `Rc` can't be sent to another thread.
- Avoid leaks from reference cycles with `Weak`.

## Rc

```rust
use std::rc::Rc;

#[derive(Debug)]
struct Config {
    db_url: String,
}

struct Repo {
    config: Rc<Config>,
}

struct Mailer {
    config: Rc<Config>,
}

let config = Rc::new(Config { db_url: "postgres://localhost/app".into() });
let repo = Repo { config: Rc::clone(&config) };
let mailer = Mailer { config: Rc::clone(&config) };
println!("{}", Rc::strong_count(&config));

drop(repo);
println!("{}", Rc::strong_count(&config));
println!("{}", mailer.config.db_url);
```

```output
3
2
postgres://localhost/app
```

`Rc::clone(&config)` doesn't copy the `Config`; it increments the counter and returns another pointer to the same data. Writing `Rc::clone(&x)` instead of `x.clone()` is a community convention: it shows at a glance that the clone is cheap.

Through an `Rc<T>` you can only read: it gives a `&T`, not a `&mut T`. If the shared data needs to change, `Rc` is combined with `RefCell` from the lesson [Interior mutability](03-interior-mutability.en.md).

## Arc and threads

```rust
use std::sync::Arc;
use std::thread;

let words = Arc::new(vec!["альфа", "бета", "гамма"]);
let mut handles = Vec::new();
for i in 0..3 {
    let words = Arc::clone(&words);
    handles.push(thread::spawn(move || words[i].chars().count()));
}
let total: usize = handles.into_iter().map(|h| h.join().unwrap()).sum();
println!("{total}");
```

```output
14
```

`Arc` (atomically reference counted) updates its counter with atomic operations, so it's safe across threads. `Rc` uses ordinary operations and doesn't implement `Send`: trying to pass it to `thread::spawn` ends in error E0277. Atomic operations cost more, so single-threaded code uses `Rc`.

## Cycles and Weak

Two `Rc` values pointing at each other are never freed: neither counter drops below one. For back references (child → parent, subscriber → source) you use `Weak<T>`: it doesn't keep the value alive, and you get access through `upgrade()`, which returns `None` if the value has already been destroyed.

```rust
use std::cell::RefCell;
use std::rc::{Rc, Weak};

struct Node {
    name: String,
    parent: RefCell<Weak<Node>>,
    children: RefCell<Vec<Rc<Node>>>,
}

let root = Rc::new(Node { name: "root".into(), parent: RefCell::new(Weak::new()), children: RefCell::new(vec![]) });
let leaf = Rc::new(Node { name: "leaf".into(), parent: RefCell::new(Weak::new()), children: RefCell::new(vec![]) });

*leaf.parent.borrow_mut() = Rc::downgrade(&root);
root.children.borrow_mut().push(Rc::clone(&leaf));

let parent_name = leaf.parent.borrow().upgrade().map(|p| p.name.clone());
println!("{parent_name:?}");
println!("strong={} weak={}", Rc::strong_count(&root), Rc::weak_count(&root));

drop(root);
println!("{:?}", leaf.parent.borrow().upgrade().map(|p| p.name.clone()));
```

```output
Some("root")
strong=1 weak=1
None
```

After `drop(root)` no strong references to the root remain, the node is destroyed, and `upgrade()` returns `None`. If `parent` were an `Rc`, the root and the leaf would keep each other alive forever.

## Common mistakes

Reaching for `Rc` at the first borrow error. Often it's enough to change the data structure: store indices into a `Vec` instead of pointers, pass a reference to a function instead of storing it.

Using `Arc` in single-threaded code "just in case". That's extra atomic operations on every clone.

Creating a cycle of `Rc` values and not noticing the leak. The compiler won't detect it, and `Drop` won't run for the elements of the cycle.

## Exercises

1. Write a graph of three nodes where each stores a `Vec<Rc<Node>>` of neighbors, and print the reference counts.
2. Make a cycle of two `Rc<RefCell<...>>` values and confirm with a `Drop` that prints that memory isn't freed. Fix the cycle with `Weak`.
3. Rewrite the threads example so that each thread counts its word's length in bytes, and explain why the sum differs.

## Sources

- [The Rust Programming Language, 15.4. Rc<T>, the Reference Counted Smart Pointer](https://doc.rust-lang.org/book/ch15-04-rc.html)
- [The Rust Programming Language, 15.6. Reference Cycles Can Leak Memory](https://doc.rust-lang.org/book/ch15-06-reference-cycles.html)
- [`std::rc`](https://doc.rust-lang.org/std/rc/index.html)
- [`std::sync::Arc`](https://doc.rust-lang.org/std/sync/struct.Arc.html)
