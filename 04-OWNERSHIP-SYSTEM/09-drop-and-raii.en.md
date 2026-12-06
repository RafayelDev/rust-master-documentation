---
id: drop-and-raii
type: lesson
title: "Drop and RAII"
level: intermediate
status: review
prerequisites: [move-copy-clone]
edition: 2024
source_hash: "1eec3941035b"
---

# Drop and RAII

A file gets closed, a mutex gets released, memory gets freed, all without a single call to `close`, `unlock` or `free` in the code. In Rust a resource belongs to a value, and the value is dropped when its owner goes out of scope. The approach comes from C++ and is called RAII: resource acquisition is initialization.

## What you will learn

- Implement the `Drop` trait for your own type.
- Predict the order of `drop` calls for variables, fields and collection elements.
- Release a resource before the end of its scope.
- Build guards that perform an action when a block is exited.

## The Drop trait

```rust
struct Connection {
    id: u32,
}

impl Drop for Connection {
    fn drop(&mut self) {
        println!("закрыто соединение {}", self.id);
    }
}

{
    let _a = Connection { id: 1 };
    let _b = Connection { id: 2 };
    println!("работаем");
}
println!("после блока");
```

```output
работаем
закрыто соединение 2
закрыто соединение 1
после блока
```

The `drop` method is called automatically. Local variables are dropped in reverse order of declaration: `_b` first, then `_a`. That way a resource created later, which may depend on an earlier one, is released first.

A struct's fields are dropped after its own `drop`, in field declaration order. A vector's elements are dropped in index order.

## Releasing early

You can't call the `drop` method directly (error E0040): otherwise the compiler would call it a second time at the end of the scope. For early release there is the function `std::mem::drop`, which simply takes the value by ownership:

```rust
use std::sync::Mutex;

let counter = Mutex::new(0);
let mut guard = counter.lock().unwrap();
*guard += 1;
drop(guard);

let again = counter.lock().unwrap();
println!("{}", *again);
```

```output
1
```

`lock` returns a guard, `MutexGuard`. While it is alive, the mutex is locked. Without `drop(guard)` the second `lock` call in the same thread would wait forever. The same can be achieved by limiting the guard to a `{ ... }` block.

## Guards for your own tasks

`Drop` is a convenient base for actions that must run on any exit from a function: a normal return, an early `return`, the `?` operator or a panic.

```rust
use std::time::Instant;

struct Timer {
    label: &'static str,
    start: Instant,
}

impl Drop for Timer {
    fn drop(&mut self) {
        let ms = self.start.elapsed().as_millis();
        println!("{} занял {} мс", self.label, if ms < 1000 { "<1000" } else { ">=1000" });
    }
}

fn process(items: &[i32]) -> Option<i32> {
    let _t = Timer { label: "process", start: Instant::now() };
    let first = items.first()?;
    Some(first * 2)
}

println!("{:?}", process(&[]));
println!("{:?}", process(&[21]));
```

```output
process занял <1000 мс
None
process занял <1000 мс
Some(42)
```

The timer fires on an early exit through `?` as well. Note the name `_t`: with it the value lives until the end of the function. `let _ = Timer { ... };`, on the other hand, drops the value immediately, because `_` is not a variable and the value has nothing to bind to.

## Leaks are possible

`Drop` is not guaranteed in every situation. The destructor doesn't run if the program ends through `std::process::exit`, if the value is passed to `std::mem::forget`, or if `Rc` values form a reference cycle. A memory leak is not a safety violation in Rust: it doesn't lead to undefined behavior. So `unsafe` code can't rely on `drop` being called. The details are in the lesson Drop order and memory leaks in chapter 09.

## Common mistakes

Writing `let _ = mutex.lock().unwrap();` expecting to hold the lock. The guard is dropped immediately. You need `let _guard = ...`.

Holding a mutex guard longer than needed, for example during a network request. Other threads wait. Copy the data you need and release the lock.

Implementing both `Drop` and `Copy` for one type. This is forbidden (E0184): with copies it would be unclear who releases the resource.

## Exercises

1. Create a vector of three `Connection` values and check in which order they are closed when it goes out of scope.
2. Write a guard `Indent` that increases a global indentation level when created and decreases it when dropped. Use a `Cell<usize>` in `thread_local!`.
3. Explain what a program prints when `Connection { id: 1 }` is passed to a function that doesn't return it, and a line is printed after the call.

## Sources

- [The Rust Programming Language, 15.3. Running Code on Cleanup with the Drop Trait](https://doc.rust-lang.org/book/ch15-03-drop.html)
- [The Rust Reference: Destructors](https://doc.rust-lang.org/reference/destructors.html)
- [`std::mem::drop`](https://doc.rust-lang.org/std/mem/fn.drop.html), [`std::mem::forget`](https://doc.rust-lang.org/std/mem/fn.forget.html)
