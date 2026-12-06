---
id: from-cpp
type: guide
title: "Rust for C and C++ programmers"
status: review
source_hash: "079978d2b07e"
---

# Rust for C and C++ programmers

Rust was built for the same jobs as C++: memory management without a garbage collector, abstractions without overhead, predictable data layout. RAII, moves, templates and smart pointers are familiar to you. What's new is that the rules you follow in C++ through discipline and sanitizers are checked here by the compiler, and you can break them only inside an `unsafe` block.

## Mapping the concepts

| C / C++ | Rust | Where to read |
|---|---|---|
| `std::unique_ptr<T>` | `Box<T>` | ["Box<T> and recursive types"](../../08-ADVANCED-FEATURES/01-smart-pointers-box.en.md) |
| `std::shared_ptr<T>` / `weak_ptr` | `Rc<T>` / `Weak<T>`, `Arc<T>` across threads | ["Rc and Arc: shared ownership"](../../08-ADVANCED-FEATURES/02-rc-and-arc.en.md) |
| `T&`, `const T&` | `&mut T`, `&T` with borrow checking | ["References and borrowing"](../../04-OWNERSHIP-SYSTEM/04-references-and-borrowing.en.md) |
| `std::move` | a move by default, with no "empty" source object | ["Move, Copy and Clone"](../../04-OWNERSHIP-SYSTEM/03-move-copy-clone.en.md) |
| copy constructor | `Clone` (an explicit call) or `Copy` (a bitwise copy) | ["Move, Copy and Clone"](../../04-OWNERSHIP-SYSTEM/03-move-copy-clone.en.md) |
| destructor | `Drop` | ["Drop and RAII"](../../04-OWNERSHIP-SYSTEM/09-drop-and-raii.en.md) |
| templates | generics with trait bounds | ["Generics"](../../07-GENERICS-AND-TRAITS/01-generics.en.md), ["Trait bounds and where clauses"](../../07-GENERICS-AND-TRAITS/03-trait-bounds.en.md) |
| C++20 concepts | traits | ["Traits"](../../07-GENERICS-AND-TRAITS/02-traits.en.md) |
| virtual functions | `dyn Trait` | ["Trait objects and dyn"](../../07-GENERICS-AND-TRAITS/07-trait-objects.en.md) |
| `std::variant` | an `enum` with data and `match` | ["Enums"](../../05-DATA-STRUCTURES/03-enums.en.md) |
| `std::optional`, `nullptr` | `Option<T>` | ["Option instead of null"](../../05-DATA-STRUCTURES/04-option.en.md) |
| exceptions | `Result<T, E>`; a panic for programmer errors | ["Result and the ? operator"](../../06-ERROR-HANDLING/02-result-and-question-mark.en.md) |
| `std::mutex` with data next to it | `Mutex<T>`, the data inside the lock | ["Mutex, RwLock and Arc"](../../10-CONCURRENCY-AND-ASYNC/04-shared-state.en.md) |
| header files | modules, no separate declarations | ["Modules, paths and visibility"](../../03-RUST-FUNDAMENTALS/09-modules-and-paths.en.md) |
| CMake, vcpkg, Conan | Cargo | ["Packages, crates and modules"](../../12-CARGO-AND-ECOSYSTEM/01-packages-and-crates.en.md) |
| `-fsanitize=address,undefined` | the compiler for safe code; Miri for `unsafe` | ["Undefined behavior and Miri"](../../11-UNSAFE-AND-FFI/04-undefined-behavior-and-miri.en.md) |

## What the compiler won't let through

### Use after move

In C++ an object after `std::move` is left in a "valid but unspecified" state, and accessing it compiles. In Rust a moved-from variable is unavailable:

```rust,compile_fail,E0382
fn consume(v: Vec<i32>) -> usize {
    v.len()
}

fn main() {
    let v = vec![1, 2, 3];
    let n = consume(v);
    println!("{n} {}", v.len());
}
```

No destructor runs for the moved-from value, so `Drop` needs no "empty" state and no checks for it.

### Iterator invalidation

A classic C++ bug: pushing to a vector while a loop is walking it. In Rust the loop holds a borrow of the vector, and you can't change it:

```rust,compile_fail,E0502
fn main() {
    let mut v = vec![1, 2, 3];
    for x in &v {
        if *x == 2 {
            v.push(4);
        }
    }
}
```

