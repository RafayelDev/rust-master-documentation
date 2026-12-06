---
id: control-flow
type: lesson
title: "Conditionals and loops"
level: beginner
status: review
prerequisites: [expressions-and-statements]
edition: 2024
source_hash: "72d9f704f091"
---

# Conditionals and loops

Rust has three loops: `loop`, `while` and `for`. Most of the time you will write `for` over an iterator, because it can't go past the end of a collection. There is one conditional, `if`, and it requires a value of type `bool`.

## What you will learn

- Write conditionals and use `if` as a value.
- Choose between `loop`, `while` and `for`.
- Return a value from `loop` and break out of nested loops with labels.

## if

The condition isn't wrapped in parentheses, and the body is always in braces, even for a single line:

```rust
let disk_used = 0.93;
if disk_used > 0.9 {
    println!("критично");
} else if disk_used > 0.75 {
    println!("предупреждение");
} else {
    println!("норма");
}
```

```output
критично
```

The condition must be a `bool`. An integer, an `Option` or a string in a condition doesn't turn into a boolean; you need an explicit comparison: `if count != 0`, `if name.is_empty()`, `if opt.is_some()`.

## loop

`loop` repeats until a `break` stops it. `break` can return a value, and then `loop` becomes an expression.

```rust
let mut attempt = 0;
let result = loop {
    attempt += 1;
    if attempt * attempt > 50 {
        break attempt;
    }
};
println!("{result}");
```

```output
8
```

Choose `loop` when the exit condition is checked in the middle of the body, or when the loop is meant to be infinite, such as a server's main loop.

## while

```rust
let mut n = 27u64;
let mut steps = 0;
while n != 1 {
    n = if n % 2 == 0 { n / 2 } else { 3 * n + 1 };
    steps += 1;
}
println!("{steps}");
```

```output
111
```

`while` fits when the number of repetitions isn't known in advance and the condition is checked before each step. Don't use `while` to walk a collection by index: it is slower because of the bounds check on every access, and off-by-one mistakes are easy.

## for

`for` goes over any iterator: a range, an array, a vector, the characters of a string.

```rust
for i in 1..=3 {
    print!("{i} ");
}
println!();

let langs = ["Rust", "Go", "Zig"];
for (i, name) in langs.iter().enumerate() {
    println!("{i}: {name}");
}

for i in (0..10).rev().step_by(3) {
    print!("{i} ");
}
println!();
```

```output
1 2 3 
0: Rust
1: Go
2: Zig
9 6 3 0 
```

`1..=3` includes the right bound, `1..3` does not. `enumerate` adds an index, `rev` reverses, `step_by` takes every n-th element. These are ordinary iterator methods; the lesson Iterators in chapter 05 covers them in detail.

An important detail: `for x in v` over a vector takes ownership of it, and `v` can't be used after the loop. To only read, write `for x in &v`; to change the elements, `for x in &mut v`.

## break, continue and labels

`continue` moves to the next iteration, `break` leaves the loop. In nested loops they apply to the innermost loop. To leave the outer one, give it a label:

```rust
let grid = [[1, 2, 3], [4, -5, 6], [7, 8, 9]];
let mut found = None;
'rows: for (r, row) in grid.iter().enumerate() {
    for (c, &value) in row.iter().enumerate() {
        if value < 0 {
            found = Some((r, c));
            break 'rows;
        }
    }
}
println!("{found:?}");
```

```output
Some((1, 1))
```

A label starts with an apostrophe and is placed before the loop. If the search is moved into a separate function, `return` is enough instead of `break 'rows`, and no label is needed.

## Common mistakes

Walking a vector by index with `for i in 0..v.len()` when the index isn't needed. Write `for x in &v`. If you do need the index, use `enumerate`.

Changing a vector inside a loop over it:

```rust,compile_fail,E0502
let mut v = vec![1, 2, 3];
for x in &v {
    if *x == 2 {
        v.push(4);
    }
}
```

The loop holds a reference to `v` for the whole iteration. Collect the changes separately and apply them after the loop, or use `retain` and other methods that change the whole vector.

Writing `for x in v` and then using `v`. The loop moved the vector, and the compiler reports E0382. Add `&`.

## Exercises

1. Print the numbers from 1 to 30, replacing multiples of 3 with `Fizz`, multiples of 5 with `Buzz` and multiples of both with `FizzBuzz`.
2. Using `loop` and `break` with a value, find the first Fibonacci number greater than 1000.
3. Find the first pair of horizontally adjacent equal elements in a two-dimensional array and leave both loops with a label.

## Sources

- [The Rust Programming Language, 3.5. Control Flow](https://doc.rust-lang.org/book/ch03-05-control-flow.html)
- [The Rust Reference: Loops and other breakable expressions](https://doc.rust-lang.org/reference/expressions/loop-expr.html)
- [The Rust Reference: if expressions](https://doc.rust-lang.org/reference/expressions/if-expr.html)
