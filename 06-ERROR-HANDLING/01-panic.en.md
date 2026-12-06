---
id: panic
type: lesson
title: "Panics and when they are acceptable"
level: beginner
status: review
prerequisites: [option]
edition: 2024
source_hash: "b5145164c137"
---

# Panics and when they are acceptable

Rust has two error mechanisms. `Result` is for situations the program must survive: the file doesn't exist, the user typed letters instead of a number, the server didn't answer. A panic is for situations where the program has found a bug in itself and carrying on makes no sense: an index is out of bounds, an invariant that can't break has broken. This lesson is about the second mechanism and how not to mix the two up.

## What you will learn

- Explain what happens on a panic: stack unwinding, the message, the exit code.
- Tell programmer errors from expected errors and choose between `panic!` and `Result`.
- Use `assert!`, `unreachable!`, `todo!` and `expect`.

## What happens on a panic

```rust,should_panic
fn average(values: &[f64]) -> f64 {
    assert!(!values.is_empty(), "average of an empty slice");
    values.iter().sum::<f64>() / values.len() as f64
}

println!("{}", average(&[2.0, 4.0]));
println!("{}", average(&[]));
```

The program prints `3`, and then:

```console
thread 'main' panicked at src/main.rs:2:5:
average of an empty slice
note: run with `RUST_BACKTRACE=1` environment variable to display a backtrace
```

By default a panic unwinds the current thread's stack: it calls `drop` on every live value, closing files and freeing memory, and then ends the thread. A panic in the main thread ends the program with exit code 101. A panic in another thread ends only that thread, and `join` on it returns `Err`.

You can set `panic = "abort"` for a profile in `Cargo.toml`: then the process ends immediately, without unwinding. The executable gets smaller, but destructors don't run.

## Macros that panic

| Macro or method | When to use it |
|---|---|
| `panic!("...")` | the general form, with formatting like `println!` |
| `assert!(cond)`, `assert_eq!(a, b)` | checking an invariant; they work in release too |
| `debug_assert!` | an expensive check, debug builds only |
| `unreachable!()` | a branch the program's logic can't reach |
| `todo!()`, `unimplemented!()` | code not written yet |
| `.unwrap()`, `.expect("...")` | `None` or `Err` means a bug in the program |

`todo!()` is handy while designing: a function with `todo!()` as its body compiles with any result type, because a panic has type `!`.

## Panic or Result

The rule: if the error can be caused by the outside world (user input, a file, the network, another service), return a `Result`. If the error means there is a bug in the code, panic.

```rust
fn parse_age(input: &str) -> Result<u8, String> {
    let n: u8 = input.trim().parse().map_err(|_| format!("не число: {input}"))?;
    if n > 150 {
        return Err(format!("слишком большой возраст: {n}"));
    }
    Ok(n)
}

fn nth_weekday(n: usize) -> &'static str {
    const DAYS: [&str; 7] = ["пн", "вт", "ср", "чт", "пт", "сб", "вс"];
    DAYS[n % 7]
}

println!("{:?} {:?}", parse_age("42"), parse_age("abc"));
println!("{}", nth_weekday(9));
```

```output
Ok(42) Err("не число: abc")
ср
```

User input can be anything, so `parse_age` returns a `Result`. In `nth_weekday` the index is always below 7 after `% 7`, and going out of bounds would mean a bug in the function itself. Indexing that panics is fine here.

There are cases where panicking is justified for external data too: in tests, in examples, in short scripts and at program startup, when there is no point in running without configuration. The `expect` message should then explain what went wrong: `expect("DATABASE_URL must be set")`.

## Panics in a library

A library doesn't know how it will be used, so it shouldn't panic on input data. If a function can still panic when a precondition is violated, that goes in the `# Panics` section of its documentation, as the standard library does for `Vec::remove` or `slice::split_at`. Often a non-panicking variant sits next to it: `get` next to indexing, `checked_div` next to division.

## Common mistakes

Writing `unwrap()` when reading files, parsing input and making network requests. The program crashes with an unclear message in a situation that was expected. Return a `Result` and handle the error higher up.

Using panics for control flow and catching them with `std::panic::catch_unwind`. Catching is for the FFI boundary and for servers that mustn't go down because of one request, not for ordinary errors.

Writing `expect("error")` or `expect("failed")`. The message should say which assumption was broken: `expect("config validated at startup, port is set")`.

## Exercises

1. Write `fn percent(part: u32, total: u32) -> u32`. What options do you see for behavior when `total == 0`, and which would you choose?
2. Find three methods in the `Vec` documentation that have a Panics section, and their non-panicking alternatives.
3. Spawn a thread that panics, and handle the `join` result in the main thread so the program exits with code 0.

## Sources

- [The Rust Programming Language, 9.1. Unrecoverable Errors with panic!](https://doc.rust-lang.org/book/ch09-01-unrecoverable-errors-with-panic.html)
- [The Rust Programming Language, 9.3. To panic! or Not to panic!](https://doc.rust-lang.org/book/ch09-03-to-panic-or-not-to-panic.html)
- [`std::panic!`](https://doc.rust-lang.org/std/macro.panic.html)
