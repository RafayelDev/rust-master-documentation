---
id: pattern-matching
type: lesson
title: "Pattern matching: match, if let, let else"
level: beginner
status: review
prerequisites: [enums, option]
edition: 2024
source_hash: "1934e2c3bba3"
---

# Pattern matching: match, if let, let else

Pattern matching checks the shape of a value and extracts its parts at the same time. A pattern can describe an enum variant, a tuple, a struct, a range of numbers or a slice. In Rust patterns appear not only in `match` but in `let`, `if let`, `while let`, `for` and function parameters.

## What you will learn

- Write patterns for enums, structs, tuples, ranges and slices.
- Add guards to arms and bind values with `@`.
- Choose between `match`, `if let`, `let else` and `matches!`.

## match

```rust
enum Command {
    Move { x: i32, y: i32 },
    Say(String),
    Quit,
}

fn run(cmd: &Command) -> String {
    match cmd {
        Command::Move { x: 0, y: 0 } => "стоим на месте".to_string(),
        Command::Move { x, y: 0 } => format!("по горизонтали на {x}"),
        Command::Move { x, y } => format!("в ({x}, {y})"),
        Command::Say(text) if text.is_empty() => "молчим".to_string(),
        Command::Say(text) => format!("говорим: {text}"),
        Command::Quit => "выход".to_string(),
    }
}

for c in [
    Command::Move { x: 0, y: 0 },
    Command::Move { x: 5, y: 0 },
    Command::Move { x: 1, y: 2 },
    Command::Say(String::new()),
    Command::Say("hi".into()),
    Command::Quit,
] {
    println!("{}", run(&c));
}
```

```output
стоим на месте
по горизонтали на 5
в (1, 2)
молчим
говорим: hi
выход
```

Arms are checked top to bottom, and the first matching one wins. A literal in a pattern (`x: 0`) requires that exact value, a name (`x`) binds any value. `if text.is_empty()` after a pattern is a guard: the arm fires only if the condition is true.

`match` checks exhaustiveness: every possible value must land in some arm. The compiler doesn't analyze guards for this, so without the last `Command::Say(text)` arm the code won't compile, even if the conditions seem to cover everything.

## Patterns for numbers, tuples and slices

```rust
fn classify(n: i32) -> &'static str {
    match n {
        i32::MIN..=-1 => "отрицательное",
        0 => "ноль",
        1 | 2 | 3 => "маленькое",
        big @ 4.. if big % 2 == 0 => "большое чётное",
        _ => "большое нечётное",
    }
}

fn head(args: &[&str]) -> String {
    match args {
        [] => "пусто".into(),
        [one] => format!("один: {one}"),
        [first, .., last] => format!("от {first} до {last}"),
    }
}

println!("{} {} {}", classify(-7), classify(2), classify(10));
println!("{}", head(&["a", "b", "c"]));
let point = (3, -3);
match point {
    (x, y) if x == -y => println!("на диагонали"),
    _ => println!("не на диагонали"),
}
```

```output
отрицательное маленькое большое чётное
от a до c
на диагонали
```

- `a..=b` is an inclusive range, `4..` is 4 and up.
- `1 | 2 | 3` is any of the alternatives.
- `big @ 4..` checks the range and binds the value to a name at the same time.
- `[first, .., last]` is a slice pattern: `..` skips any number of elements.
- `_` matches everything and binds nothing.

## if let, while let and let else

When only one variant matters, a `match` with an empty `_ => {}` arm is overkill:

```rust
let config_port: Option<u16> = Some(9000);
if let Some(port) = config_port {
    println!("порт {port}");
}

let mut stack = vec![1, 2, 3];
while let Some(top) = stack.pop() {
    print!("{top} ");
}
println!();

fn parse_kv(line: &str) -> Option<(&str, &str)> {
    let Some((key, value)) = line.split_once('=') else {
        return None;
    };
    Some((key.trim(), value.trim()))
}
println!("{:?} {:?}", parse_kv("a = 1"), parse_kv("broken"));
```

```output
порт 9000
3 2 1 
Some(("a", "1")) None
```

`let else` binds variables if the pattern matches, and otherwise runs the `else` block, which must leave the function or loop (`return`, `break`, `continue`, a panic). The variables `key` and `value` are then available until the end of the function without an extra level of nesting.

`matches!(value, pattern)` returns a `bool`: `matches!(c, 'a'..='z' | 'A'..='Z')`.

## Patterns in let and parameters

Patterns work wherever variables are bound:

```rust
struct Point {
    x: f64,
    y: f64,
}

fn distance(&Point { x, y }: &Point) -> f64 {
    (x * x + y * y).sqrt()
}

let Point { x, .. } = Point { x: 3.0, y: 4.0 };
println!("{x} {}", distance(&Point { x: 3.0, y: 4.0 }));
for (i, ch) in "ab".chars().enumerate() {
    println!("{i}{ch}");
}
```

```output
3 5
0a
1b
```

In `let` and parameters the pattern must always match (be irrefutable). `let Some(x) = opt;` won't compile: the value may turn out to be `None`. That's what `let else` is for.

## Common mistakes

Forgetting a variant in `match`. Error E0004 `non-exhaustive patterns` lists the missing variants. It is not an obstacle but a hint: decide what to do in each case.

Putting a catch-all arm above the specific ones. In `match n { _ => ..., 0 => ... }` the second arm is unreachable, and the compiler warns `unreachable pattern`.

Expecting a name in a pattern to be compared with a variable. In `match x { limit => ... }` the name `limit` is a new variable that matches any value, not a comparison with the outer `limit`. To compare, use a guard, `v if v == limit`, or an upper-case constant.

## Exercises

1. Write a function that takes a color tuple `(u8, u8, u8)` and returns black, white, grey (all components equal) or colored.
2. Rewrite a loop that reads `key=value` lines from `match` to `let else`, skipping malformed lines with `continue`.
3. Write a function for `&[i32]` that uses slice patterns to return the sum of the first two elements, or `None` if there are fewer than two.

## Sources

- [The Rust Programming Language, 6.2. The match Control Flow Construct](https://doc.rust-lang.org/book/ch06-02-match.html)
- [The Rust Programming Language, 19. Patterns and Matching](https://doc.rust-lang.org/book/ch19-00-patterns.html)
- [The Rust Reference: Patterns](https://doc.rust-lang.org/reference/patterns.html)
