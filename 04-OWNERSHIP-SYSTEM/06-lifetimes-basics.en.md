---
id: lifetimes-basics
type: lesson
title: "Lifetimes: the basics"
level: intermediate
status: review
prerequisites: [slices]
edition: 2024
source_hash: "434c1d07eff3"
---

# Lifetimes: the basics

This function doesn't compile:

```rust,compile_fail,E0106
fn longer(a: &str, b: &str) -> &str {
    if a.len() >= b.len() { a } else { b }
}
```

The compiler doesn't know what the result points to, `a` or `b`. And that determines how long the result can be used. A lifetime is a way to tell the compiler which arguments the returned reference is tied to.

## What you will learn

- Explain what a reference's lifetime is and what the compiler checks.
- Add lifetime parameters to a function signature.
- Store references in structs.
- Read errors E0106 and E0597.

## What a lifetime is

A reference's lifetime is the stretch of the program where it is valid. The compiler checks one thing: a reference is not used longer than the value it points to exists.

```rust,compile_fail,E0597
let r;
{
    let x = 5;
    r = &x;
}
println!("{r}");
```

`x` is dropped at the end of the inner block, and `r` is used after it. Error E0597 `x does not live long enough` points to this mismatch. Inside one function the compiler sees everything by itself. Annotations are needed where it can't see: at function boundaries and in type definitions.

## Lifetime parameters in functions

```rust
fn longer<'a>(a: &'a str, b: &'a str) -> &'a str {
    if a.len() >= b.len() { a } else { b }
}

let first = String::from("ownership");
let result;
{
    let second = String::from("borrow");
    result = longer(&first, &second);
    println!("{result}");
}
```

```output
ownership
```

`<'a>` declares a lifetime parameter, just as `<T>` declares a type parameter. The signature says: the result is valid as long as both arguments are valid. Annotations don't change how long values live. They describe a relationship, and the compiler checks calls against it.

If you move `println!("{result}")` outside the block, the code stops compiling, even though in this call the result points to `first`, and `first` is still alive. The compiler checks against the signature, not the body: by the signature, the result may point to `second`.

If the result is always tied to only one argument, say so:

```rust
fn prefix<'a>(text: &'a str, sep: &str) -> &'a str {
    text.split(sep).next().unwrap_or(text)
}

let line = String::from("key=value");
let key;
{
    let sep = String::from("=");
    key = prefix(&line, &sep);
}
println!("{key}");
```

```output
key
```

`sep` has its own, anonymous lifetime, and the result doesn't depend on it. So `key` can be used after `sep` is dropped.

## References in structs

If a struct stores a reference, the lifetime is given in the definition:

```rust
struct Token<'a> {
    kind: &'static str,
    text: &'a str,
}

fn tokenize(src: &str) -> Vec<Token<'_>> {
    src.split_whitespace()
        .map(|w| Token {
            kind: if w.chars().all(|c| c.is_ascii_digit()) { "number" } else { "word" },
            text: w,
        })
        .collect()
}

let source = String::from("add 2 apples");
for t in tokenize(&source) {
    println!("{}: {}", t.kind, t.text);
}
```

```output
word: add
number: 2
word: apples
```

A `Token<'a>` can't outlive the string its pieces were taken from. This allows parsing text without copying, but ties the tokens to the source string. `'_` in `Vec<Token<'_>>` means the lifetime is inferred by the usual rules, here from the `src` parameter.

A struct holding references fits short-lived values: a parse result, an iterator, a view of data. If a value must live on its own, store `String` and `Vec` in it.

## 'static

`'static` means the reference is valid for the entire run of the program. String literals have this lifetime: `let s: &'static str = "hello";`. In compiler messages the `'static` requirement often shows up with threads: `thread::spawn` requires the closure to hold no references to local variables. The lesson [Advanced lifetimes](10-advanced-lifetimes.en.md) covers `'static` in more depth.

## Common mistakes

Trying to extend a value's life with an annotation. `fn make<'a>() -> &'a str { let s = String::from("x"); &s }` won't compile with any annotations: `s` is dropped when the function returns. Return a `String`.

Putting a single `'a` on every reference in the signature. That ties the result to arguments it isn't actually related to, and callers get needless restrictions. Give each independent argument its own lifetime.

Adding references to long-lived structs, such as application state. The lifetime spreads to every type that contains the struct. Give such structs ownership of their data and pass references only into temporary values.

## Exercises

1. Write `fn longest_line<'a>(text: &'a str) -> &'a str` that returns the longest line of a text. Is an explicit annotation needed here?
2. Add a method `fn text(&self) -> &str` to the `Token` struct. Which lifetime does the result get?
3. Rewrite `longer` so that moving `println!` outside the block in the example compiles. What has to change in the result type?

## Sources

- [The Rust Programming Language, 10.3. Validating References with Lifetimes](https://doc.rust-lang.org/book/ch10-03-lifetime-syntax.html)
- [The Rust Reference: Lifetime parameters](https://doc.rust-lang.org/reference/items/generics.html)
- [Error E0106](https://doc.rust-lang.org/error_codes/E0106.html), [E0597](https://doc.rust-lang.org/error_codes/E0597.html)
