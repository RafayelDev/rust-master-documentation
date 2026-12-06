---
id: from-javascript
type: guide
title: "Rust for JavaScript and TypeScript programmers"
status: review
source_hash: "e12453d291da"
---

# Rust for JavaScript and TypeScript programmers

If you write TypeScript, Rust's type system will feel familiar in spirit: unions, narrowing by checks, generics, strict mode. The difference is that Rust's types exist at run time too: nothing is erased, and there's no `any`. The other half of the differences is memory: in JavaScript objects are shared by reference and freed by a garbage collector; in Rust every value has one owner.

## Mapping the concepts

| JavaScript / TypeScript | Rust | Where to read |
|---|---|---|
| `npm`, `package.json`, `package-lock.json` | Cargo, `Cargo.toml`, `Cargo.lock` | ["Packages, crates and modules"](../../12-CARGO-AND-ECOSYSTEM/01-packages-and-crates.en.md) |
| `number` | `i32`, `u64`, `f64` and other numeric types | ["Scalar types: numbers, bool, char"](../../03-RUST-FUNDAMENTALS/02-scalar-types.en.md) |
| `string` | `String` and `&str` | ["Strings: String, &str and UTF-8"](../../05-DATA-STRUCTURES/06-strings.en.md) |
| `Array` | `Vec<T>` | ["Vectors: Vec<T>"](../../05-DATA-STRUCTURES/07-vec.en.md) |
| `Map`, `Set`, an object as a dictionary | `HashMap`, `HashSet` | ["HashMap and BTreeMap"](../../05-DATA-STRUCTURES/08-hashmap-and-btreemap.en.md) |
| `undefined`, `null`, `?.` | `Option<T>`, `?`, `map`, `and_then` | ["Option instead of null"](../../05-DATA-STRUCTURES/04-option.en.md) |
| `throw`, `try`/`catch` | `Result<T, E>` and `?` | ["Result and the ? operator"](../../06-ERROR-HANDLING/02-result-and-question-mark.en.md) |
| `interface` (structural typing) | a trait (nominal: the implementation is declared) | ["Traits"](../../07-GENERICS-AND-TRAITS/02-traits.en.md) |
| unions with a tag field | an `enum` with data | ["Enums"](../../05-DATA-STRUCTURES/03-enums.en.md) |
| `switch` with a `never` check | `match`: exhaustiveness is always checked | ["Pattern matching: match, if let, let else"](../../05-DATA-STRUCTURES/05-pattern-matching.en.md) |
| `map`, `filter`, `reduce` | iterators: lazy, finished with `collect`, `sum`, `fold` | ["Iterators"](../../05-DATA-STRUCTURES/10-iterators.en.md) |
| arrow functions | closures | ["Closures"](../../05-DATA-STRUCTURES/11-closures.en.md) |
| `Promise`, `async`/`await` | `Future`, `async`/`await` with Tokio | ["async/await basics"](../../10-CONCURRENCY-AND-ASYNC/08-async-basics.en.md) |
| Node.js, the event loop | Tokio | ["Tokio in practice"](../../10-CONCURRENCY-AND-ASYNC/10-tokio.en.md) |
| `JSON.parse` / `JSON.stringify` | `serde_json` | ["Serialization with serde"](../../16-SPECIALIZATIONS/backend/01-serde.en.md) |
| Jest, Vitest | `cargo test` | ["Unit tests"](../../13-TESTING-AND-QUALITY/01-unit-tests.en.md) |
| ESLint, Prettier | `clippy`, `rustfmt` | ["Clippy lints and project rules"](../../13-TESTING-AND-QUALITY/07-clippy-lints.en.md) |

## A union type and `match`

TypeScript:

```ts
type Event =
  | { kind: "click"; x: number; y: number }
  | { kind: "key"; code: string }
  | { kind: "resize"; width: number; height: number };

function describe(e: Event): string {
  switch (e.kind) {
    case "click": return `click at ${e.x},${e.y}`;
    case "key": return `key ${e.code}`;
    case "resize": return `resize to ${e.width}x${e.height}`;
  }
}
```

Rust:

