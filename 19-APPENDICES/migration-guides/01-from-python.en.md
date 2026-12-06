---
id: from-python
type: guide
title: "Rust for Python programmers"
status: review
source_hash: "74f6b05d4437"
---

# Rust for Python programmers

If you write Python, you already know much of what you need: iterators, closures, pattern matching (`match` arrived in Python 3.10), type annotations. In Rust types are mandatory and checked before the program runs, and ownership takes the place of a garbage collector. Those two differences explain almost every compiler error you'll see in your first week.

## Mapping the concepts

| Python | Rust | Where to read |
|---|---|---|
| `list` | `Vec<T>` | ["Vectors: Vec<T>"](../../05-DATA-STRUCTURES/07-vec.en.md) |
| `dict`, `set` | `HashMap<K, V>`, `HashSet<T>` | ["HashMap and BTreeMap"](../../05-DATA-STRUCTURES/08-hashmap-and-btreemap.en.md) |
| `tuple` | a tuple `(A, B)` | ["Tuples and arrays"](../../03-RUST-FUNDAMENTALS/03-compound-types.en.md) |
| `str` | `String` (owns) and `&str` (borrows) | ["Strings: String, &str and UTF-8"](../../05-DATA-STRUCTURES/06-strings.en.md) |
| `None` | `Option<T>` | ["Option instead of null"](../../05-DATA-STRUCTURES/04-option.en.md) |
| `raise` / `try` / `except` | `Result<T, E>` and the `?` operator | ["Result and the ? operator"](../../06-ERROR-HANDLING/02-result-and-question-mark.en.md) |
| `class` with fields and methods | `struct` and `impl` | ["Structs"](../../05-DATA-STRUCTURES/01-structs.en.md), ["Methods and impl blocks"](../../05-DATA-STRUCTURES/02-methods-and-impl.en.md) |
| protocols, duck typing | traits | ["Traits"](../../07-GENERICS-AND-TRAITS/02-traits.en.md) |
| `with open(...) as f:` | the value is closed on leaving the scope (`Drop`) | ["Drop and RAII"](../../04-OWNERSHIP-SYSTEM/09-drop-and-raii.en.md) |
| `@dataclass` | `#[derive(Debug, Clone, PartialEq)]` | ["Standard traits: Debug, Clone, PartialEq, Ord, Hash, Default"](../../07-GENERICS-AND-TRAITS/04-standard-traits.en.md) |
| generators, `itertools` | iterators and their adapters | ["Iterators"](../../05-DATA-STRUCTURES/10-iterators.en.md) |
| `pip`, `venv`, `requirements.txt` | Cargo, `Cargo.toml`, `Cargo.lock` | ["Packages, crates and modules"](../../12-CARGO-AND-ECOSYSTEM/01-packages-and-crates.en.md) |
| `pytest` | `cargo test` | ["Unit tests"](../../13-TESTING-AND-QUALITY/01-unit-tests.en.md) |
| `mypy` | the compiler | — |
| `black`, `ruff` | `rustfmt`, `clippy` | ["Clippy lints and project rules"](../../13-TESTING-AND-QUALITY/07-clippy-lints.en.md) |

## One task in two languages

Counting words in a text. In Python:

```python
from collections import Counter

def top_words(text: str, n: int) -> list[tuple[str, int]]:
    counts = Counter(w.lower() for w in text.split())
    return counts.most_common(n)
```

In Rust the same thing takes more lines, because the sorting has to be spelled out:

```rust
use std::collections::HashMap;

fn top_words(text: &str, n: usize) -> Vec<(String, usize)> {
    let mut counts: HashMap<String, usize> = HashMap::new();
    for w in text.split_whitespace() {
        *counts.entry(w.to_lowercase()).or_insert(0) += 1;
    }
    let mut pairs: Vec<(String, usize)> = counts.into_iter().collect();
    pairs.sort_by(|a, b| b.1.cmp(&a.1).then(a.0.cmp(&b.0)));
    pairs.truncate(n);
    pairs
}

fn main() {
    let text = "the cat and the dog and the bird";
    println!("{:?}", top_words(text, 2));
}
```

