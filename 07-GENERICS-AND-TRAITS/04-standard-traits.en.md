---
id: standard-traits
type: lesson
title: "Standard traits: Debug, Clone, PartialEq, Ord, Hash, Default"
level: intermediate
status: review
prerequisites: [traits]
edition: 2024
source_hash: "4a3c6e4c4a6c"
---

# Standard traits: Debug, Clone, PartialEq, Ord, Hash, Default

The six traits in this lesson appear on almost every type in the standard library and in crates. They decide whether a value can be printed for debugging, copied, compared, sorted, put into a `HashMap`, and created without arguments. All of them can be derived with the `#[derive]` attribute, but sometimes the implementation has to be written by hand.

## What you will learn

- What each trait provides and what `derive` requires of the fields.
- How `PartialEq` differs from `Eq`, and `PartialOrd` from `Ord`.
- When `derive` gives the wrong behavior and you need a manual implementation.
- Why `Hash` and `Eq` must agree.

## derive

```rust
use std::collections::HashSet;

#[derive(Debug, Clone, PartialEq, Eq, Hash, PartialOrd, Ord, Default)]
struct Version {
    major: u32,
    minor: u32,
    patch: u32,
}

let mut versions = vec![
    Version { major: 1, minor: 10, patch: 0 },
    Version { major: 1, minor: 2, patch: 7 },
    Version { major: 0, minor: 9, patch: 1 },
];
versions.sort();
println!("{:?}", versions.iter().map(|v| v.minor).collect::<Vec<_>>());

let unique: HashSet<Version> = versions.iter().cloned().collect();
println!("{}", unique.len());
println!("{:?}", Version::default());
println!("{}", versions[0] < versions[1]);
```

```output
[9, 2, 10]
3
Version { major: 0, minor: 0, patch: 0 }
true
```

`derive` generates an implementation that applies the same trait to each field. So every field must implement it: `#[derive(Hash)]` on a struct with an `f64` field won't compile, because `f64` doesn't implement `Hash`.

Derived `PartialOrd` and `Ord` compare fields in declaration order, like words in a dictionary. For `Version` that's exactly right: first `major`, then `minor`, then `patch`. For enums, a variant declared earlier is smaller.

## What each trait means

| Trait | What it provides | Note |
|---|---|---|
| `Debug` | `{:?}` and `{:#?}` | Almost every type needs it, at least for `assert_eq!` and `dbg!` |
| `Clone` | `.clone()` | An explicit copy; may be expensive |
| `Copy` | Implicit copying on assignment | Only for types that manage no resources; requires `Clone` |
| `PartialEq` | `==` and `!=` | |
| `Eq` | A promise that `a == a` always holds | No methods, just a marker |
| `PartialOrd` | `<`, `>`, `<=`, `>=`, `partial_cmp` | May return `None` |
| `Ord` | `cmp`, `max`, `min`, sorting | A total order; requires `Eq` and `PartialOrd` |
| `Hash` | A key in `HashMap` and `HashSet` | Must agree with `Eq` |
| `Default` | `T::default()` | A "default" value |

## Partial equality and f64

`f64` implements `PartialEq` and `PartialOrd`, but not `Eq` and `Ord`. The reason is `NaN`: it isn't equal to itself and isn't comparable with anything.

```rust
let nan = f64::NAN;
println!("{} {:?}", nan == nan, nan.partial_cmp(&1.0));

let mut xs: Vec<f64> = vec![2.5, -1.0, 0.0];
xs.sort_by(|a, b| a.total_cmp(b));
println!("{xs:?}");
```

```output
false None
[-1.0, 0.0, 2.5]
```

That's why `vec_of_f64.sort()` doesn't compile (E0277: `f64: Ord` is not satisfied). Sorting goes through `sort_by` with `total_cmp`, which defines a total order, `NaN` included.

## A manual implementation

`derive` compares all fields. If some fields aren't part of the value's identity, the implementation is written by hand:

```rust
use std::collections::HashSet;
use std::hash::{Hash, Hasher};

#[derive(Debug, Clone)]
struct User {
    id: u64,
    name: String,
    last_seen: u64,
}

impl PartialEq for User {
    fn eq(&self, other: &Self) -> bool {
        self.id == other.id
    }
}

impl Eq for User {}

impl Hash for User {
    fn hash<H: Hasher>(&self, state: &mut H) {
        self.id.hash(state);
    }
}

let a = User { id: 1, name: "Аня".into(), last_seen: 100 };
let b = User { id: 1, name: "Аня".into(), last_seen: 250 };
println!("{}", a == b);

let set: HashSet<User> = [a, b].into_iter().collect();
println!("{}", set.len());
```

```output
true
1
```

The rule for `Hash`: if `a == b`, then the hashes of `a` and `b` must be equal. Here both traits look only at `id`, and the rule holds. If `Eq` compared `id` while `Hash` hashed `name`, a `HashSet` could store two "equal" users or fail to find an existing one. The compiler doesn't catch such a mismatch.

## Default

```rust
#[derive(Debug, Default)]
struct Options {
    verbose: bool,
    retries: u32,
    name: String,
}

let o = Options { retries: 3, ..Default::default() };
println!("{o:?}");
```

```output
Options { verbose: false, retries: 3, name: "" }
```

The `..Default::default()` syntax fills the remaining fields with default values. For enums, `#[derive(Default)]` requires marking one variant with the `#[default]` attribute.

## Common mistakes

Deriving `Copy` for a type that may later gain a heap-backed field (`String`, `Vec`). When the field appears, `Copy` has to go, and that's a breaking change for users.

Implementing `PartialEq` by hand and keeping `#[derive(Hash)]`. The hash takes all fields into account, equality only some, and the consistency rule is broken.

Relying on a derived `Ord` for an enum and then reordering the variants. The comparison order changes along with the declaration order.

## Exercises

1. Add a field `pre: Option<String>` to `Version` and find out how the derived `Ord` orders `None` and `Some`.
2. Implement `Ord` for `Version` by hand so that a version with `pre` is less than a version without it.
3. Declare an enum `Level { Low, Medium, High }` with `#[derive(Default)]` and make `Medium` the default.

## Sources

- [The Rust Programming Language, Appendix C: Derivable Traits](https://doc.rust-lang.org/book/appendix-03-derivable-traits.html)
- [`std::cmp`](https://doc.rust-lang.org/std/cmp/index.html)
- [`std::hash::Hash`](https://doc.rust-lang.org/std/hash/trait.Hash.html)
- [`f64::total_cmp`](https://doc.rust-lang.org/std/primitive.f64.html#method.total_cmp)
