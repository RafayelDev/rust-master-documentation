---
id: raw-pointers
type: lesson
title: "Raw pointers"
level: advanced
status: review
prerequisites: [unsafe-superpowers]
edition: 2024
source_hash: "dca2f5e2f540"
---

# Raw pointers

`*const T` and `*mut T` are pointers without guarantees: they can be null, dangling, unaligned, and the compiler doesn't track how many of them point to the same data. Creating such a pointer is safe; dereferencing it is allowed only in `unsafe`. Raw pointers are needed for FFI, for your own data structures, and where the borrowing rules are too strict for correct code.

## What you will learn

- Create raw pointers from references and with `&raw const` / `&raw mut`.
- Dereference, offset and compare pointers.
- Understand the rules under which dereferencing is correct.
- Use `NonNull<T>` and the `read`, `write`, `copy_nonoverlapping` methods.

## Creating and dereferencing

```rust
let mut value = 10;
let p_const: *const i32 = &value;
let p_mut: *mut i32 = &mut value;

println!("{}", p_const == p_mut as *const i32);

unsafe {
    *p_mut += 5;
    println!("{}", *p_const);
}

let null: *const i32 = std::ptr::null();
println!("{}", null.is_null());
```

```output
true
15
true
```

A reference converts to a pointer implicitly. A `*const` and a `*mut` pointer to the same data exist at the same time: the compiler doesn't track them. Making sure a write through `p_mut` doesn't conflict with live references is the programmer's responsibility.

## Pointer arithmetic

```rust
let data = [10u16, 20, 30, 40];
let base = data.as_ptr();

let third = unsafe { *base.add(2) };
let distance = unsafe { base.add(3).offset_from(base) };
println!("{third} {distance}");

let bytes = base as *const u8;
println!("{}", unsafe { *bytes.add(2) });
```

```output
30 3
20
```

`add(n)` moves the pointer by `n` elements, not bytes: for `u16` that's 2 bytes per step. The result must stay within the same allocated block (or point just past its end), otherwise it's undefined behavior already at the computation, even without a dereference. Casting to `*const u8` gives byte access; the array's third byte is the low byte of the number 20 on a little-endian platform.

## Rules for a correct dereference

Dereferencing `*p` is correct only if all of the following hold:

- the pointer isn't null and is aligned for `T`;
- it points to a live, initialized value of type `T`;
- it doesn't break the aliasing rules: while a `&T` to the data exists, you can't write through a `*mut T`, and while a `&mut T` exists, you can neither read nor write through other pointers.

The last rule is a frequent source of bugs that don't show up in tests: the code "works" until the optimizer takes advantage of the assumption that a `&mut` is unique.

## &raw and uninitialized memory

To get a pointer to a field without creating an intermediate reference, use `&raw const` and `&raw mut`. This matters for packed structs and for uninitialized memory, where creating a reference is undefined behavior in itself:

```rust
use std::mem::MaybeUninit;

#[derive(Debug)]
struct Point {
    x: i32,
    y: i32,
}

let mut slot = MaybeUninit::<Point>::uninit();
let p = slot.as_mut_ptr();
unsafe {
    (&raw mut (*p).x).write(3);
    (&raw mut (*p).y).write(4);
}
let point = unsafe { slot.assume_init() };
println!("{point:?}");
```

```output
Point { x: 3, y: 4 }
```

`MaybeUninit<T>` holds memory for a `T` without requiring it to be initialized. The fields are written through `write` via a pointer, and only after that does `assume_init` turn the memory into a real value.

## NonNull

`NonNull<T>` is a `*mut T` pointer that is guaranteed to be non-null. Thanks to that, `Option<NonNull<T>>` takes as much space as a pointer. `Box`, `Vec`, `Rc` and most hand-written data structures use it, such as linked list nodes.

## Common mistakes

Returning a pointer to a local variable. After the function returns it's dangling, and dereferencing it reads someone else's data.

Creating a `&mut T` from a pointer while another reference to the same data exists. Even if no write happens, that's already a violation of the rules.

Using `transmute` between pointers and integers. For that there are `ptr.addr()`, `ptr::with_exposed_provenance` and `as usize` casts; the pointer provenance rules are described in the `std::ptr` documentation.

## Exercises

1. Write a function that reverses a slice with two pointers moving in from the ends, and test it on `[1, 2, 3, 4, 5]`.
2. Use `ptr::copy_nonoverlapping` to copy the first half of an array into the second.
3. Create an `Option<NonNull<i32>>` and check that its size equals the size of a `*mut i32`.

## Sources

- [The Rust Programming Language, 20.1. Dereferencing a Raw Pointer](https://doc.rust-lang.org/book/ch20-01-unsafe-rust.html#dereferencing-a-raw-pointer)
- [`std::ptr`](https://doc.rust-lang.org/std/ptr/index.html)
- [`std::mem::MaybeUninit`](https://doc.rust-lang.org/std/mem/union.MaybeUninit.html)
- [`std::ptr::NonNull`](https://doc.rust-lang.org/std/ptr/struct.NonNull.html)
- [The Rust Reference: Raw borrow operators](https://doc.rust-lang.org/reference/expressions/operator-expr.html#raw-borrow-operators)
