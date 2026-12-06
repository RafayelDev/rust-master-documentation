---
id: advanced-patterns
type: lesson
title: "Advanced patterns"
level: intermediate
status: review
prerequisites: [pattern-matching]
edition: 2024
source_hash: "55cfbdf91266"
---

# Advanced patterns

The lesson [Pattern matching](../05-DATA-STRUCTURES/05-pattern-matching.en.md) showed `match` over enum variants. Patterns can do more: bind a name to a value while testing it, destructure slices by their start and end, work through nested references. This lesson collects those features.

## What you will learn

- Bind a name to a value being tested by a pattern with `@`.
- Destructure slices with `[first, .., last]` and `[head, rest @ ..]`.
- Use `let ... else` and `if let` chains.
- Understand binding modes: when a pattern takes a value and when a reference.

## @ bindings

```rust
fn classify(age: u32) -> String {
    match age {
        0 => "новорождённый".into(),
        n @ 1..=17 => format!("несовершеннолетний ({n})"),
        n @ (18 | 21 | 65) => format!("особый возраст {n}"),
        n => format!("взрослый ({n})"),
    }
}

for a in [0, 15, 21, 40] {
    println!("{}", classify(a));
}
```

```output
новорождённый
несовершеннолетний (15)
особый возраст 21
взрослый (40)
```

`n @ 1..=17` checks that the value is in range and saves it in `n` at the same time. Without `@` you'd have to write `n if (1..=17).contains(&n)`.

## Slice patterns

```rust
fn describe(words: &[&str]) -> String {
    match words {
        [] => "пусто".into(),
        [one] => format!("одно: {one}"),
        [first, second] => format!("пара: {first} и {second}"),
        [first, .., last] => format!("от {first} до {last}, всего {}", words.len()),
    }
}

fn sum(xs: &[i32]) -> i32 {
    match xs {
        [] => 0,
        [head, tail @ ..] => head + sum(tail),
    }
}

println!("{}", describe(&[]));
println!("{}", describe(&["a"]));
println!("{}", describe(&["a", "b", "c", "d"]));
println!("{}", sum(&[1, 2, 3, 4]));
```

```output
пусто
одно: a
от a до d, всего 4
10
```

`..` means "any number of elements", zero included. `tail @ ..` binds that part to a name as a slice. The compiler checks exhaustiveness: if you remove the `[]` arm, a `match` over a slice won't compile (E0004).

## let else

`let ... else` destructures a value, and if the pattern doesn't match, runs the `else` branch, which must leave the function or loop, or panic:

```rust
fn parse_kv(line: &str) -> Option<(&str, i64)> {
    let Some((key, value)) = line.split_once('=') else {
        return None;
    };
    let Ok(n) = value.trim().parse::<i64>() else {
        return None;
    };
    Some((key.trim(), n))
}

println!("{:?}", parse_kv("timeout = 30"));
println!("{:?}", parse_kv("timeout"));
println!("{:?}", parse_kv("timeout = x"));
```

```output
Some(("timeout", 30))
None
None
```

The code reads top to bottom without nesting: after each `let ... else` the variables are available in the rest of the function.

## if let chains

In the 2024 edition, `if` conditions can be joined with `&&`, including `let`:

```rust
let config: Option<&str> = Some("8080");

if let Some(raw) = config
    && let Ok(port) = raw.parse::<u16>()
    && port >= 1024
{
    println!("порт {port}");
}
```

```output
порт 8080
```

Previously this required nested `if let` or a `match` on a tuple.

## Binding modes

When a pattern is matched against a reference, the names inside it become references automatically:

```rust
let pairs = vec![(String::from("a"), 1), (String::from("b"), 2)];

for (name, n) in &pairs {
    let _: &String = name;
    let _: &i32 = n;
}

let mut scores = vec![(String::from("a"), 1)];
for (_, score) in &mut scores {
    *score += 10;
}
println!("{:?}", scores);

let (ref first, _) = pairs[0];
println!("{first} {}", pairs.len());
```

```output
[("a", 11)]
a 2
```

`for (name, n) in &pairs` iterates over `&(String, i32)`, and the pattern "passes through" the reference by itself, giving `name: &String`. `ref` explicitly asks for a reference where a move would otherwise happen: `let (first, _) = pairs[0]` won't compile, because you can't move a `String` out of a vector.

## Common mistakes

Writing a `match` over a slice without an arm for the empty case. The compiler will demand it, and rightly so: empty input is a frequent cause of panics.

Confusing `x @ Some(_)` with `Some(x)`. The first binds the whole `Option` value, the second binds the contents.

Using `let ... else` with an `else` branch that doesn't leave the block. That's compile error E0308: the branch must have type `!`.

## Exercises

1. Write a function that uses slice patterns to check whether a `&[char]` is a palindrome.
2. Rewrite parsing of a "key=value;key=value" string with `let ... else`.
3. Match an `Option<&(i32, &str)>` against a pattern so that you get the `&str` when the first element is greater than zero.

## Sources

- [The Rust Programming Language, 19. Patterns and Matching](https://doc.rust-lang.org/book/ch19-00-patterns.html)
- [The Rust Reference: Patterns](https://doc.rust-lang.org/reference/patterns.html)
- [The Rust Reference: let-else](https://doc.rust-lang.org/reference/statements.html#let-else-statements)
- [The Rust Edition Guide: if let chains](https://doc.rust-lang.org/edition-guide/rust-2024/let-chains.html)
