---
id: coherence-and-orphan-rule
type: lesson
title: "Coherence and the orphan rule"
level: advanced
status: review
prerequisites: [traits, trait-bounds]
edition: 2024
source_hash: "56bdfee87b9f"
---

# Coherence and the orphan rule

For each "trait and type" pair a program can have at most one implementation. This property is called coherence. It guarantees that `x.to_string()` calls the same function no matter which crate the call is in. The price is the orphan rule: you can implement a trait for a type only if at least one of them is yours.

## What you will learn

- The wording of the orphan rule and why it’s needed.
- Working around it with a wrapper type (newtype).
- Why overlapping generic (blanket) implementations are forbidden.

## The orphan rule

`impl Trait for Type` is allowed in a crate if `Trait` or `Type` is declared in it. Put simply: "at least something has to be local". The exact rule takes type parameters into account: `impl From<MyType> for Vec<i32>` is allowed because a local type appears among the trait's parameters.

```rust,compile_fail,E0117
use std::fmt;

impl fmt::Display for Vec<i32> {
    fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        write!(f, "{} элементов", self.len())
    }
}
```

Without this rule, two independent crates could implement `Display for Vec<i32>` differently. A program depending on both couldn't choose between them, and adding a dependency would break the build. The orphan rule makes such a situation impossible by construction.

## A wrapper

If you need a foreign implementation for a foreign type, wrap the type in your own struct:

```rust
use std::fmt;
use std::ops::Deref;

struct Csv(Vec<i32>);

impl fmt::Display for Csv {
    fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        let parts: Vec<String> = self.0.iter().map(|x| x.to_string()).collect();
        write!(f, "{}", parts.join(","))
    }
}

impl Deref for Csv {
    type Target = Vec<i32>;
    fn deref(&self) -> &Vec<i32> {
        &self.0
    }
}

let row = Csv(vec![3, 1, 4]);
println!("{row}");
println!("{} {:?}", row.len(), row.first());
```

```output
3,1,4
3 Some(3)
```

`Csv` is a new local type, and `Display` can be implemented for it. At run time the wrapper costs nothing: in practice `Csv` has the same memory representation as `Vec<i32>`, and the `#[repr(transparent)]` attribute guarantees it.

`Deref` gives access to `Vec` methods through `row.len()`. Use it carefully: if the wrapper exists for an invariant (say, "the vector is always sorted"), `Deref` is safe, while `DerefMut` lets the invariant be broken.

## Overlapping implementations

Coherence also forbids two implementations in the same crate if they could coincide for some type:

```rust,compile_fail,E0119
trait Describe {
    fn describe(&self) -> String;
}

impl<T: std::fmt::Debug> Describe for T {
    fn describe(&self) -> String {
        format!("{self:?}")
    }
}

impl Describe for i32 {
    fn describe(&self) -> String {
        format!("число {self}")
    }
}
```

`i32` implements `Debug`, so it falls under both implementations. A mechanism that would pick the more specific one (specialization) is in development but isn't available on stable. The workarounds are to drop the blanket implementation or narrow it so that overlap becomes impossible.

## Blanket implementations and compatibility

A blanket implementation `impl<T: Display> MyTrait for T` in a public crate claims the spot for every type with `Display` at once, users' types included. Suppose a user has already written `impl MyTrait for Ticket`, and `Ticket` implements `Display`. If such a blanket implementation appears in a new version of the crate, their build breaks with E0119. That's why RFC 1105 classifies adding blanket implementations as a change that requires a new major version.

## Common mistakes

Trying to implement `serde::Serialize` for a type from another crate. The solution is a wrapper or a `#[serde(with = "...")]` attribute on the field.

Writing a wrapper without `#[repr(transparent)]` where it matters that the representation matches the inner type, for example when passing it over FFI. An ordinary wrapper doesn't need the attribute.

Adding a blanket "for all T" implementation in a library and then being unable to add a specific implementation for a concrete type.

## Exercises

1. Write a wrapper `SortedVec<T: Ord>` that sorts the data in its constructor, and implement `Deref<Target = [T]>` for it.
2. Explain why `impl From<MyType> for String` is allowed while `impl From<String> for Vec<u8>` isn't.
3. Rework the `Describe` example so that `i32` gets a special description without conflicting implementations.

## Sources

- [The Rust Programming Language, 20.2. Using the Newtype Pattern to Implement External Traits](https://doc.rust-lang.org/book/ch20-02-advanced-traits.html#using-the-newtype-pattern-to-implement-external-traits)
- [The Rust Reference: Orphan rules](https://doc.rust-lang.org/reference/items/implementations.html#orphan-rules)
- [RFC 2451: Re-rebalancing coherence](https://rust-lang.github.io/rfcs/2451-re-rebalancing-coherence.html)
- [RFC 1105: API evolution](https://rust-lang.github.io/rfcs/1105-api-evolution.html)
