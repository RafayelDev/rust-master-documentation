---
id: solutions-fundamentals
type: solution
title: "Solutions: fundamentals"
status: review
edition: 2024
source_hash: "426362b4ff6a"
---

# Solutions: fundamentals

Solutions for the set ["Exercises: fundamentals"](../exercises/01-exercises-fundamentals.en.md). If your solution differs but prints the same thing and meets the task's conditions, it's correct too.

## Solutions

### 1. A temperature table

```rust
fn to_celsius(f: f64) -> f64 {
    (f - 32.0) * 5.0 / 9.0
}

for f in (0..=100).step_by(20) {
    println!("{f:>3} °F = {:>5.1} °C", to_celsius(f as f64));
}
```

```output
  0 °F = -17.8 °C
 20 °F =  -6.7 °C
 40 °F =   4.4 °C
 60 °F =  15.6 °C
 80 °F =  26.7 °C
100 °F =  37.8 °C
```

`{:>5.1}` sets width 5 with right alignment and one decimal place. `f as f64` is needed because the range is of integers, and Rust doesn't convert numbers implicitly. The literals `32.0` and `5.0` are written with a decimal point for the same reason: `f - 32` won't compile for an `f64`.

### 2. FizzBuzz with match

```rust
for n in 1..=15 {
    let word = match (n % 3, n % 5) {
        (0, 0) => "FizzBuzz".to_string(),
        (0, _) => "Fizz".to_string(),
        (_, 0) => "Buzz".to_string(),
        _ => n.to_string(),
    };
    print!("{word} ");
}
println!();
```

```output
1 2 Fizz 4 Buzz Fizz 7 8 Fizz Buzz 11 Fizz 13 14 FizzBuzz 
```

Arms are checked top to bottom, so `(0, 0)` comes first. All `match` arms must have one type, and the number needs `to_string()` to become a `String` like the others.

### 3. Factorial without overflow

```rust
fn factorial(n: u64) -> Option<u64> {
    (1..=n).try_fold(1u64, |acc, k| acc.checked_mul(k))
}

fn main() {
    println!("{:?} {:?}", factorial(5), factorial(25));
    let mut n = 0;
    while factorial(n + 1).is_some() {
        n += 1;
    }
    println!("наибольшее n: {n}, {n}! = {}", factorial(n).unwrap());
}
```

```output
Some(120) None
наибольшее n: 20, 20! = 2432902008176640000
```

`checked_mul` returns `None` on overflow, and `try_fold` stops at the first `None`. A plain `acc * k` panics on overflow in a debug build and silently gives a wrong number in `--release`: overflow checks are off by default in the release profile. The same code as a `for` loop with `?` inside the function is also correct.

### 4. Vowels in a string

```rust
fn count_vowels(text: &str) -> usize {
    text.chars()
        .filter(|c| "аеёиоуыэюяaeiou".contains(c.to_lowercase().next().unwrap()))
        .count()
}

let s = "Привет, Rust! Ёжик";
println!("{} гласных, {} символов, {} байтов", count_vowels(s), s.chars().count(), s.len());
```

```output
5 гласных, 18 символов, 28 байтов
```

`s.len()` is the length in UTF-8 bytes: a Cyrillic letter takes 2 bytes, a Latin one 1. `chars()` walks Unicode characters. `to_lowercase()` returns an iterator because some characters have a lowercase form made of several characters. For the letters in this task the first one is enough.

### 5. The first large Fibonacci number

```rust
let (mut a, mut b, mut index) = (0u64, 1u64, 1);
let first_big = loop {
    if b > 1000 {
        break b;
    }
    (a, b) = (b, a + b);
    index += 1;
};
println!("F({index}) = {first_big}");
```

```output
F(17) = 1597
```

`break b` makes `b` the value of the whole `loop` expression, and `first_big` doesn't need to be mutable. The tuple assignment `(a, b) = (b, a + b)` updates both variables at once, without a temporary.

## Sources

- [The Rust Programming Language, chapter 3](https://doc.rust-lang.org/book/ch03-00-common-programming-concepts.html)
- [`Iterator::try_fold` documentation](https://doc.rust-lang.org/std/iter/trait.Iterator.html#method.try_fold)
