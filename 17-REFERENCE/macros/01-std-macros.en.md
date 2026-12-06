---
id: std-macros
type: reference
title: "Standard library macros"
status: review
source_hash: "3e7f376dc9b9"
---

# Standard library macros

The macros of `std` and `core`, grouped by purpose, and the format string syntax. A macro name is always written with `!`. How macros work and how to write your own is in the lesson ["Declarative macros"](../../08-ADVANCED-FEATURES/04-declarative-macros.en.md).

## Printing and formatting

| Macro | What it does |
|---|---|
| `println!`, `print!` | Print to stdout, with and without a newline |
| `eprintln!`, `eprint!` | Print to stderr |
| `format!` | Build a `String` |
| `write!`, `writeln!` | Write to an `fmt::Write` (for example, a `String`) or an `io::Write` (a file, a socket); returns a `Result` |
| `format_args!` | Formatting arguments without memory allocation; the basis of the other macros |
| `dbg!` | Prints the file, line, expression and value to stderr; returns the value |
| `panic!` | A panic with a message in the same format |

## Format syntax

```rust
let name = "Rust";
let pi = 3.14159265;
let n = 255;
let v = vec![1, 2];

println!("{name} {0} {0:?}", name);    // by name, by position, Debug
println!("[{:>8}] [{:<8}] [{:^8}]", "r", "l", "c"); // alignment in a field of width 8
println!("[{:*^9}] [{:08.3}]", "mid", pi);  // a fill character; zeros and precision
println!("{:.2} {:e} {:+}", pi, 1234.5, 7); // decimal places, exponent, sign
println!("{n:x} {n:#X} {n:#b} {n:#o}");     // hexadecimal, binary, octal
println!("{:?} {:#?}", v, (1, "a"));       // Debug and indented Debug
let width = 6;
println!("[{:>width$}] [{:>2$}]", n, n, 4); // width from a variable and from argument 2
println!("{{литерал в фигурных скобках}}");
```

```output
Rust Rust "Rust"
[       r] [l       ] [   c    ]
[***mid***] [0003.142]
3.14 1.2345e3 +7
ff 0xFF 0b11111111 0o377
[1, 2] (
    1,
    "a",
)
[   255] [ 255]
{литерал в фигурных скобках}
```

The general shape of a specification: `{argument:fill align sign # 0 width .precision type}`. Types: empty is `Display`, `?` is `Debug`, then `x`/`X`, `o`, `b`, `e`/`E`, and `p` (a pointer address).

## Checks

| Macro | What it does |
|---|---|
| `assert!(condition, "message {}", x)` | Panic if the condition is false |
| `assert_eq!(a, b)`, `assert_ne!(a, b)` | Panic, printing both values through `Debug` |
| `debug_assert!`, `debug_assert_eq!`, `debug_assert_ne!` | The same, only in builds with `debug_assertions` |
| `matches!(x, Some(1..=5))` | `true` if the value matches the pattern |

## Placeholders and unreachable code

| Macro | When |
|---|---|
| `todo!()` | The code isn't written yet; panics with "not yet implemented" |
| `unimplemented!()` | Won't be implemented on this path; panics with "not implemented" |
| `unreachable!()` | This path is impossible by the program's logic |
| `panic!()` | An unrecoverable error |

All four have type `!` and fit any branch where a value is expected.

## Collections and data

| Macro | What it does |
|---|---|
| `vec![1, 2, 3]`, `vec![0; n]` | Create a `Vec` |
| `include_str!("file")`, `include_bytes!("file")` | Embed a file's contents in the program at compile time |
| `concat!("a", 1, true)` | Join literals into a `&'static str` |
| `stringify!(expression)` | The expression's text as a string |
| `std::array::from_fn` | (a function, not a macro) an array from a closure |

## Compilation and environment

| Macro | What it does |
|---|---|
| `cfg!(target_os = "linux")` | The value of a `cfg` condition as a `bool` |
| `env!("CARGO_PKG_VERSION")` | A compile-time environment variable; an error if it's missing |
| `option_env!("X")` | The same, but an `Option<&str>` |
| `file!()`, `line!()`, `column!()`, `module_path!()` | The location in the source code |
| `compile_error!("...")` | A compile error with a message; usually inside `#[cfg]` |

## Threads, memory, everything else

| Macro | What it does |
|---|---|
| `thread_local!` | A variable each thread gets its own copy of |
| `std::pin::pin!` | Pin a value on the stack |
| `std::ptr::addr_of!`, `addr_of_mut!` | A raw pointer without an intermediate reference; in new code use `&raw const`, `&raw mut` |
| `std::hint::black_box` | (a function) stop the optimizer from discarding a value in a benchmark |
| `macro_rules!` | Declare your own declarative macro |

An example with several of them:

```rust
let x = Some(4);
assert!(matches!(x, Some(1..=5)));
let doubled = dbg!(x.map(|v| v * 2)); // prints to stderr, the value passes through
println!("{doubled:?} {}", stringify!(a + b * 2));
println!("{} {}", concat!("v", 1, ".", 0), cfg!(debug_assertions) || true);
thread_local! {
    static COUNTER: std::cell::Cell<u32> = const { std::cell::Cell::new(0) };
}
COUNTER.with(|c| c.set(c.get() + 1));
println!("{}", COUNTER.get());
```

```output
Some(8) a + b * 2
v1.0 true
1
```

## Sources

- [std documentation: macros](https://doc.rust-lang.org/std/index.html#macros)
- [std::fmt documentation](https://doc.rust-lang.org/std/fmt/index.html)
- [The Rust Reference: Macros](https://doc.rust-lang.org/reference/macros.html)
