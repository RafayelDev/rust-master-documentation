---
id: advanced-traits
type: lesson
title: "GATs, supertraits and blanket implementations"
level: advanced
status: review
prerequisites: [associated-items, trait-objects, coherence-and-orphan-rule]
edition: 2024
source_hash: "a7ffce75030d"
---

# GATs, supertraits and blanket implementations

The three mechanisms in this lesson appear more often in library code than in application code. A supertrait requires the implementing type to implement another trait as well. A blanket implementation gives a trait to every type that meets a condition at once. With a generic associated type (GAT), an associated type can depend on a lifetime or a type, for example on the `&self` borrow.

## What you will learn

- Declare supertraits and call their methods from default methods.
- Write blanket implementations of the form `impl<T: A> B for T`.
- Tell apart methods of the same name from different traits using fully qualified syntax.
- Understand what problem GATs solve, using a "lending iterator" as an example.

## Supertraits

```rust
use std::fmt::{self, Display};

trait Entity: Display {
    fn id(&self) -> u64;

    fn log_line(&self) -> String {
        format!("[{}] {}", self.id(), self)
    }
}

struct Order {
    id: u64,
    total: u32,
}

impl Display for Order {
    fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        write!(f, "заказ на {} ₽", self.total)
    }
}

impl Entity for Order {
    fn id(&self) -> u64 {
        self.id
    }
}

println!("{}", Order { id: 17, total: 2400 }.log_line());
```

```output
[17] заказ на 2400 ₽
```

`trait Entity: Display` means "to implement `Entity`, a type must implement `Display`". That's why `log_line` can format `self` with `{}`. This isn't inheritance: `Order` implements two independent traits, one of which just requires the other.

## Blanket implementations

```rust
trait Shout {
    fn shout(&self) -> String;
}

impl<T: AsRef<str>> Shout for T {
    fn shout(&self) -> String {
        format!("{}!", self.as_ref().to_uppercase())
    }
}

println!("{}", "привет".shout());
println!("{}", String::from("стоп").shout());
```

```output
ПРИВЕТ!
СТОП!
```

`impl<T: AsRef<str>> Shout for T` implements `Shout` for every type with `AsRef<str>`, including ones that appear later. The standard library is full of such implementations: `ToString` for all `T: Display`, `Into<U>` for all `T` where `U: From<T>`. The limit is coherence: after such an implementation you can't add a separate `Shout` implementation for a type that meets the condition.

## Methods with the same name

If a type implements two traits with a method of the same name, the call `x.name()` is ambiguous. Fully qualified syntax helps:

```rust
trait Pilot {
    fn name() -> &'static str;
    fn greet(&self) -> String {
        format!("говорит капитан {}", Self::name())
    }
}

trait Wizard {
    fn name() -> &'static str;
}

struct Person;

impl Pilot for Person {
    fn name() -> &'static str {
        "Орлов"
    }
}

impl Wizard for Person {
    fn name() -> &'static str {
        "Мерлин"
    }
}

println!("{}", <Person as Pilot>::name());
println!("{}", <Person as Wizard>::name());
println!("{}", Person.greet());
```

```output
Орлов
Мерлин
говорит капитан Орлов
```

For methods with `self`, `Pilot::greet(&p)` is enough. For functions without `self` the compiler doesn't know which type is meant, and you need the form `<Type as Trait>::function()`.

## Generic associated types

An ordinary `Iterator` can't return an element that borrows the iterator itself: `type Item` knows nothing about the lifetime of the `next(&mut self)` call. A GAT gives the associated type a parameter:

```rust
trait LendingIterator {
    type Item<'a>
    where
        Self: 'a;

    fn next(&mut self) -> Option<Self::Item<'_>>;
}

struct Windows {
    data: Vec<i32>,
    pos: usize,
    size: usize,
}

impl LendingIterator for Windows {
    type Item<'a> = &'a mut [i32];

    fn next(&mut self) -> Option<&mut [i32]> {
        let start = self.pos;
        let end = start + self.size;
        if end > self.data.len() {
            return None;
        }
        self.pos += 1;
        Some(&mut self.data[start..end])
    }
}

let mut w = Windows { data: vec![1, 2, 3, 4], pos: 0, size: 2 };
while let Some(win) = w.next() {
    win[1] += win[0];
}
println!("{:?}", w.data);
```

```output
[1, 3, 6, 10]
```

Each window is a mutable borrow of `data` that lives until the next call to `next`. The windows overlap, so a standard `Iterator` can't provide this: it allows holding several elements at once. `type Item<'a> where Self: 'a` ties the element's lifetime to the iterator borrow. The price is that `LendingIterator` doesn't work with `for` or the standard library's adapters; the loop is written with `while let`.

## Common mistakes

Building supertrait hierarchies modeled on class inheritance. If a trait needs another trait's method in only one function, a bound on that function is enough.

Adding a blanket implementation to a library without thinking about users: they will no longer be able to implement the trait for their own types that meet the condition.

Reaching for GATs when an ordinary associated type is enough. A GAT is needed only if the result type depends on the lifetime or a parameter of a particular call.

## Exercises

1. Add `Debug` as a supertrait of `Entity` and a default method `fn dump(&self) -> String`.
2. Write a blanket implementation of a `Describe` trait for all `T: Display`, then try to add a separate implementation for `i32` and read the error.
3. Implement `LendingIterator` for splitting a string into lines with mutable access to each one (`&mut str`).

## Sources

- [The Rust Programming Language, 20.2. Advanced Traits](https://doc.rust-lang.org/book/ch20-02-advanced-traits.html)
- [The Rust Reference: Supertraits](https://doc.rust-lang.org/reference/items/traits.html#supertraits)
- [Rust Blog: Generic associated types to be stable in Rust 1.65](https://blog.rust-lang.org/2022/10/28/gats-stabilization.html)
- [`std::string::ToString`](https://doc.rust-lang.org/std/string/trait.ToString.html)