The fix is the same as in careful C++: collect the changes separately and apply them after the loop, or iterate by index.

### Dangling references

A reference can't outlive what it points to. Returning a reference to a local variable is a compile error, not a warning. How the compiler tracks this is explained in ["Lifetimes: the basics"](../../04-OWNERSHIP-SYSTEM/06-lifetimes-basics.en.md).

### Data races

A type can be sent to another thread only if it's `Send`, and shared between threads only if it's `Sync`. `Rc` isn't `Send`, so you can't accidentally share a reference count without atomics. Details are in ["Send and Sync"](../../10-CONCURRENCY-AND-ASYNC/05-send-and-sync.en.md).

## What works differently

- No data inheritance. Shared behavior is described with traits, shared data with composition. C++ class hierarchies usually become an `enum` (if the set of variants is closed) or `dyn Trait` (if it's open).
- No function overloading and no default arguments. Instead there are different names (`new`, `with_capacity`), traits (`From`) and settings structs.
- No implicit conversions. A `u32` doesn't turn into a `u64` on its own; write `u64::from(x)` or `x as u64`. `as` between numbers truncates silently, so use `try_from` for checked conversions.
- No constructors. There are ordinary functions `fn new(...) -> Self`, and you can't create a partially initialized object.
- Integer overflow is defined. In a debug build it panics, in release it wraps by default. Neither mode has undefined behavior. See ["Arithmetic, casts and overflow"](../../03-RUST-FUNDAMENTALS/08-arithmetic-and-overflow.en.md).
- Struct layout isn't guaranteed. The compiler may reorder fields. For C compatibility write `#[repr(C)]`. See ["Memory layout: size, alignment, repr"](../../09-MEMORY-AND-INTERNALS/01-memory-layout.en.md).
- Generic code is checked at definition. An error in a C++ template surfaces when a type is substituted; a generic Rust function is checked once against its trait bounds. The price: everything the function does with `T` has to be declared in the bounds.

## Example: RAII and a lock

In C++ `std::lock_guard` protects a mutex, but the data sits next to it, and nothing stops you from touching it without the lock. In Rust the data lives inside the `Mutex`, and the only way to reach it is through the guard:

```rust
use std::sync::{Arc, Mutex};
use std::thread;

fn main() {
    let total = Arc::new(Mutex::new(0u64));
    let mut handles = Vec::new();
    for i in 1..=4 {
        let total = Arc::clone(&total);
        handles.push(thread::spawn(move || {
            let mut guard = total.lock().unwrap();
            *guard += i;
        }));
    }
    for h in handles {
        h.join().unwrap();
    }
    println!("{}", total.lock().unwrap());
}
```

```output
10
```

The guard releases the lock in `Drop`, like `lock_guard`. The difference is that code without `lock()` simply has no access to the number inside.

## When you need `unsafe`

Raw pointers, calls to C functions, manual memory management and `union` are available inside `unsafe`. Good practice is to hide `unsafe` behind a safe interface and record in a `// SAFETY:` comment why the conditions hold. The chapter starting with ["What unsafe allows"](../../11-UNSAFE-AND-FFI/01-unsafe-superpowers.en.md) covers this in detail, and ["Calling C from Rust"](../../11-UNSAFE-AND-FFI/05-ffi-calling-c.en.md) and ["bindgen and cbindgen"](../../11-UNSAFE-AND-FFI/07-bindgen-and-cbindgen.en.md) show how to connect existing C and C++ code.

## Where to go next

- Moving an existing project over piece by piece: ["Migrating a codebase to Rust incrementally"](../../15-SOFTWARE-ARCHITECTURE/07-incremental-migration.en.md).
- How Rust lays data out in memory and what abstractions cost: ["Memory layout: size, alignment, repr"](../../09-MEMORY-AND-INTERNALS/01-memory-layout.en.md), ["Zero-cost abstractions in practice"](../../09-MEMORY-AND-INTERNALS/02-zero-cost-abstractions.en.md), ["Monomorphization and dynamic dispatch"](../../09-MEMORY-AND-INTERNALS/03-monomorphization-and-dispatch.en.md).
- Embedded systems without an OS: ["Programs without std"](../../16-SPECIALIZATIONS/embedded/01-no-std.en.md).
