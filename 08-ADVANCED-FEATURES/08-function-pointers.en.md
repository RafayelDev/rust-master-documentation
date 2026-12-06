---
id: function-pointers
type: lesson
title: "Function pointers and returning closures"
level: intermediate
status: review
prerequisites: [closures, trait-objects]
edition: 2024
source_hash: "6ef5bad05993"
---

# Function pointers and returning closures

A function can be passed as a value: `items.iter().map(str::len)` passes `str::len` to `map`. The type of such a value is a function pointer, `fn(&str) -> usize`. It resembles a closure but captures no environment. This lesson explains when to use `fn` and when a generic `F: Fn`, and how to return a closure from a function.

## What you will learn

- Store functions in variables, arrays and fields with the `fn(...) -> ...` type.
- Understand how function pointers relate to the `Fn`, `FnMut`, `FnOnce` traits.
- Return closures with `impl Fn` and `Box<dyn Fn>`.

## The fn type

```rust
fn double(x: i32) -> i32 {
    x * 2
}

fn square(x: i32) -> i32 {
    x * x
}

let ops: [(&str, fn(i32) -> i32); 3] = [("double", double), ("square", square), ("negate", |x| -x)];

for (name, op) in ops {
    println!("{name}: {}", op(7));
}

let lens: Vec<usize> = ["кот", "dog"].iter().map(|s| s.len()).collect();
let lens2: Vec<usize> = ["кот", "dog"].into_iter().map(str::len).collect();
println!("{lens:?} {lens2:?}");
println!("{}", size_of::<fn(i32) -> i32>());
```

```output
double: 14
square: 49
negate: -7
[6, 3] [6, 3]
8
```

`fn(i32) -> i32` is a function pointer type whose size equals the size of an address. The closure `|x| -x` fit too: a closure that captures nothing coerces to `fn`. A closure with captures doesn't, because it needs somewhere to keep the captured data.

A function pointer implements all three traits `Fn`, `FnMut` and `FnOnce`. So a function taking `impl Fn(i32) -> i32` accepts both `double` and a closure.

Constructors of tuple structs and enum variants are functions too: `vec.into_iter().map(Some)` turns the elements into `Option` values.

## Returning a closure

Each closure has its own unnamed type, so there are two ways to return one:

```rust
fn adder(n: i32) -> impl Fn(i32) -> i32 {
    move |x| x + n
}

fn pick(op: &str) -> Box<dyn Fn(i32) -> i32> {
    match op {
        "inc" => Box::new(|x| x + 1),
        "scale" => {
            let k = 10;
            Box::new(move |x| x * k)
        }
        _ => Box::new(|x| x),
    }
}

let add5 = adder(5);
println!("{}", add5(1));

let pipeline: Vec<Box<dyn Fn(i32) -> i32>> = vec![pick("inc"), pick("scale"), Box::new(adder(-3))];
let result = pipeline.iter().fold(4, |acc, f| f(acc));
println!("{result}");
```

```output
6
47
```

`impl Fn` fits when the function returns the same closure every time: a call with no allocation, inlining possible. If the branches return different closures, their types differ, and you need `Box<dyn Fn>`. `move` transfers `n` and `k` into the closure: without it the closure would refer to a local variable that disappears after the return (E0373).

## fn or F: Fn

- A generic parameter `F: Fn(i32) -> i32` accepts functions and any closures, including ones with captures. The call is direct, but each closure type gets its own copy of the code.
- `fn(i32) -> i32` accepts only functions and closures without captures. There's one type; it can be stored in an array or a static table, or passed to C over FFI.
- `&dyn Fn(i32) -> i32` or `Box<dyn Fn>` accepts everything, but the call goes through a method table.

In ordinary code start with `impl Fn`. The `fn` type is for handler tables and interop with C.

## Common mistakes

Declaring a parameter as `fn(i32) -> i32` and being surprised that a capturing closure doesn't fit (E0308). Use `impl Fn(i32) -> i32`.

Forgetting `move` in a returned closure. The compiler reports E0373 and suggests adding `move`.

Returning `impl Fn` from a function with several branches where the closures differ. Each closure is a separate type, and E0308 follows.

## Exercises

1. Make a command table `[(&str, fn(&[f64]) -> f64)]` with `sum`, `mean`, `max` functions and call a command by name.
2. Write `fn compose(f: impl Fn(i32) -> i32, g: impl Fn(i32) -> i32) -> impl Fn(i32) -> i32`.
3. Write `fn counter() -> impl FnMut() -> u32` that returns the next number on each call.

## Sources

- [The Rust Programming Language, 20.4. Advanced Functions and Closures](https://doc.rust-lang.org/book/ch20-04-advanced-functions-and-closures.html)
- [The Rust Reference: Function pointer types](https://doc.rust-lang.org/reference/types/function-pointer.html)
- [`std::ops::Fn`](https://doc.rust-lang.org/std/ops/trait.Fn.html)
