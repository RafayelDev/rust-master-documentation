---
id: phantom-and-typestate
type: lesson
title: "PhantomData and typestate"
level: advanced
status: review
prerequisites: [generics, type-driven-design]
edition: 2024
source_hash: "b79bd5428987"
---

# PhantomData and typestate

A connection that hasn't authenticated yet shouldn't send queries. Usually this is checked at run time: an `authenticated` flag and an error if it isn't set. There's another way: make the state a type parameter, and then `Connection<Anonymous>` simply has no `query` method. For a type to carry a parameter that isn't stored in any field, you need `PhantomData`.

## What you will learn

- What `PhantomData<T>` is for and how much space it takes.
- Encode an object's states in types (typestate) so that invalid transitions don't compile.
- Tell apart units of measure or IDs of different entities with a phantom parameter.

## PhantomData

The compiler requires every declared type parameter to be used somewhere. `struct Id<T> { raw: u64 }` won't compile (E0392). `PhantomData<T>` is a zero-sized field that "uses" `T`:

```rust
use std::marker::PhantomData;

struct User;
struct Order;

#[derive(Debug, Clone, Copy, PartialEq)]
struct Id<T> {
    raw: u64,
    _kind: PhantomData<T>,
}

impl<T> Id<T> {
    fn new(raw: u64) -> Self {
        Id { raw, _kind: PhantomData }
    }
}

fn load_user(id: Id<User>) -> String {
    format!("user #{}", id.raw)
}

let uid: Id<User> = Id::new(7);
let oid: Id<Order> = Id::new(7);
println!("{}", load_user(uid));
println!("{} {}", size_of::<Id<User>>(), oid.raw);
```

```output
user #7
8 7
```

`Id<User>` and `Id<Order>` are different types, although inside there's the same `u64`. The call `load_user(oid)` won't compile (E0308). `PhantomData` takes no space: the size of `Id<T>` equals the size of `u64`.

## States in types

```rust
use std::marker::PhantomData;

struct Draft;
struct Review;
struct Published;

struct Post<State> {
    text: String,
    approvals: u8,
    _state: PhantomData<State>,
}

impl Post<Draft> {
    fn new(text: &str) -> Self {
        Post { text: text.into(), approvals: 0, _state: PhantomData }
    }
    fn edit(mut self, more: &str) -> Self {
        self.text.push_str(more);
        self
    }
    fn submit(self) -> Post<Review> {
        Post { text: self.text, approvals: 0, _state: PhantomData }
    }
}

impl Post<Review> {
    fn approve(mut self) -> Self {
        self.approvals += 1;
        self
    }
    fn publish(self) -> Result<Post<Published>, Post<Review>> {
        if self.approvals >= 2 {
            Ok(Post { text: self.text, approvals: self.approvals, _state: PhantomData })
        } else {
            Err(self)
        }
    }
}

impl Post<Published> {
    fn content(&self) -> &str {
        &self.text
    }
}

let review = Post::new("Привет").edit(", мир").submit().approve();
let review = match review.publish() {
    Ok(_) => unreachable!(),
    Err(r) => {
        println!("нужно ещё одобрение: {}", r.approvals);
        r
    }
};
let post = review.approve().publish().ok().unwrap();
println!("{}", post.content());
```

```output
нужно ещё одобрение: 1
Привет, мир
```

Methods are declared in a separate `impl` for each state. `Post<Draft>` has no `content`, `Post<Published>` has no `edit`. Transitions take `self` by value: after `submit()` the old draft is moved, and it can no longer be edited. Mistakes that are usually caught by tests are caught here by the compiler:

```rust,compile_fail,E0599
use std::marker::PhantomData;

struct Draft;
struct Post<State> {
    text: String,
    _state: PhantomData<State>,
}

let draft: Post<Draft> = Post { text: String::new(), _state: PhantomData };
println!("{}", draft.content());
```

## When it pays off

Typestate is good when there are few transitions and they're known at compile time: a request builder (no `send` without a URL), a handshake protocol, a device driver (no writing to an unconfigured output). Embedded HAL crates use this technique heavily for microcontroller pins.

If the state comes from a database or the network and isn't known in advance, an enum with `match` is simpler: types can't express "whatever is in the table right now".

## Common mistakes

Making transitions take `&mut self`. Then the old value remains available in the previous state, and the guarantee is lost. A transition must consume `self`.

Creating a state for every flag. Five independent flags give 32 type combinations; such a model is hard to maintain.

Forgetting that `PhantomData<T>` affects auto traits and drop checking: `PhantomData<*const T>` makes a type `!Send`. For state markers without data you usually write `PhantomData<State>` with field-less types, and that's safe.

## Exercises

1. Add a `Rejected` state and a transition `reject(self, reason: &str) -> Post<Rejected>`.
2. Make a builder `RequestBuilder<NoUrl>` / `RequestBuilder<HasUrl>` that has `send` only after `url(...)`.
3. Declare `Length<Unit>` with `Meters` and `Feet` units and implement addition only for matching units.

## Sources

- [`std::marker::PhantomData`](https://doc.rust-lang.org/std/marker/struct.PhantomData.html)
- [The Rustonomicon: PhantomData](https://doc.rust-lang.org/nomicon/phantom-data.html)
- [The Rust Programming Language, 18.3. Implementing an Object-Oriented Design Pattern](https://doc.rust-lang.org/book/ch18-03-oo-design-patterns.html)
- [The Embedded Rust Book: Typestate Programming](https://docs.rust-embedded.org/book/static-guarantees/typestate-programming.html)