```output
[("the", 3), ("and", 2)]
```

Notice three things. The function takes `&str`: it doesn't need to own the text, only to read it. `entry(...).or_insert(0)` is the counterpart of `defaultdict(int)`. The order for equal counts is set explicitly (`then`), because the iteration order of a `HashMap` in Rust is unspecified, unlike `dict` in Python 3.7+.

## What will feel unfamiliar

### Assignment moves the value

In Python `b = a` creates a second reference to the same object. In Rust, for `String`, `Vec` and most types, it's a move: `a` can't be used after it.

```rust,compile_fail,E0382
fn main() {
    let a = vec![1, 2, 3];
    let b = a;
    println!("{:?} {:?}", a, b);
}
```

If you need two independent copies, write `a.clone()`. If a function only needs to read the value, pass a reference `&a`. The details are in ["Ownership rules"](../../04-OWNERSHIP-SYSTEM/02-ownership-rules.en.md) and ["References and borrowing"](../../04-OWNERSHIP-SYSTEM/04-references-and-borrowing.en.md).

### Integers have a size

Python's `int` grows without limit. In Rust each integer type has a range, and overflow panics in a debug build, while in a release build the value wraps around by default. When overflow is possible, check for it explicitly:

```rust
fn main() {
    let big: u8 = 250;
    println!("{:?}", big.checked_add(10));
    println!("{:?}", big.checked_add(5));
    println!("{}", big.saturating_add(10));
}
```

```output
None
Some(255)
255
```

For really big numbers there's the `num-bigint` crate. See ["Arithmetic, casts and overflow"](../../03-RUST-FUNDAMENTALS/08-arithmetic-and-overflow.en.md).

### You can't index a string

`s[0]` doesn't compile in Rust: a `String` holds UTF-8, and a character can take one to four bytes. Use `s.chars()` for characters, `s.bytes()` for bytes, and byte-range slices `&s[0..3]` if the boundaries are known to fall between characters.

### No exceptions

A function that can fail returns a `Result`. The `?` operator passes the error to the caller, the way an unhandled exception climbs the stack, but it's visible in the signature. Panics (`panic!`) exist, but they're meant for programmer errors, not for expected situations like a missing file.

### No default or keyword arguments

Instead of `def connect(host, port=5432, timeout=None)`, Rust uses a settings struct with `Default`, or a builder:

```rust
#[derive(Debug)]
struct ConnectOptions {
    host: String,
    port: u16,
    timeout_secs: Option<u64>,
}

impl Default for ConnectOptions {
    fn default() -> Self {
        ConnectOptions { host: "localhost".into(), port: 5432, timeout_secs: None }
    }
}

fn main() {
    let opts = ConnectOptions { port: 6543, ..Default::default() };
    println!("{opts:?}");
}
```

```output
ConnectOptions { host: "localhost", port: 6543, timeout_secs: None }
```

### Mutability is declared

`let x = 5;` can't be changed. `let mut x = 5;` can. The same goes for references: `&T` only reads, `&mut T` can modify, and at any moment a value has either many readers or one writer.

## What to expect from speed

Rust code without special effort usually runs tens of times faster than pure Python on tasks with loops and data structures. For code that already spends its time in NumPy or another C library, the difference can be small: the hot part there isn't in Python anymore. Measure before rewriting; see ["Measure first: profiling"](../../14-PERFORMANCE/01-measure-first.en.md).

## Where to go next

- The "Speeding up an existing program" route in the [roadmap](../../00-FOUNDATION/roadmap/README.en.md) and the project ["Project: speed up a Python module with PyO3"](../../18-PRACTICE/projects/06-project-python-extension.en.md): how to rewrite one function in Rust and plug it in through PyO3 without touching the rest of the code.
- For web services: ["An HTTP service with axum"](../../16-SPECIALIZATIONS/backend/02-http-with-axum.en.md) and ["Serialization with serde"](../../16-SPECIALIZATIONS/backend/01-serde.en.md).
- For data analysis: ["Data frames with Polars"](../../16-SPECIALIZATIONS/data-and-ml/01-polars.en.md), a dataframe library in Rust that also has a Python interface.
