---
id: enums
type: lesson
title: "Enums"
level: beginner
status: review
prerequisites: [structs]
edition: 2024
source_hash: "9e043db34cbb"
---

# Enums

An enum describes a value that can be exactly one of several variants. Unlike `enum` in C or Java, variants in Rust can carry data, and each variant can carry its own. A struct says this and that, an enum says one of. Together they cover almost any data model.

## What you will learn

- Declare enums with variants without data, with tuple fields and with named fields.
- Handle variants with `match`.
- Add methods to enums.
- Replace a set of flags and optional fields with an enum.

## Variants with data

```rust
#[derive(Debug)]
enum Shape {
    Circle { radius: f64 },
    Rect { width: f64, height: f64 },
    Triangle(f64, f64, f64),
    Point,
}

impl Shape {
    fn area(&self) -> f64 {
        match self {
            Shape::Circle { radius } => std::f64::consts::PI * radius * radius,
            Shape::Rect { width, height } => width * height,
            Shape::Triangle(a, b, c) => {
                let s = (a + b + c) / 2.0;
                (s * (s - a) * (s - b) * (s - c)).sqrt()
            }
            Shape::Point => 0.0,
        }
    }
}

let shapes = [
    Shape::Circle { radius: 1.0 },
    Shape::Rect { width: 2.0, height: 3.0 },
    Shape::Triangle(3.0, 4.0, 5.0),
    Shape::Point,
];
for s in &shapes {
    println!("{:.2}", s.area());
}
```

```output
3.14
6.00
6.00
0.00
```

Each variant is a constructor: `Shape::Circle { radius: 1.0 }`. `match` takes the value apart and binds the variant's fields to variables. The compiler checks that every variant is handled: if you add `Shape::Ellipse` and forget `area`, the code won't compile. This is the main difference from a class hierarchy, where a new subclass can silently fail to implement a needed method.

## An enum instead of flags

State is often modeled with a set of fields: `connected: bool`, `error: Option<String>`, `retries: u32`. It is easy to end up with a meaningless combination, such as `connected = true` with a non-empty error. An enum makes such combinations impossible to express:

```rust
enum Connection {
    Disconnected,
    Connecting { attempt: u32 },
    Connected { session_id: u64 },
    Failed { reason: String },
}

fn describe(c: &Connection) -> String {
    match c {
        Connection::Disconnected => "нет соединения".to_string(),
        Connection::Connecting { attempt } => format!("попытка {attempt}"),
        Connection::Connected { session_id } => format!("сессия {session_id}"),
        Connection::Failed { reason } => format!("ошибка: {reason}"),
    }
}

let states = [
    Connection::Connecting { attempt: 2 },
    Connection::Connected { session_id: 9001 },
    Connection::Failed { reason: "timeout".into() },
];
for s in &states {
    println!("{}", describe(s));
}
```

```output
попытка 2
сессия 9001
ошибка: timeout
```

A session number exists only for a connected connection, a failure reason only for a failed one. Code that tries to read `session_id` from `Disconnected` simply can't be written.

## Enums without data

Variants without fields work like ordinary constants. They can be given numeric values and cast to an integer with `as`:

```rust
#[derive(Debug, Clone, Copy, PartialEq)]
enum Level {
    Debug = 10,
    Info = 20,
    Warn = 30,
}

let lvl = Level::Warn;
println!("{:?} = {}", lvl, lvl as i32);
println!("{}", Level::Info == Level::Info);
```

```output
Warn = 30
true
```

`as` doesn't convert the other way, from a number to an enum: not every number matches a variant. For that you write `impl TryFrom<i32> for Level`.

## The size of an enum

An enum takes as much space as its largest variant, plus room for the variant number (the discriminant). If one variant is much bigger than the rest, say it holds a kilobyte array, every value of the enum will be that size. In such cases the big variant is put in a `Box`. Clippy warns about this with the `large_enum_variant` lint.

## Common mistakes

Adding a `_` arm to `match` for brevity. Then, when a new variant is added, the compiler stays silent and the new case falls into the catch-all arm. List the variants explicitly if there are few of them.

Accessing a variant's field with a dot: `shape.radius`. An enum has no fields until the value is matched. Use `match` or `if let`.

Making a variant with a string payload instead of separate variants: `Status(String)` with the values `"ok"` and `"error"`. The compiler won't catch a typo in the string. Declare `Ok` and `Error` variants.

## Exercises

1. Add a `Square(f64)` variant to `Shape` and see which error the compiler reports in `area`.
2. Describe a text editor command as an enum: insert text at a position, delete a range, undo. Write a function that applies a command to a `String`.
3. Implement `TryFrom<i32>` for `Level`.

## Sources

- [The Rust Programming Language, 6. Enums and Pattern Matching](https://doc.rust-lang.org/book/ch06-00-enums.html)
- [The Rust Reference: Enumerations](https://doc.rust-lang.org/reference/items/enumerations.html)
