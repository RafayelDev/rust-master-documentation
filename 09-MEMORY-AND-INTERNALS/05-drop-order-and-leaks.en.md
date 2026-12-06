---
id: drop-order-and-leaks
type: lesson
title: "Drop order and memory leaks"
level: advanced
status: review
prerequisites: [drop-and-raii, rc-and-arc]
edition: 2024
source_hash: "b5019aca36a6"
---

# Drop order and memory leaks

The lesson [Drop and RAII](../04-OWNERSHIP-SYSTEM/09-drop-and-raii.en.md) showed that a value is destroyed when it goes out of scope. Here are the details: in what order variables, fields and temporaries are destroyed, and why a memory leak counts as safe in Rust.

## What you will learn

- The drop order of local variables, struct fields and collection elements.
- When temporaries are destroyed and why that matters for locks.
- How a leak arises in safe code and when it's done on purpose with `mem::forget` and `Box::leak`.

## Order

```rust
struct Noisy(&'static str);

impl Drop for Noisy {
    fn drop(&mut self) {
        println!("drop {}", self.0);
    }
}

struct Pair {
    first: Noisy,
    second: Noisy,
}

{
    let _a = Noisy("a");
    let _b = Noisy("b");
    let _pair = Pair { first: Noisy("pair.first"), second: Noisy("pair.second") };
    let _v = vec![Noisy("v[0]"), Noisy("v[1]")];
}
```

```output
drop v[0]
drop v[1]
drop pair.first
drop pair.second
drop b
drop a
```

The rules are:

- local variables are dropped in reverse order of declaration: the last declared goes first;
- struct fields are dropped in declaration order, top to bottom;
- elements of a `Vec`, arrays and tuples go from first to last.

Reverse order for variables is needed because a later variable may refer to an earlier one. Field order is fixed and can matter: if one field must outlive another, declare it below.

## Temporaries

A temporary in an expression lives until its statement finishes, not until the block does. That affects locks:

```rust
use std::sync::Mutex;

let data = Mutex::new(vec![1, 2, 3]);

let len = data.lock().unwrap().len();
data.lock().unwrap().push(4);
println!("{len} {}", data.lock().unwrap().len());

let guard = data.lock().unwrap();
println!("{}", guard[0]);
drop(guard);
data.lock().unwrap().push(5);
println!("{:?}", data.lock().unwrap());
```

```output
3 4
1
[1, 2, 3, 4, 5]
```

In the first lines the lock guard is a temporary, and it's released at the end of the statement. In the second case `guard` lives until the explicit `drop`. Without `drop(guard)`, the next `lock()` on the same thread would block the program forever.

A special case is `match` and `if let`: temporaries in the scrutinee live as long as the whole construct. In the 2024 edition this changed for `if let`: temporaries are dropped before the `else` branch.

## Leaks in safe code

Rust doesn't guarantee the absence of leaks. A value nobody refers to that hasn't been destroyed is a leak, and you can get one without `unsafe`:

```rust
use std::cell::RefCell;
use std::rc::Rc;

struct Node {
    next: RefCell<Option<Rc<Node>>>,
}

impl Drop for Node {
    fn drop(&mut self) {
        println!("drop node");
    }
}

let a = Rc::new(Node { next: RefCell::new(None) });
let b = Rc::new(Node { next: RefCell::new(Some(Rc::clone(&a))) });
*a.next.borrow_mut() = Some(Rc::clone(&b));
println!("{} {}", Rc::strong_count(&a), Rc::strong_count(&b));
```

```output
2 2
```

No "drop node" line appeared: `a` and `b` refer to each other, the counters never reach zero, and the memory isn't freed until the process ends. A leak is safe in Rust's sense: it doesn't lead to reading freed memory. That's why `std::mem::forget` is a safe function, and `unsafe` code can't rely on `Drop` being called.

## Leaking on purpose

```rust
let config: &'static str = Box::leak(String::from("prod").into_boxed_str());
println!("{config}");

let v = vec![1, 2, 3];
std::mem::forget(v);
```

```output
prod
```

`Box::leak` turns a `Box<T>` into a `&'static mut T`. This is useful for data created once at startup that lives for the whole program: configuration, parsed arguments. `mem::forget` gives up destroying a value; it's used when handing ownership over FFI, when the other side will free it.

## Common mistakes

Keeping a lock guard in a variable longer than needed and calling a function in the same block that takes the same lock. The result is a deadlock.

Writing `let _ = data.lock().unwrap();` and expecting the lock to be held for the rest of the block. `_` doesn't bind the value, and the guard is dropped immediately. You need a name: `let _guard = ...`.

Building two-way links with `Rc` without `Weak`.

## Exercises

1. Add a third field to `Pair` and check the order of `drop` calls.
2. Fix the `Node` cycle with `Weak` and make sure both "drop node" lines are printed.
3. Compare the behavior of `let _ = Noisy("x");` and `let _x = Noisy("x");` inside a block.

## Sources

- [The Rust Reference: Destructors](https://doc.rust-lang.org/reference/destructors.html)
- [The Rust Reference: Temporary scopes](https://doc.rust-lang.org/reference/destructors.html#temporary-scopes)
- [The Rust Edition Guide: if let temporary scope](https://doc.rust-lang.org/edition-guide/rust-2024/temporary-if-let-scope.html)
- [`std::mem::forget`](https://doc.rust-lang.org/std/mem/fn.forget.html)
- [The Rustonomicon: Leaking](https://doc.rust-lang.org/nomicon/leaking.html)
