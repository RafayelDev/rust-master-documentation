---
id: safe-abstractions
type: lesson
title: "Safe abstractions over unsafe code"
level: advanced
status: review
prerequisites: [raw-pointers]
edition: 2024
source_hash: "64255672752a"
---

# Safe abstractions over unsafe code

`Vec`, `String`, `HashMap`, `Mutex` are written with `unsafe` inside, yet you can use them without a single `unsafe` block. The whole ecosystem works this way: unsafe code is concentrated in small modules that maintain an invariant and expose a safe interface. The rule is simple and strict: no sequence of calls to a module's safe functions may lead to undefined behavior.

## What you will learn

- What a type invariant is and why the module boundary guards it.
- Write a safe wrapper over an unsafe operation, using `split_at_mut` as an example.
- Implement a small collection on `MaybeUninit` with a safe API.
- Test your abstraction against unexpected inputs and panics.

## split_at_mut

Safe Rust won't let you take two mutable references to one slice, even to different parts of it:

```rust,compile_fail,E0499
fn split(v: &mut [i32], mid: usize) -> (&mut [i32], &mut [i32]) {
    (&mut v[..mid], &mut v[mid..])
}
```

The compiler doesn't understand that the ranges don't overlap. We do, and we can promise it:

```rust
fn split_halves(v: &mut [i32], mid: usize) -> (&mut [i32], &mut [i32]) {
    assert!(mid <= v.len(), "mid за пределами среза");
    let len = v.len();
    let ptr = v.as_mut_ptr();
    // SAFETY: mid <= len is checked above, so both ranges lie inside v
    // and don't overlap; the results' lifetime is tied to the borrow of v.
    unsafe {
        (
            std::slice::from_raw_parts_mut(ptr, mid),
            std::slice::from_raw_parts_mut(ptr.add(mid), len - mid),
        )
    }
}

let mut data = [1, 2, 3, 4, 5];
let (left, right) = split_halves(&mut data, 2);
left[0] = 10;
right[0] = 30;
println!("{data:?}");
```

```output
[10, 2, 30, 4, 5]
```

This function is safe for any arguments: a bad `mid` causes a panic, not an out-of-bounds access. It is the `assert!` that makes it safe; without it, `split_halves(&mut data, 100)` would create a slice beyond the memory. The standard library's `slice::split_at_mut` is implemented exactly this way.

## A collection with an invariant

```rust
use std::mem::MaybeUninit;

pub struct StackVec<T, const N: usize> {
    items: [MaybeUninit<T>; N],
    len: usize,
}

impl<T, const N: usize> StackVec<T, N> {
    pub fn new() -> Self {
        StackVec { items: [const { MaybeUninit::uninit() }; N], len: 0 }
    }

    pub fn push(&mut self, value: T) -> Result<(), T> {
        if self.len == N {
            return Err(value);
        }
        self.items[self.len].write(value);
        self.len += 1;
        Ok(())
    }

    pub fn pop(&mut self) -> Option<T> {
        if self.len == 0 {
            return None;
        }
        self.len -= 1;
        // SAFETY: elements with index < the old len are initialized,
        // and after decrementing len this element is no longer considered live.
        Some(unsafe { self.items[self.len].assume_init_read() })
    }

    pub fn as_slice(&self) -> &[T] {
        // SAFETY: the first len elements are initialized, and MaybeUninit<T>
        // has the same memory representation as T.
        unsafe { std::slice::from_raw_parts(self.items.as_ptr().cast::<T>(), self.len) }
    }
}

impl<T, const N: usize> Drop for StackVec<T, N> {
    fn drop(&mut self) {
        while self.pop().is_some() {}
    }
}

let mut s: StackVec<String, 2> = StackVec::new();
s.push("a".into()).unwrap();
s.push("b".into()).unwrap();
println!("{:?}", s.push("c".into()));
println!("{:?}", s.as_slice());
println!("{:?} {}", s.pop(), s.as_slice().len());
```

```output
Err("c")
["a", "b"]
Some("b") 1
```

The invariant: elements `items[0..len]` are initialized, the rest aren't. Every `unsafe` block relies on it, and only this module's methods maintain it. That's why the fields are private: if `len` were public, outside code could write `s.len = 2` on an empty collection, and `as_slice` would read uninitialized memory without any `unsafe` on the user's side.

`Drop` is needed to destroy the live elements: `MaybeUninit` destroys nothing by itself, and without it the strings would leak.

## Testing an abstraction

- Go through the edge cases: an empty collection, a full one, capacity 0.
- Think about a panic in the middle of a method: if `T::clone` or a user closure panics, does the invariant still hold? Update `len` so that a panic at any point leaves a consistent state.
- Run the tests under Miri (lesson [Undefined behavior and Miri](04-undefined-behavior-and-miri.en.md)): it detects reads of uninitialized memory and aliasing violations.

## Common mistakes

Making fields the invariant depends on public, or giving `&mut` access to them.

Checking a precondition only with `debug_assert!`. A release build won't have the check, and the safe function becomes unsafe.

Forgetting that user code (closures, trait implementations like `Ord` or `Hash`) may panic or behave incorrectly. A safe abstraction must not allow undefined behavior even with a "wrong" `Ord` implementation.

## Exercises

1. Add a method `fn clear(&mut self)` to `StackVec` and check that `Drop` runs for each element.
2. Implement `split_halves` for a generic `&mut [T]`.
3. Write a test with a type whose `Drop` counts calls, and check that `StackVec` drops each element exactly once.

## Sources

- [The Rust Programming Language, 20.1. Creating a Safe Abstraction over Unsafe Code](https://doc.rust-lang.org/book/ch20-01-unsafe-rust.html#creating-a-safe-abstraction-over-unsafe-code)
- [The Rustonomicon: Working with Unsafe](https://doc.rust-lang.org/nomicon/working-with-unsafe.html)
- [The Rustonomicon: Implementing Vec](https://doc.rust-lang.org/nomicon/vec/vec.html)
- [`slice::split_at_mut`](https://doc.rust-lang.org/std/primitive.slice.html#method.split_at_mut)