```rust
enum Event {
    Click { x: i32, y: i32 },
    Key { code: String },
    Resize { width: u32, height: u32 },
}

fn describe(e: &Event) -> String {
    match e {
        Event::Click { x, y } => format!("click at {x},{y}"),
        Event::Key { code } => format!("key {code}"),
        Event::Resize { width, height } => format!("resize to {width}x{height}"),
    }
}

fn main() {
    let events = [
        Event::Click { x: 10, y: 20 },
        Event::Key { code: "Enter".into() },
        Event::Resize { width: 800, height: 600 },
    ];
    for e in &events {
        println!("{}", describe(e));
    }
}
```

```output
click at 10,20
key Enter
resize to 800x600
```

The tag field isn't needed: the enum variant is the tag. If you add a variant and forget it in `match`, the program won't compile.

## Iterators are lazy

`array.map(f)` in JavaScript creates a new array right away. A Rust iterator computes nothing until the result is asked for:

```rust
fn main() {
    let prices = [120, 45, 300, 80];
    let total: i32 = prices.iter().filter(|&&p| p >= 80).map(|p| p * 2).sum();
    let doubled: Vec<i32> = prices.iter().map(|p| p * 2).collect();
    println!("{total} {doubled:?}");
}
```

```output
1000 [240, 90, 600, 160]
```

Without `sum` or `collect` a `map` chain doesn't run at all, and the compiler warns about the unused iterator. In exchange there are no intermediate arrays.

## What will feel unfamiliar

### Objects aren't silently shared by reference

In JavaScript `const b = a` for an object gives a second reference, and a change through `b` is visible through `a`. In Rust it's a move: `a` is no longer available. For two places to read one value, pass a reference `&a`; for both to modify it, you need an explicit construct like `Rc<RefCell<T>>`, and that's usually a reason to rethink the program's design. See ["Ownership rules"](../../04-OWNERSHIP-SYSTEM/02-ownership-rules.en.md).

### There are many numbers

The single `number` type (a double-precision float) is replaced by a dozen types. Indices and lengths are `usize`; money is integers in the smallest unit (cents), not `f64`. You can't mix types without an explicit conversion: `i32 + i64` doesn't compile. See ["Scalar types: numbers, bool, char"](../../03-RUST-FUNDAMENTALS/02-scalar-types.en.md).

### Futures are lazy and need a runtime

A `Promise` starts working right after it's created, and in Node.js the event loop is already running. In Rust a `Future` does nothing until it's awaited, and the runtime is plugged in explicitly: `#[tokio::main]` above `main`. See ["Futures and executors"](../../10-CONCURRENCY-AND-ASYNC/09-futures-and-executors.en.md).

### No structural typing

A TypeScript object fits an interface if it has the right fields. A Rust type implements a trait only if that's written down: `impl Display for User`. In exchange there are no accidental matches, and you can implement a trait for a type you didn't write.

## Rust next to JavaScript

Rust doesn't have to replace JavaScript. Two common combinations:

- WebAssembly in the browser: the hot part in Rust, the interface in JavaScript. See ["WebAssembly basics"](../../16-SPECIALIZATIONS/webassembly/01-wasm-basics.en.md), ["wasm-bindgen and JavaScript"](../../16-SPECIALIZATIONS/webassembly/02-wasm-bindgen.en.md) and the project ["Project: Conway's Game of Life in the browser with Wasm"](../../18-PRACTICE/projects/07-project-wasm-life.en.md).
- A native Node.js module through `napi-rs`, following the same scheme as the Python extension in ["Rust from Python (PyO3), Node.js and other languages"](../../11-UNSAFE-AND-FFI/08-rust-from-other-languages.en.md).

Many tools of the JavaScript ecosystem are already written in Rust: the Rspack and Rolldown bundlers, the SWC compiler, the Oxc linter, Biome.

## Where to go next

- Backend development, if you write Node.js: ["Tokio in practice"](../../10-CONCURRENCY-AND-ASYNC/10-tokio.en.md), ["An HTTP service with axum"](../../16-SPECIALIZATIONS/backend/02-http-with-axum.en.md), ["Serialization with serde"](../../16-SPECIALIZATIONS/backend/01-serde.en.md).
- The "WebAssembly" route in the [roadmap](../../00-FOUNDATION/roadmap/README.en.md).
- Working with strings, which differs from JavaScript the most: ["Strings: String, &str and UTF-8"](../../05-DATA-STRUCTURES/06-strings.en.md).
