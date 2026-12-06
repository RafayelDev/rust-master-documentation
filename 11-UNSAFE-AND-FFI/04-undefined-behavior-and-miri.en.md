---
id: undefined-behavior-and-miri
type: lesson
title: "Undefined behavior and Miri"
level: advanced
status: review
prerequisites: [safe-abstractions]
edition: 2024
source_hash: "2cada0fae390"
---

# Undefined behavior and Miri

Undefined behavior (UB) is a violation of rules the compiler relies on. A program with UB can work correctly in a debug build, produce garbage in a release build, and crash on another processor. The compiler is obliged neither to report an error nor to preserve any sensible behavior. In safe Rust UB is impossible; in `unsafe` you're responsible for its absence, and Miri helps find it.

## What you will learn

- The main kinds of undefined behavior in Rust.
- Why "it works for me" proves nothing.
- How to run tests under Miri and read its reports.
- What Miri finds and what it doesn't.

## What counts as UB

The list from the Reference, abridged:

- dereferencing a dangling, null or unaligned pointer;
- breaking the aliasing rules: mutating data that a `&T` points to, or accessing data bypassing a live `&mut T`;
- reading uninitialized memory as a value (except through `MaybeUninit` and unions);
- creating an invalid value: a `bool` other than 0 and 1, a `char` outside the Unicode range, a null reference, an enum variant with a nonexistent discriminant;
- a data race: simultaneous access from two threads, at least one a write, without synchronization;
- calling a function with the wrong ABI, unwinding a panic across an `extern "C"` boundary.

## An example: aliasing

```rust,no_run
fn main() {
    let mut x = 0;
    let p = &raw mut x;
    let r = &x;
    unsafe { *p = 1 };
    println!("{r}");
}
```

The code compiles and will most likely print 0 or 1. But it's UB: the write through `p` happens while the shared reference `r` is alive. The compiler is entitled to assume `*r` doesn't change and substitute the old value. The same code in another context may give a different result after a compiler upgrade or a change in optimization level.

## Miri

Miri is a MIR interpreter that runs the program and checks every memory operation against the language rules. It works with a nightly compiler:

```text
rustup +nightly component add miri
cargo +nightly miri test
cargo +nightly miri run
```

For the example above, Miri stops execution with a report like `error: Undefined Behavior: attempting a write access ... but that tag only grants SharedReadOnly permission`, points to the line and describes which borrow was violated. The report uses the terms of the Stacked Borrows or Tree Borrows model: formal descriptions of the aliasing rules that Miri checks.

## What Miri finds and what it doesn't

It finds:

- use after free and out-of-bounds access to allocated memory;
- reads of uninitialized memory;
- aliasing violations;
- unaligned access and invalid values;
- memory leaks (reported at the end by default);
- data races between threads that actually happened during the given run.

It doesn't find:

- bugs on code paths the tests didn't execute: Miri checks a specific run, not all possible ones;
- bugs in C code called through FFI: Miri can't execute such calls;
- logic errors that don't break memory rules.

Miri is slow: execution is hundreds of times slower than normal. So it's used to run the unit tests of unsafe modules on small inputs, not the project's whole test suite.

## Other tools

For code Miri can't run (FFI, large volumes), sanitizers are used: `RUSTFLAGS="-Zsanitizer=address" cargo +nightly test` finds accesses to freed memory and out-of-bounds accesses during normal execution. Fuzzing (lesson [Fuzzing](../13-TESTING-AND-QUALITY/05-fuzzing.en.md)) helps find inputs on which unsafe code breaks.

## Common mistakes

Considering code correct because the tests pass. UB may show up only under different optimization.

Running Miri once while writing the code and then forgetting it. Add a separate CI job for modules with `unsafe`.

Turning off Miri's checks with flags (`-Zmiri-disable-stacked-borrows`) so the report "doesn't get in the way". The report almost always points to a real problem.

## Exercises

1. Run the aliasing example under Miri and read the whole report.
2. Take `StackVec` from the lesson [Safe abstractions over unsafe code](03-safe-abstractions.en.md), introduce a bug in `pop` (don't decrement `len`), and find it with Miri.
3. Create a `bool` from byte 2 with `transmute` and see what Miri reports.

## Sources

- [The Rust Reference: Behavior considered undefined](https://doc.rust-lang.org/reference/behavior-considered-undefined.html)
- [Miri](https://github.com/rust-lang/miri)
- [The Rustonomicon: Meet Safe and Unsafe](https://doc.rust-lang.org/nomicon/meet-safe-and-unsafe.html)
- [The Unstable Book: sanitizer](https://doc.rust-lang.org/beta/unstable-book/compiler-flags/sanitizer.html)
