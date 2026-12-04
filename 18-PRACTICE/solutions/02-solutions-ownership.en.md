---
id: solutions-ownership
type: solution
title: "Solutions: ownership and borrowing"
status: review
edition: 2024
source_hash: "c6c0929239b1"
---

# Solutions: ownership and borrowing

Solutions for the set [Exercises: ownership and borrowing](../exercises/02-exercises-ownership.en.md). If your solution differs but compiles, prints the same output and doesn't copy data without need, it is correct too.

## Solutions

### 1. The string after the call

```rust
fn print_len(s: &str) {
    println!("{}", s.len());
}

let s = String::from("ownership");
print_len(&s);
print_len(&s);
```

```output
9
9
```

In the original code the parameter had type `String`, so the first call moved the string into the function. When `print_len` returned, the string was destroyed, and there was nothing left to pass to the second call. The function only reads the string, so a reference is enough. A `&str` parameter is better than `&String`: it accepts both `&String` and string literals.

### 2. The first element and `push`

```rust
let mut v = vec![1, 2, 3];
let first = v[0];
v.push(4);
println!("{first} {v:?}");
```

```output
1 [1, 2, 3, 4]
```

`v[0]` without `&` copies the number: `i32` implements the `Copy` trait. `first` no longer refers to the vector, and `push` conflicts with nothing. In the original code `first` would point into the vector's buffer. When the buffer runs out of room, `push` makes a new allocation and frees the old buffer, and `first` would point into freed memory.

If the elements don't implement `Copy`, a `String` for instance, there are two ways: call `v[0].clone()`, or read the element through a reference and finish with it before `push`.

### 3. Swap the ends

```rust
fn swap_ends(v: &mut Vec<i32>) {
    if v.len() < 2 {
        return;
    }
    let last = v.len() - 1;
    v.swap(0, last);
}

let mut v = vec![1, 2, 3, 4];
swap_ends(&mut v);
println!("{v:?}");

let mut empty: Vec<i32> = Vec::new();
swap_ends(&mut empty);
println!("{empty:?}");
```

```output
[4, 2, 3, 1]
[]
```

The length check is needed because for an empty vector `v.len() - 1` overflows `usize`, and the program panics in a debug build. For a one-element vector `swap(0, 0)` would do no harm, but the early return makes the intent explicit.

The index of the last element is computed on its own line for a reason. Writing `v.swap(0, v.len() - 1)` here fails with E0502: `swap` is a slice method, and to call it Rust first takes a mutable reference to the vector's contents, and only then evaluates the argument `v.len()`, which needs a shared reference. The separate `last` variable finishes the read before the mutation starts; mutability and reading never overlap.

### 4. Drop order

```rust
struct Noisy(&'static str);

impl Drop for Noisy {
    fn drop(&mut self) {
        println!("drop {}", self.0);
    }
}

fn take(n: Noisy) {
    println!("take {}", n.0);
}

let a = Noisy("a");
let _b = Noisy("b");
take(a);
println!("after take");
```

```output
take a
drop a
after take
drop b
```

`take(a)` moves the value into the parameter `n`. Now `n` owns it, and the scope of `n` is the body of `take`. The value is destroyed when `take` returns, that is, before `after take`. `_b` was never moved and is destroyed at the end of `main`.

A common mistake is to expect `drop a` at the end of `main`, next to `drop b`. That would happen if `take` took a reference `&Noisy`.
