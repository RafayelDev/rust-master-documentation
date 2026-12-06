---
id: variables-and-mutability
type: lesson
title: "Variables, mutability and shadowing"
level: beginner
status: review
prerequisites: [first-project]
edition: 2024
source_hash: "e88590cc1d52"
---

# Variables, mutability and shadowing

This code does not compile:

```rust,compile_fail,E0384
let count = 0;
count += 1;
println!("{count}");
```

The compiler reports `cannot assign twice to immutable variable` and suggests `let mut count`. In Rust variables are immutable by default. Mutability has to be declared explicitly, and then the declaration alone shows which values in a function change.

## What you will learn

- Declare immutable and mutable variables and understand when `mut` is needed.
- Tell shadowing apart from changing a variable.
- Declare constants and statics.

## let and mut

`let` binds a name to a value. The type is usually inferred from the value, but it can be given after a colon:

```rust
let width = 1920;
let height: u32 = 1080;
let mut frames = 0;
frames += 60;
println!("{width}x{height}, {frames} кадров");
```

```output
1920x1080, 60 кадров
```

`mut` applies to the binding, not to the value: `let mut frames` allows assigning new values to `frames` and calling methods that change the value through `&mut self`. Without `mut` you can't even call `push` on a vector.

A variable can be declared without a value and assigned later, but it can't be read before the assignment. The compiler tracks this across all branches:

```rust
let label;
let score = 87;
if score >= 50 {
    label = "сдано";
} else {
    label = "не сдано";
}
println!("{label}");
```

```output
сдано
```

Here `label` needs no `mut`: the value is assigned exactly once on each execution path.

## Shadowing

Another `let` with the same name creates a new variable that shadows the old one:

```rust
let input = "  42 ";
let input = input.trim();
let input: i32 = input.parse().unwrap();
println!("{}", input + 1);
```

```output
43
```

These are three different variables, and their types differ: `&str`, `&str` again and `i32`. Shadowing is handy when a value goes through several transformations and the intermediate versions are no longer needed: you don't have to invent names like `input_str` and `input_num`.

The difference from `mut`: a mutable variable can't change its type, while a shadowed one can. Also, shadowing does not change the previous value: if a reference to it still exists, it sees the old value.

Shadowing lasts until the end of the block. After the block the outer variable is visible again:

```rust
let level = 1;
{
    let level = level * 10;
    println!("внутри: {level}");
}
println!("снаружи: {level}");
```

```output
внутри: 10
снаружи: 1
```

## Constants and statics

```rust
const MAX_CONNECTIONS: usize = 1024;
static GREETING: &str = "hello";

println!("{MAX_CONNECTIONS} {GREETING}");
```

```output
1024 hello
```

`const` is a value computed at compile time and substituted at every place of use. A constant's type is always written out. Constant names are written in upper case with underscores.

`static` is a variable with a single memory address for the whole run of the program. It is used when exactly one instance is needed, for example a global counter of an atomic type. A mutable `static mut` requires `unsafe` on every access, and new code uses atomic types or a `Mutex` instead.

## Common mistakes

Putting `mut` on every variable just in case. The compiler warns `variable does not need to be mutable`, and the reader has to hunt for where the value changes. Add `mut` only when the compiler asks for it.

Confusing shadowing with assignment inside a block. `let x = x + 1;` inside an `if` creates a new variable visible only in that block; after the block `x` is unchanged. If you need to change the outer variable, declare it with `mut` and write `x += 1;`.

Using a variable before initialization:

```rust,compile_fail,E0381
let total: i32;
let ready = false;
if ready {
    total = 10;
}
println!("{total}");
```

If `ready` is false, `total` gets no value. Assign a value in every branch or set it right away.

## Exercises

1. Declare a vector without `mut` and call `push` on it. Read the compiler message and fix the code.
2. Parse an `f64` from the string `"3.5"` and multiply it by two, shadowing a single name.
3. Explain what the program prints, then check yourself: `let x = 5; let x = x * 2; { let x = x + 1; } println!("{x}");`.

## Sources

- [The Rust Programming Language, 3.1. Variables and Mutability](https://doc.rust-lang.org/book/ch03-01-variables-and-mutability.html)
- [The Rust Reference: Statements, let](https://doc.rust-lang.org/reference/statements.html#let-statements)
- [The Rust Reference: Constant items](https://doc.rust-lang.org/reference/items/constant-items.html), [Static items](https://doc.rust-lang.org/reference/items/static-items.html)
