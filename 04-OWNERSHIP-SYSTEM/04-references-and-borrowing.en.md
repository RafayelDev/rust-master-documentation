---
id: references-and-borrowing
type: lesson
title: "References and borrowing"
level: beginner
status: review
prerequisites: [ownership-rules]
edition: 2024
source_hash: "ac85f4966a1c"
---

# References and borrowing

If a function only needs to read a string, giving it ownership of the string is awkward: it has to hand the string back, as in [Ownership rules](02-ownership-rules.en.md). Instead, the function gets a reference. A reference points to a value without owning it, so the value stays with its owner. Creating a reference is called borrowing.

## What you will learn

- Pass values to functions by reference `&T` and by mutable reference `&mut T`.
- State the borrowing rule and recognize its violations in errors E0499 and E0502.
- Tell where a borrow ends, and reorder code so the borrow doesn't overlap a modification.
- Explain why a function can't return a reference to its own local variable.

## A reference instead of ownership

```rust
fn calculate_length(s: &String) -> usize {
    s.len()
}

let s = String::from("hello");
let len = calculate_length(&s);
println!("{s}: {len}");
```

```output
hello: 5
```

`&s` creates a reference to `s`, and the parameter of type `&String` accepts it. When the function returns, the reference disappears, not the string: `s` still owns the string and can be used after the call.

A plain reference only allows reading. For a function to change the value it needs a mutable reference `&mut`, and the variable itself must be declared with `mut` (mutability is opt-in in Rust):

```rust
fn add_suffix(s: &mut String) {
    s.push_str(", world");
}

let mut s = String::from("hello");
add_suffix(&mut s);
println!("{s}");
```

```output
hello, world
```

`&mut` shows up both in the function signature and at the call site. Reading the code, you can tell right away which calls may change the values passed in.

## The borrowing rule

At any moment a value can have either any number of plain references or exactly one mutable reference. Never both at once.

The compiler rejects two mutable references to one string:

```rust,compile_fail,E0499
let mut s = String::from("hi");
let a = &mut s;
let b = &mut s;
a.push('1');
b.push('2');
```

```console
error[E0499]: cannot borrow `s` as mutable more than once at a time
```

It also rejects a mutable reference while a plain one is alive:

```rust,compile_fail,E0502
let mut s = String::from("hi");
let r = &s;
s.push('!');
println!("{r}");
```

```console
error[E0502]: cannot borrow `s` as mutable because it is also borrowed as immutable
```

The rule protects against data races and against a more common bug: a reference to memory that was changed or freed while the reference was still alive. Whoever holds a plain reference relies on the value not changing underneath it. A mutable reference is a promise that nobody else is looking at the value while you change it.

## Where a borrow ends

A borrow lasts until the last use of the reference, not until the end of the block. The borrow checker looks at where the reference is actually needed, so this code compiles:

```rust
let mut s = String::from("hi");
let r1 = &s;
let r2 = &s;
println!("{r1} {r2}");

let r3 = &mut s;
r3.push('!');
println!("{r3}");
```

```output
hi hi
hi!
```

After `println!("{r1} {r2}")`, `r1` and `r2` are no longer used, their borrow is over, and `&mut s` conflicts with nothing. This gives a practical trick: when the compiler complains about overlapping borrows, it is often enough to reorder lines so the last read comes before the modification.

## A reference can't outlive its value

The compiler makes sure a reference never points to freed memory. Returning a reference to a local variable doesn't compile:

```rust,compile_fail,E0106
fn dangle() -> &String {
    let s = String::from("hello");
    &s
}
```

The string `s` is destroyed when `dangle` returns, and the reference would have nothing to point to. Error E0106 talks about a missing lifetime parameter. Lifetimes have their own chapter, but the compiler's hint is right even without them:

```console
help: instead, you are more likely to want to return an owned value
  |
2 -     fn dangle() -> &String {
2 +     fn dangle() -> String {
```

Return the string itself, and ownership passes to the caller.

## Common mistakes

**A reference to a vector element, then `push`.** The most frequent borrowing error among beginners:

```rust,compile_fail,E0502
let mut v = vec![1, 2, 3];
let first = &v[0];
v.push(4);
println!("{first}");
```

It looks as if appending at the end leaves the first element alone. But if the vector's buffer is full, `push` performs a new allocation, moves the elements there and frees the old buffer, and `first` would point into freed memory. The fix: read the element before `push`, or copy it (`let first = v[0];` for an `i32`).

**Modifying the collection a loop iterates over.** `for x in &v { v.push(*x); }` gives the same E0502: the loop holds a reference to the vector for the whole iteration. Collect the new elements into a separate vector and append them after the loop.

**`&String` as a function parameter.** It works, but a function taking `&str` accepts more: `&String`, string literals and parts of strings. The next lesson of the chapter, [Slices](05-slices.en.md), explains why a string slice is the better parameter type.

## Exercises

1. Write `fn longest_len(a: &String, b: &String) -> usize` that returns the length of the longer string. Make sure both strings can be printed after the call.
2. Fix the vector-and-`push` example without changing the element type, so that the program prints `1`.
3. In the example from the section on where a borrow ends, move `println!("{r1} {r2}")` after `r3.push('!')`. What error does the compiler give, and why?

More tasks are in the set [Exercises: ownership and borrowing](../18-PRACTICE/exercises/02-exercises-ownership.en.md).

## Sources

- [The Rust Programming Language, 4.2. References and Borrowing](https://doc.rust-lang.org/book/ch04-02-references-and-borrowing.html)
- [The Rust Reference: Pointer types](https://doc.rust-lang.org/reference/types/pointer.html)
- [Error E0499](https://doc.rust-lang.org/error_codes/E0499.html), [E0502](https://doc.rust-lang.org/error_codes/E0502.html), [E0106](https://doc.rust-lang.org/error_codes/E0106.html)
