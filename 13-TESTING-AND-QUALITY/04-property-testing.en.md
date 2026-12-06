---
id: property-testing
type: lesson
title: "Property testing with proptest"
level: intermediate
status: review
prerequisites: [unit-tests, closures]
edition: 2024
source_hash: "ce590fefcbc0"
---

# Property testing with proptest

An ordinary test checks one input: `slugify("Hello") == "hello"`. A property test asserts a rule for all inputs, such as "decoding after encoding returns the original string", and checks it on hundreds of generated cases. When a counterexample is found, proptest shrinks it to a minimal one, and instead of a 300-character string you see `"aA"`.

## What you will learn

- Formulate properties worth checking.
- Write tests with the `proptest!` macro and strategies.
- Understand counterexample shrinking and the regressions file.
- See how the idea works in an example with no dependencies.

## The idea without a library

Take run-length encoding (RLE) and check two properties on 10,000 random strings:

```rust
/// Run-length encoding: "aaab" -> [('a', 3), ('b', 1)].
fn rle_encode(s: &str) -> Vec<(char, usize)> {
    let mut out: Vec<(char, usize)> = Vec::new();
    for c in s.chars() {
        match out.last_mut() {
            Some((last, n)) if *last == c => *n += 1,
            _ => out.push((c, 1)),
        }
    }
    out
}

fn rle_decode(runs: &[(char, usize)]) -> String {
    runs.iter().map(|&(c, n)| c.to_string().repeat(n)).collect()
}

/// A simple pseudo-random number generator (xorshift), to avoid dependencies.
struct Rng(u64);

impl Rng {
    fn next(&mut self) -> u64 {
        self.0 ^= self.0 << 13;
        self.0 ^= self.0 >> 7;
        self.0 ^= self.0 << 17;
        self.0
    }

    fn string(&mut self, alphabet: &[char], max_len: usize) -> String {
        let len = (self.next() % (max_len as u64 + 1)) as usize;
        (0..len).map(|_| alphabet[(self.next() % alphabet.len() as u64) as usize]).collect()
    }
}

fn main() {
    let mut rng = Rng(0x9E37_79B9_7F4A_7C15);
    let alphabet = ['a', 'b', 'я'];
    for _ in 0..10_000 {
        let s = rng.string(&alphabet, 20);
        let runs = rle_encode(&s);
        assert_eq!(rle_decode(&runs), s, "вход: {s:?}");
        assert!(runs.windows(2).all(|w| w[0].0 != w[1].0), "соседние серии: {runs:?}");
    }
    println!("10000 случайных строк: свойства выполняются");
    println!("{:?}", rle_encode("aaabяя"));
}
```

```output
10000 случайных строк: свойства выполняются
[('a', 3), ('b', 1), ('я', 2)]
```

The small alphabet is chosen deliberately: with it, repeats are frequent, and repeats are exactly where RLE breaks. A generator with a fixed seed makes the run reproducible.

What's missing here, and what proptest provides: convenient generators for any type, counterexample shrinking, and saving of failed cases.

## The same with proptest

```toml
[dev-dependencies]
proptest = "1"
```

<!-- editorial: ignore-reason needs the proptest crate from dev-dependencies -->

```rust,ignore
use proptest::prelude::*;

proptest! {
    #[test]
    fn roundtrip(s in "[abя]{0,20}") {
        let runs = rle_encode(&s);
        prop_assert_eq!(rle_decode(&runs), s);
    }

    #[test]
    fn runs_are_maximal(s in "\\PC*") {
        let runs = rle_encode(&s);
        prop_assert!(runs.windows(2).all(|w| w[0].0 != w[1].0));
        prop_assert!(runs.iter().all(|&(_, n)| n > 0));
    }
}
```

The string `"[abя]{0,20}"` is a strategy: a regular expression from which strings are generated. `"\\PC*"` means any strings of printable Unicode characters. For numbers you write ranges (`0..100u32`), for collections `prop::collection::vec(any::<i32>(), 0..50)`, for your own types `#[derive(Arbitrary)]` from `proptest-derive` or `prop_compose!`.

`prop_assert!`, unlike `assert!`, returns an error instead of panicking: that lets proptest continue searching for a simpler counterexample.

## Shrinking and regressions

When a property fails, proptest shrinks the input: it shortens the string, reduces numbers, removes vector elements, as long as the test keeps failing. The error message shows the minimal input found.

The seed of the failed case is written to `proptest-regressions/<module>.txt`. This file is worth keeping in the repository: on later runs the saved cases are checked first, and a fixed bug won't come back unnoticed.

## Which properties to check

- Round trips: `decode(encode(x)) == x`, `parse(format(x)) == x`.
- Invariants: after `sort`, adjacent elements are ordered and the length is unchanged.
- Equivalence with a simple implementation: the fast function gives the same result as the slow obvious one.
- No panics: a parsing function returns `Ok` or `Err` on any input.

A bad property repeats the implementation: if the test computes the expected result with the same algorithm, it checks that the code equals itself.

## Common mistakes

A strategy that's too broad. A string of random Unicode is almost never valid JSON, and all 256 cases check only the error branch. Generate a structure, then serialize it.

Discarding unsuitable inputs with `prop_assume!` most of the time. proptest gives up if too many are rejected; narrow the strategy instead.

Not keeping `proptest-regressions/` in git. A counterexample found once gets lost.

## Exercises

1. Check with a property that your `slugify` function never returns a string with two hyphens in a row and never starts with a hyphen.
2. Write a strategy for a `Point { x: i32, y: i32 }` struct with `prop_compose!` and check that the distance from a point to itself is zero.
3. Introduce a bug into `rle_encode` (for example, don't merge the last run) and see which counterexample proptest finds.

## Sources

- [The proptest book](https://proptest-rs.github.io/proptest/intro.html)
- [proptest crate documentation](https://docs.rs/proptest)
- [The Rust Programming Language, 11. Writing Automated Tests](https://doc.rust-lang.org/book/ch11-00-testing.html)
