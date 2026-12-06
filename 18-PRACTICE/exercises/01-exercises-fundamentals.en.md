---
id: exercises-fundamentals
type: exercise
title: "Exercises: fundamentals"
level: beginner
status: review
edition: 2024
source_hash: "f50453aaace8"
---

# Exercises: fundamentals

Tasks for the chapter ["Rust fundamentals"](../../03-RUST-FUNDAMENTALS/README.en.md): variables, types, functions, expressions, loops, overflow. Write the code in `main` of a new Cargo project. Solutions with explanations are in the [solution set](../solutions/01-solutions-fundamentals.en.md); look there after your own version works.

## Tasks

### 1. A temperature table

Write a function `to_celsius(f: f64) -> f64` and print a table for 0, 20, 40, 60, 80 and 100 degrees Fahrenheit. The formula: `(F − 32) × 5 / 9`. Print Celsius with one decimal place, with the columns right-aligned:

```text
  0 °F = -17.8 °C
 20 °F =  -6.7 °C
```

Done when: the six-line table matches the sample format, and the step of 20 is given with `step_by` rather than by listing the values.

### 2. FizzBuzz with match

For the numbers 1 to 15, print on one line separated by spaces: `Fizz` if the number is divisible by 3, `Buzz` if by 5, `FizzBuzz` if by both, and the number itself otherwise. Use a single `match` on the tuple `(n % 3, n % 5)`, with no `if` chain.

Done when: the output ends with `14 FizzBuzz`, and the code has no `if` at all.

### 3. Factorial without overflow

```rust
fn factorial(n: u64) -> Option<u64> {
    todo!()
}
```

The function returns `None` if the result doesn't fit in a `u64`. Then find the largest `n` whose factorial still fits, and print it.

Done when: `factorial(5)` is `Some(120)`, `factorial(25)` is `None`, the program finds the largest `n` itself, and no build, debug or `--release`, panics or silently overflows.

### 4. Vowels in a string

Write `count_vowels(text: &str) -> usize` that counts Russian and English vowels, ignoring case. For the string `"Привет, Rust! Ёжик"` print the number of vowels, characters and bytes.

Done when: there are 5 vowels, and you can explain why the character and byte counts differ.

### 5. The first large Fibonacci number

Find the first Fibonacci number greater than 1000 and its index (F(1) = 1, F(2) = 1). Use a `loop` that returns the value through `break`.

Done when: the program prints the index and the value on one line, and the result of the `loop` is assigned to a variable that isn't `let mut`.

## Sources

- [The Rust Programming Language, chapter 3](https://doc.rust-lang.org/book/ch03-00-common-programming-concepts.html)
- [`u64::checked_mul` documentation](https://doc.rust-lang.org/std/primitive.u64.html#method.checked_mul)
- [`Iterator::step_by` documentation](https://doc.rust-lang.org/std/iter/trait.Iterator.html#method.step_by)
