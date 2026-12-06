---
id: interior-mutability
type: lesson
title: "Interior mutability: Cell and RefCell"
level: intermediate
status: review
prerequisites: [rc-and-arc, references-and-borrowing]
edition: 2024
source_hash: "5626137236e1"
---

# Interior mutability: Cell and RefCell

The borrowing rule forbids changing a value through a `&T`. Sometimes that gets in the way: a hit counter inside a cache, lazy computation of a field, a shared list of subscribers behind an `Rc`. Types with interior mutability allow changes through a shared reference while staying safe: `Cell` by never handing out a reference to its contents, `RefCell` by checking the borrowing rules at run time.

## What you will learn

- Change `Copy` values through `&self` with `Cell`.
- Take a mutable borrow with `RefCell::borrow_mut` and understand when it panics.
- Combine `Rc<RefCell<T>>` for shared mutable data.
- Choose between `Cell`, `RefCell`, `OnceCell` and their thread-safe counterparts.

## Cell

```rust
use std::cell::Cell;

struct Cache {
    value: u64,
    hits: Cell<u32>,
}

impl Cache {
    fn get(&self) -> u64 {
        self.hits.set(self.hits.get() + 1);
        self.value
    }
}

let c = Cache { value: 42, hits: Cell::new(0) };
c.get();
c.get();
println!("{} {}", c.get(), c.hits.get());
```

```output
42 3
```

`get` takes `&self` but changes the counter. `Cell<T>` hands out no references to its contents: the value can only be copied (`get`, for `T: Copy`), replaced (`set`, `replace`) or taken (`take`). With no references, nothing can go stale, so `Cell` needs no checks and costs nothing at run time.

## RefCell

Values that can't be copied cheaply need access by reference. `RefCell<T>` hands out a `Ref<T>` (`borrow`) and a `RefMut<T>` (`borrow_mut`) and counts the active borrows:

```rust
use std::cell::RefCell;
use std::rc::Rc;

struct EventBus {
    log: Rc<RefCell<Vec<String>>>,
}

impl EventBus {
    fn publish(&self, event: &str) {
        self.log.borrow_mut().push(event.to_string());
    }
}

let log = Rc::new(RefCell::new(Vec::new()));
let a = EventBus { log: Rc::clone(&log) };
let b = EventBus { log: Rc::clone(&log) };
a.publish("вход");
b.publish("покупка");
a.publish("выход");
println!("{:?}", log.borrow());
println!("{}", log.borrow().len());
```

```output
["вход", "покупка", "выход"]
3
```

Two `EventBus` values write to one log, though each has only a shared pointer. This is the typical combination: `Rc` provides shared ownership, `RefCell` provides mutability.

## Panic on a rule violation

The rules are the same as for ordinary references: many `borrow` calls at once, or one `borrow_mut`. The difference is that a violation is detected not by the compiler but at run time, and `RefCell` panics:

```rust,should_panic
use std::cell::RefCell;

let data = RefCell::new(vec![1, 2, 3]);
let first = data.borrow();
data.borrow_mut().push(4);
println!("{}", first[0]);
```

The panic message is `already borrowed: BorrowMutError`. If a conflict is possible by the program's logic, use `try_borrow_mut`, which returns a `Result` instead of panicking. But more often a conflict means a bug: the `first` borrow lives longer than it should. Limit it to a block or call `borrow()` right in the expression.

## Which type to choose

| Type | What it holds | Cost | Across threads |
|---|---|---|---|
| `Cell<T>` | `Copy` values or whole replacement | No checks | No; the counterpart is atomic types |
| `RefCell<T>` | Any values, access by reference | A borrow counter | No; the counterparts are `Mutex`, `RwLock` |
| `OnceCell<T>` | A value set once | An "already set" check | No; the counterpart is `OnceLock` |

`OnceCell` fits lazy initialization: `cell.get_or_init(|| expensive_computation())` runs the closure on first access and returns the stored value afterwards. The thread-safe variants are covered in the lesson [Mutex, RwLock and Arc](../10-CONCURRENCY-AND-ASYNC/04-shared-state.en.md).

## Common mistakes

Making every field of a struct a `RefCell` instead of taking `&mut self`. Interior mutability is justified when the change is an implementation detail (a cache, a counter) or when shared ownership can't be avoided.

Holding a `Ref` or `RefMut` in a variable longer than needed and then calling a method that borrows the same value again. The result is a panic that's hard to notice in tests.

Expecting an `Rc<RefCell<T>>` to be sendable to another thread. Neither `Rc` nor `RefCell` implements `Sync`; you need `Arc<Mutex<T>>`.

## Exercises

1. Add a field `last: RefCell<Option<String>>` to `Cache` that `get` updates on every call.
2. Rewrite the panicking example so that it works without changing the meaning of the operation order.
3. Implement a lazy field `fn checksum(&self) -> u64` with `OnceCell` that is computed only on the first call.

## Sources

- [The Rust Programming Language, 15.5. RefCell<T> and the Interior Mutability Pattern](https://doc.rust-lang.org/book/ch15-05-interior-mutability.html)
- [`std::cell`](https://doc.rust-lang.org/std/cell/index.html)
- [`std::cell::OnceCell`](https://doc.rust-lang.org/std/cell/struct.OnceCell.html)
