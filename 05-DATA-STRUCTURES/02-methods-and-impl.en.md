---
id: methods-and-impl
type: lesson
title: "Methods and impl blocks"
level: beginner
status: review
prerequisites: [structs]
edition: 2024
source_hash: "9f5fdaeca87f"
---

# Methods and impl blocks

Functions that work with a type are declared in that type's `impl` block. Those that take `self` become methods and are called with a dot: `rect.area()`. The rest are associated functions, called with `::`, as in `Rect::new(...)`. This groups code around the data, and editor completion shows what can be done with a value.

## What you will learn

- Declare methods taking `&self`, `&mut self` and `self`, and choose the right one.
- Write constructors and other associated functions.
- Understand how automatic referencing works in method calls.

## Three kinds of self

```rust
#[derive(Debug)]
struct Account {
    owner: String,
    balance: i64,
}

impl Account {
    fn new(owner: &str) -> Self {
        Self { owner: owner.to_string(), balance: 0 }
    }

    fn balance(&self) -> i64 {
        self.balance
    }

    fn deposit(&mut self, amount: i64) {
        self.balance += amount;
    }

    fn close(self) -> String {
        format!("счёт {} закрыт, остаток {}", self.owner, self.balance)
    }
}

let mut acc = Account::new("Ann");
acc.deposit(500);
acc.deposit(250);
println!("{}", acc.balance());
println!("{}", acc.close());
```

```output
750
счёт Ann закрыт, остаток 750
```

- `&self`: the method reads the value. This is the most common case.
- `&mut self`: the method changes the value. It can only be called on a variable declared with `mut`.
- `self`: the method takes ownership of the value. After `acc.close()` the variable `acc` can't be used. This expresses operations after which the value makes no sense: close, convert, assemble a result.

`Self` inside `impl` is an alias for the type the block is written for. In `fn new` it is used instead of repeating `Account`.

## Associated functions and constructors

`new` has no `self`, so it is an associated function. Rust has no special constructors: `new` is an ordinary name by convention. If creation can fail, the constructor returns an `Option` or a `Result`:

```rust
struct Percent(u8);

impl Percent {
    fn new(value: u8) -> Option<Self> {
        if value <= 100 { Some(Self(value)) } else { None }
    }

    fn value(&self) -> u8 {
        self.0
    }
}

println!("{:?}", Percent::new(42).map(|p| p.value()));
println!("{:?}", Percent::new(142).map(|p| p.value()));
```

```output
Some(42)
None
```

Other common names are `with_capacity`, `from_str` and `default`. A type can have several `impl` blocks; they are usually split by purpose.

## Method calls and automatic referencing

A method taking `&self` is called as `acc.balance()`, not `(&acc).balance()`. The compiler adds `&`, `&mut` or `*` by itself so that the receiver's type matches the method signature. That's why the same call works for a value, a reference and a `Box`:

```rust
struct Counter {
    n: u32,
}

impl Counter {
    fn get(&self) -> u32 {
        self.n
    }
}

let c = Counter { n: 7 };
let r = &c;
let b = Box::new(Counter { n: 9 });
println!("{} {} {}", c.get(), r.get(), b.get());
```

```output
7 7 9
```

## Methods and borrowing

A method taking `&mut self` borrows the whole struct. While the result of a `&self` method holding a reference inside is in use, a `&mut self` method can't be called. These are the usual borrowing rules, just hidden behind the dot. The lesson [Working with the borrow checker](../04-OWNERSHIP-SYSTEM/08-borrow-checker-patterns.en.md) explains how to deal with this.

## Common mistakes

Writing `&mut self` for a method that only reads. Then it can't be called through a shared reference, and callers declare variables `mut` for no reason.

Writing `self` instead of `&self` out of habit from other languages. The method takes the value, and after the first call the variable is gone (E0382).

Calling a `&mut self` method on an immutable variable. The compiler reports E0596 `cannot borrow as mutable` and suggests adding `mut` to the declaration.

## Exercises

1. Add `withdraw(&mut self, amount: i64) -> Result<(), String>` to `Account` so the balance can't go negative.
2. Write the methods `area` and `can_hold(&self, other: &Rectangle)` and the associated function `square(size)` for `Rectangle`.
3. Add `fn into_owner(self) -> String`. Why does it take `self` rather than `&self`?

## Sources

- [The Rust Programming Language, 5.3. Method Syntax](https://doc.rust-lang.org/book/ch05-03-method-syntax.html)
- [The Rust Reference: Implementations](https://doc.rust-lang.org/reference/items/implementations.html)
- [The Rust Reference: Method call expressions](https://doc.rust-lang.org/reference/expressions/method-call-expr.html)
