---
id: slices
type: lesson
title: "Slices"
level: beginner
status: review
prerequisites: [references-and-borrowing]
edition: 2024
source_hash: "738022e3d174"
---

# Slices

A slice is a reference to a contiguous part of a collection: several elements of a vector, a piece of an array or part of a string. It doesn't own the data and doesn't copy it; it is a pointer to the first element plus a length. Functions that take a slice work the same way with a vector, an array and parts of them.

## What you will learn

- Create slices of vectors, arrays and strings with ranges.
- Explain how `&str` differs from `&String`, and why `&str` is better in parameters.
- Change data through a mutable slice `&mut [T]`.
- Understand why slicing a string by byte indices can panic.

## Slices of arrays and vectors

```rust
let readings = vec![12, 15, 11, 18, 20, 17];
let first_three: &[i32] = &readings[..3];
let last_two = &readings[readings.len() - 2..];
let middle = &readings[1..4];
println!("{first_three:?} {last_two:?} {middle:?}");
```

```output
[12, 15, 11] [20, 17] [15, 11, 18]
```

The range `a..b` includes `a` and excludes `b`. Bounds can be omitted: `..3` from the start, `4..` to the end, `..` the whole thing. The slice type `&[i32]` contains no length, unlike the array `[i32; 6]`: the length is stored in the reference itself.

A slice is a reference, so the borrowing rules apply to it. While the slice `first_three` is in use, the vector `readings` can't be changed.

## A slice as a parameter

```rust
fn average(values: &[f64]) -> Option<f64> {
    if values.is_empty() {
        return None;
    }
    Some(values.iter().sum::<f64>() / values.len() as f64)
}

let week = vec![3.5, 4.0, 2.5, 5.0, 4.5, 1.0, 0.5];
let weekdays = [3.5, 4.0, 2.5, 5.0, 4.5];
println!("{:?}", average(&week));
println!("{:?}", average(&weekdays));
println!("{:?}", average(&week[5..]));
println!("{:?}", average(&[]));
```

```output
Some(3.0)
Some(3.9)
Some(0.75)
None
```

One function accepts a vector, an array and part of a vector. The expression `&week` has type `&Vec<f64>`, but the compiler turns it into `&[f64]` by itself (this is called deref coercion). That's why a `&[T]` parameter is always better than `&Vec<T>`: Clippy warns about the latter with the `ptr_arg` lint.

## String slices

`&str` is a string slice: a reference to a sequence of UTF-8 bytes. String literals have type `&'static str`; they are baked into the executable.

```rust
fn first_word(s: &str) -> &str {
    match s.find(' ') {
        Some(i) => &s[..i],
        None => s,
    }
}

let owned = String::from("hello world");
let literal = "привет мир";
println!("{}", first_word(&owned));
println!("{}", first_word(literal));
```

```output
hello
привет
```

`first_word` returns a slice of the original string, not a new string: there is no allocation. The compiler ties the result's lifetime to the argument, so you can't change `owned` while the result is in use. The lesson [Lifetimes: the basics](06-lifetimes-basics.en.md) explains exactly how.

## Mutable slices

`&mut [T]` lets you change elements, but not the length:

```rust
fn normalize(values: &mut [f64]) {
    let max = values.iter().cloned().fold(f64::MIN, f64::max);
    for v in values.iter_mut() {
        *v /= max;
    }
}

let mut scores = [2.0, 8.0, 4.0];
normalize(&mut scores[..]);
println!("{scores:?}");

let mut data = vec![5, 1, 4, 2, 3];
data[1..4].sort();
println!("{data:?}");
```

```output
[0.25, 1.0, 0.5]
[5, 1, 2, 4, 3]
```

You can't add or remove an element through a slice: a slice doesn't know where its memory came from. For that you need a `&mut Vec<T>`.

Sometimes you need to change two parts of one slice at once. You can't take two mutable slices of one vector by index, but `split_at_mut` splits a slice into two non-overlapping parts:

```rust
let mut buf = [1, 2, 3, 4, 5, 6];
let (left, right) = buf.split_at_mut(3);
left[0] += right[0];
println!("{buf:?}");
```

```output
[5, 2, 3, 4, 5, 6]
```

## Common mistakes

Slicing a string in the middle of a character:

```rust,should_panic
let s = "привет";
let part = &s[..3];
println!("{part}");
```

String slice indices are byte indices, and the letter п takes two bytes. Index 3 lands inside the letter р, and the program panics with `byte index 3 is not a char boundary`. For parts by character use `s.chars()`, and get the position of a separator with `find` and `char_indices`: they always return character boundaries.

Keeping a slice longer than its source lives. A slice of a `String` created inside a function can't be returned: the string is dropped on exit. Return a `String`.

Taking `&String` or `&Vec<T>` as parameters. It works, but doesn't accept literals, arrays and parts of collections. Write `&str` and `&[T]`.

## Exercises

1. Write `fn last_word(s: &str) -> &str` using `rfind`. Test it on a string without spaces and on an empty string.
2. Write a function that takes `&mut [i32]` and reverses it in place without `reverse`, swapping elements from the ends.
3. Why does `let (a, b) = (&mut v[0], &mut v[1]);` fail to compile while `split_at_mut` works? Find in the documentation how `split_at_mut` is implemented.

## Sources

- [The Rust Programming Language, 4.3. The Slice Type](https://doc.rust-lang.org/book/ch04-03-slices.html)
- [The Rust Reference: Slice types](https://doc.rust-lang.org/reference/types/slice.html)
- [Primitive type `slice`](https://doc.rust-lang.org/std/primitive.slice.html)
- [Primitive type `str`](https://doc.rust-lang.org/std/primitive.str.html)
