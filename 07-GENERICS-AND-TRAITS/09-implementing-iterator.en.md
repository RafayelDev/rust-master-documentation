---
id: implementing-iterator
type: lesson
title: "Implementing Iterator"
level: intermediate
status: review
prerequisites: [iterators, associated-items]
edition: 2024
source_hash: "54971576edec"
---

# Implementing Iterator

For your type to work with `for`, `map`, `filter`, `collect` and dozens of other adapters, you only need to implement one method: `next`. `Iterator` provides everything else as default implementations.

## What you will learn

- Implement `Iterator` for your own type.
- Implement `IntoIterator` so a collection works in `for` by value and by reference.
- Build simple iterators without a new type using `std::iter::from_fn` and `successors`.

## One method

```rust
struct Fibonacci {
    curr: u64,
    next: u64,
}

impl Iterator for Fibonacci {
    type Item = u64;

    fn next(&mut self) -> Option<u64> {
        let value = self.curr;
        let new_next = self.curr.checked_add(self.next)?;
        self.curr = self.next;
        self.next = new_next;
        Some(value)
    }
}

fn fibonacci() -> Fibonacci {
    Fibonacci { curr: 0, next: 1 }
}

let first: Vec<u64> = fibonacci().take(10).collect();
println!("{first:?}");

let even_sum: u64 = fibonacci().take_while(|&x| x < 4_000_000).filter(|x| x % 2 == 0).sum();
println!("{even_sum}");
println!("{}", fibonacci().count());
```

```output
[0, 1, 1, 2, 3, 5, 8, 13, 21, 34]
4613732
92
```

`next` returns `Some(value)` while there are elements and `None` when they run out. Here the sequence ends when the next number doesn't fit in a `u64`: `checked_add` returns `None`, and `?` ends the iteration. That’s why `count()` returns 92 instead of hanging.

An iterator that never returns `None` is also allowed. Then the user limits it with `take`, `take_while` or `find`.

## IntoIterator for a collection

`for x in collection` calls `IntoIterator::into_iter(collection)`. For your collection to work in `for`, implement `IntoIterator`, usually for the value and for a reference:

```rust
struct Playlist {
    tracks: Vec<String>,
}

impl IntoIterator for Playlist {
    type Item = String;
    type IntoIter = std::vec::IntoIter<String>;
    fn into_iter(self) -> Self::IntoIter {
        self.tracks.into_iter()
    }
}

impl<'a> IntoIterator for &'a Playlist {
    type Item = &'a String;
    type IntoIter = std::slice::Iter<'a, String>;
    fn into_iter(self) -> Self::IntoIter {
        self.tracks.iter()
    }
}

let list = Playlist { tracks: vec!["Intro".into(), "Outro".into()] };
for t in &list {
    print!("{t} ");
}
println!();
let owned: Vec<String> = list.into_iter().map(|t| t.to_uppercase()).collect();
println!("{owned:?}");
```

```output
Intro Outro 
["INTRO", "OUTRO"]
```

Here the iterator is borrowed from the inner `Vec`, and you don't need a type of your own. The implementation for `&'a Playlist` lets you write `for t in &list` without consuming the collection.

## An iterator without a new type

For one-off sequences a closure is enough:

```rust
use std::iter;

let mut n = 0;
let squares: Vec<u32> = iter::from_fn(|| {
    n += 1;
    if n <= 5 { Some(n * n) } else { None }
})
.collect();
println!("{squares:?}");

let powers: Vec<u32> = iter::successors(Some(1u32), |&x| x.checked_mul(10)).collect();
println!("{powers:?}");
```

```output
[1, 4, 9, 16, 25]
[1, 10, 100, 1000, 10000, 100000, 1000000, 10000000, 100000000, 1000000000]
```

`from_fn` calls the closure on each step. `successors` builds the next element from the previous one and stops at the first `None`.

## What else you can override

The default methods work through `next`, and for most types that's enough. Sometimes it's worth overriding `size_hint`: then `collect` into a `Vec` makes one allocation of the right size up front. If the exact number of elements is known, also implement `ExactSizeIterator`, and the iterator gains `len()`. Iterators that can go from the end have `DoubleEndedIterator` with a `next_back` method, which provides `rev()`.

## Common mistakes

Keeping a reference to a collection in an iterator while trying to modify the collection. That breaks the borrowing rules; the iterator must either own the data or only read it.

Returning `Some` after `None`. Most adapters assume an iterator is finished after `None`, but not all of them check. If such behavior is possible, the calling code should use `.fuse()`.

Writing your own iterator where adapters would do. `(1..).map(|n| n * n).take_while(...)` is often shorter than a separate type.

## Exercises

1. Write an iterator `Countdown(u32)` that yields numbers from n down to 1.
2. Implement `DoubleEndedIterator` for it and check `rev()`.
3. Implement `IntoIterator for &mut Playlist` with `Item = &mut String` and uppercase all titles in a `for` loop.

## Sources

- [The Rust Programming Language, 13.2. Processing a Series of Items with Iterators](https://doc.rust-lang.org/book/ch13-02-iterators.html)
- [`std::iter`](https://doc.rust-lang.org/std/iter/index.html)
- [`std::iter::Iterator`](https://doc.rust-lang.org/std/iter/trait.Iterator.html)
- [`std::iter::IntoIterator`](https://doc.rust-lang.org/std/iter/trait.IntoIterator.html)
