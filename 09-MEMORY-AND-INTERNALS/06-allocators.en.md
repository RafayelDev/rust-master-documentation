---
id: allocators
type: lesson
title: "Allocators"
level: advanced
status: review
prerequisites: [stack-and-heap, vec, unsafe-superpowers]
edition: 2024
source_hash: "e9e78d6c9c77"
---

# Allocators

When a `Vec` grows or a `Box` is created, memory is requested from the global allocator. By default it's the system allocator: `malloc` on Linux and macOS, `HeapAlloc` on Windows. You can swap it for another one with a single line, or write your own, for example to count how many times a program allocates.

## What you will learn

- How the `GlobalAlloc` trait and the `#[global_allocator]` attribute work.
- Write a wrapper allocator that counts allocations.
- When swapping the allocator pays off and how to plug in `mimalloc` or `jemalloc`.
- What arenas are and why they're faster for many small objects.

## A counting allocator

```rust
use std::alloc::{GlobalAlloc, Layout, System};
use std::sync::atomic::{AtomicUsize, Ordering};

struct Counting;

static ALLOCS: AtomicUsize = AtomicUsize::new(0);

unsafe impl GlobalAlloc for Counting {
    unsafe fn alloc(&self, layout: Layout) -> *mut u8 {
        ALLOCS.fetch_add(1, Ordering::Relaxed);
        unsafe { System.alloc(layout) }
    }

    unsafe fn dealloc(&self, ptr: *mut u8, layout: Layout) {
        unsafe { System.dealloc(ptr, layout) }
    }
}

#[global_allocator]
static GLOBAL: Counting = Counting;

fn count<T>(f: impl FnOnce() -> T) -> usize {
    let before = ALLOCS.load(Ordering::Relaxed);
    let value = f();
    let after = ALLOCS.load(Ordering::Relaxed);
    drop(value);
    after - before
}

fn main() {
    println!("collect: {}", count(|| (0..1000).collect::<Vec<i32>>()));
    println!("push: {}", count(|| {
        let mut v = Vec::new();
        for i in 0..1000 {
            v.push(i);
        }
        v
    }));
    println!("with_capacity: {}", count(|| {
        let mut v = Vec::with_capacity(1000);
        for i in 0..1000 {
            v.push(i);
        }
        v
    }));
    println!("format: {}", count(|| format!("{}-{}", 1, 2)));
}
```

```output
collect: 1
push: 9
with_capacity: 1
format: 1
```

`collect` knows the exact size of the range and allocates once. The loop with `push` starts at capacity 4 and doubles it: 4, 8, 16 … 1024, nine allocations, each copying the old data. `with_capacity` again gives a single allocation. Such a counter is useful in tests: you can check that a hot function doesn't allocate at all.

The `GlobalAlloc` methods are unsafe: the allocator must return memory of the right size and alignment, and the caller must free it with the same `Layout`. The `realloc` method isn't overridden here; its default implementation calls `alloc`, copies the data and calls `dealloc`, so every growth step hits the counter.

## Swapping the allocator

Alternative allocators are added as a dependency:

<!-- editorial: ignore-reason the example uses the external mimalloc crate; the check compiles blocks without dependencies -->
```rust,ignore
use mimalloc::MiMalloc;

#[global_allocator]
static GLOBAL: MiMalloc = MiMalloc;
```

`mimalloc` and `tikv-jemallocator` are designed for multithreaded programs with many small allocations. Whether swapping pays off depends on the workload and the platform, so measure on your application before changing the allocator.

## Arenas

An arena allocates a large block and hands out memory from it by simply bumping a pointer. Individual objects can't be freed, but the whole arena is freed at once. This fits when many small objects live equally long: syntax tree nodes while parsing a file, the data of one HTTP request. Ready-made implementations are the `bumpalo` and `typed-arena` crates. The simplest dependency-free arena is a `Vec<T>` with indices instead of pointers.

## Allocators for individual collections

The `Allocator` API, which lets you pass your own allocator to a specific `Vec` or `Box` (`Vec::new_in(alloc)`), is still unstable and available only on nightly. On stable, `bumpalo` with its own collections is used for this.

## Common mistakes

Allocating inside `GlobalAlloc::alloc`, for example through `println!` or `format!`. The allocator calls itself, and the program hangs or crashes. For debugging inside an allocator, use only atomic counters.

Swapping the allocator without measuring. For a single-threaded utility that rarely allocates there will be no difference.

Assuming `Vec::new()` allocates. An empty vector doesn't touch the allocator until the first insertion.

## Exercises

1. Add a byte counter to `Counting` and print the peak memory usage.
2. Count the allocations for `String::new()` with ten `push_str` calls and with `String::with_capacity`.
3. Write a test that checks a parsing function doesn't allocate on a buffer prepared in advance.

## Sources

- [`std::alloc`](https://doc.rust-lang.org/std/alloc/index.html)
- [`std::alloc::GlobalAlloc`](https://doc.rust-lang.org/std/alloc/trait.GlobalAlloc.html)
- [The Rust Reference: The global_allocator attribute](https://doc.rust-lang.org/reference/runtime.html#the-global_allocator-attribute)
- [`Vec`: Capacity and reallocation](https://doc.rust-lang.org/std/vec/struct.Vec.html#capacity-and-reallocation)
