---
id: exercises-ownership
type: exercise
title: "Exercises: ownership and borrowing"
level: beginner
status: review
edition: 2024
source_hash: "db79a93ca74c"
---

# Exercises: ownership and borrowing

Tasks for the lessons [Ownership rules](../../04-OWNERSHIP-SYSTEM/02-ownership-rules.en.md) and [References and borrowing](../../04-OWNERSHIP-SYSTEM/04-references-and-borrowing.en.md). Solve them in order: each one builds on the previous ones. Put the code into the `main` function of a new Cargo project. Solutions with explanations are in the [solution set](../solutions/02-solutions-ownership.en.md).

## Tasks

### 1. The string after the call

This code fails to compile with error E0382:

```rust,compile_fail,E0382
fn print_len(s: String) {
    println!("{}", s.len());
}

let s = String::from("ownership");
print_len(s);
print_len(s);
```

Change only the signature of `print_len` and the call sites so the program prints `9` twice. Don't use `clone`.

Done when: the code compiles, prints `9` on two lines, and you can explain why the original version moved the string.

### 2. The first element and `push`

```rust,compile_fail,E0502
let mut v = vec![1, 2, 3];
let first = &v[0];
v.push(4);
println!("{first} {v:?}");
```

Fix the code so it prints `1 [1, 2, 3, 4]`. Keep `push` before `println!`.

Done when: the program prints the right line, and you can say what would have happened to the `first` reference if the compiler had accepted the original code.

### 3. Swap the ends

Complete the function that swaps the first and last elements of a vector:

```rust
fn swap_ends(v: &mut Vec<i32>) {
    todo!()
}
```

For `vec![1, 2, 3, 4]` the result after the call must be `[4, 2, 3, 1]`. An empty vector and a one-element vector are left unchanged, and the function must not panic.

Done when: all three cases work, and the function changes the vector through the reference instead of returning it.

### 4. Drop order

Without running the code, write down what it prints:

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

Done when: you have written four lines of output, compared them with the real output, and explained why `drop a` comes before `after take`.

## Sources

- [The Rust Programming Language, chapter 4](https://doc.rust-lang.org/book/ch04-00-understanding-ownership.html)
- [`Vec::swap` documentation](https://doc.rust-lang.org/std/vec/struct.Vec.html#method.swap)
