---
id: lifetime-elision
type: lesson
title: "Lifetime elision"
level: intermediate
status: review
prerequisites: [lifetimes-basics]
edition: 2024
source_hash: "a1dc38ff3e04"
---

# Lifetime elision

The function `fn first_word(s: &str) -> &str` returns a reference, yet has no lifetime annotations, and it compiles. The compiler filled them in by itself using three lifetime elision rules. Knowing these rules, you understand when annotations can be left out and what exactly a signature without them means.

## What you will learn

- Apply the three elision rules to a function or method signature.
- Tell in which cases annotations are required.
- Use `'_` in types and in `impl`.

## Three rules

The compiler applies the rules to a signature in order:

1. Every reference among the parameters gets its own lifetime: `fn f(a: &str, b: &str)` becomes `fn f<'a, 'b>(a: &'a str, b: &'b str)`.
2. If there is exactly one lifetime among the parameters, it is assigned to all references in the result.
3. If one of the parameters is `&self` or `&mut self`, the lifetime of `self` is assigned to all references in the result.

If after that some reference in the result still has no lifetime, the compiler reports E0106 and asks you to write it explicitly.

## Applying them

| Signature as written | How the compiler sees it |
|---|---|
| `fn trim(s: &str) -> &str` | `fn trim<'a>(s: &'a str) -> &'a str` (rules 1 and 2) |
| `fn get(v: &[u8], i: usize) -> &u8` | `fn get<'a>(v: &'a [u8], i: usize) -> &'a u8` |
| `fn name(&self) -> &str` | the result lives as long as `self` (rule 3) |
| `fn pick(a: &str, b: &str) -> &str` | not inferred: two input lifetimes and no `self` |

Rule 3 is convenient in most cases, but sometimes it gives the wrong answer:

```rust
struct Parser<'src> {
    source: &'src str,
    pos: usize,
}

impl<'src> Parser<'src> {
    fn next_word(&mut self) -> &'src str {
        let rest = &self.source[self.pos..];
        let rest = rest.trim_start();
        let start = self.source.len() - rest.len();
        let end = rest.find(' ').map_or(self.source.len(), |i| start + i);
        self.pos = end;
        &self.source[start..end]
    }
}

let text = String::from("let x = 5");
let mut p = Parser { source: &text, pos: 0 };
let a = p.next_word();
let b = p.next_word();
println!("{a} {b}");
```

```output
let x
```

If `next_word` returned plain `&str`, rule 3 would tie the result to `&mut self`. Then `a` would hold a mutable borrow of the parser, and the second call `p.next_word()` would fail with E0499. The explicit `&'src str` says the word comes from the source text, not from the parser, so both results can be held at the same time.

## '_ in types

A struct holding a reference needs its lifetime written everywhere it is mentioned. To avoid inventing a name when the inferred one fits, write `'_`:

```rust
struct Wrapper<'a>(&'a str);

impl Wrapper<'_> {
    fn len(&self) -> usize {
        self.0.len()
    }
}

fn wrap(s: &str) -> Wrapper<'_> {
    Wrapper(s)
}

println!("{}", wrap("hello").len());
```

```output
5
```

`Wrapper<'_>` in the result of `wrap` gets its lifetime by rule 2, from the parameter `s`. The compiler allows writing just `Wrapper` without `'_`, but warns with the `elided_lifetimes_in_paths` lint if it is enabled: such a type doesn't show that it contains a reference.

## Common mistakes

Expecting the compiler to pick a lifetime from the function body. The rules only look at the signature. `fn pick(a: &str, b: &str) -> &str` needs annotations even if the function always returns `a`.

Not noticing that a method tied its result to `self` by rule 3, and fighting E0499 and E0502 errors in the calling code. If the result actually points into data with a different lifetime, write it explicitly, as in `Parser::next_word`.

Adding explicit annotations where the rules already work. `fn trim<'a>(s: &'a str) -> &'a str` is correct, but Clippy suggests removing the extras with the `needless_lifetimes` lint.

## Exercises

1. Apply the elision rules to these signatures and decide which compile without annotations: `fn f(x: &i32, y: i32) -> &i32`, `fn g(x: &i32, y: &i32) -> i32`, `fn h(&self, key: &str) -> &str`.
2. In the method `fn h(&self, key: &str) -> &str` the result actually comes from `key`. How should the signature be written?
3. Remove `'src` from the result type of `next_word` and read the compiler error on the second call.

## Sources

- [The Rust Programming Language, 10.3. Lifetime Elision](https://doc.rust-lang.org/book/ch10-03-lifetime-syntax.html#lifetime-elision)
- [The Rust Reference: Lifetime elision](https://doc.rust-lang.org/reference/lifetime-elision.html)
