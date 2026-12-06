---
id: learning-strategy
type: lesson
title: "How to learn Rust and read compiler errors"
level: beginner
status: review
prerequisites: [what-is-rust]
edition: 2024
source_hash: "f9d8a5247ffe"
---

# How to learn Rust and read compiler errors

You will spend much of your first weeks with Rust reading compiler messages. This is not wasted time: the compiler reports an error at the point where another language would let it surface while the program runs. The lesson covers how to read these messages and in what order to go through the material.

## What you will learn

- Break a rustc message into its parts: error code, location, labels and suggestion.
- Get a detailed description of an error with `rustc --explain`.
- Choose a route through this documentation that fits your goal.

## Anatomy of an error message

Take code that does not compile:

```rust,compile_fail,E0308
fn double(x: i32) -> i32 {
    x * 2
}

let n = "21";
println!("{}", double(n));
```

The compiler answers:

```console
error[E0308]: mismatched types
 --> src/main.rs:6:27
  |
6 |     println!("{}", double(n));
  |                    ------ ^ expected `i32`, found `&str`
  |                    |
  |                    arguments to this function are incorrect
  |
note: function defined here
 --> src/main.rs:1:4
  |
1 | fn double(x: i32) -> i32 {
  |    ^^^^^^ ------
```

Read the message from top to bottom:

1. `error[E0308]: mismatched types` is the code and short name of the error. You can search for the code.
2. `--> src/main.rs:6:27` is the file, line and column. An editor with rust-analyzer underlines this place for you.
3. The lines with `^` and `-` show the code. `^` marks the main location of the error, `-` marks related locations. The text next to them explains what is wrong.
4. `note:` adds context: here, where the function is declared and what its parameter is.
5. `help:`, when present, suggests a fix. Often it can be applied literally.

If a message is unclear, run `rustc --explain E0308`. The command prints a description of the error with an example of wrong and right code. The same descriptions are collected in the [Rust Compiler Error Index](https://doc.rust-lang.org/error_codes/).

## Fix the first error

One error often drags several others behind it. Fix the first one, rebuild and only then look at the rest. `cargo check` checks the code without generating machine code and is noticeably faster than `cargo build`, so use it in the edit-check loop.

Warnings do not stop the build, but don't ignore them. The `unused_must_use` warning about an unused `Result` means an error will be lost silently. `unused_variables` often points to a typo in a name.

## When the compiler refuses

The borrow checker sometimes rejects code you consider correct. Before fighting it, ask three questions:

- Who owns this value, and when is it dropped?
- Can this reference outlive the value?
- Is there another reference at this moment through which the value is being changed?

Usually the answer to one of them shows the real problem. If not, split the function, limit the scope of the reference or reorder the lines. The techniques are collected in the lesson Working with the borrow checker in the chapter [Ownership system](../04-OWNERSHIP-SYSTEM/README.en.md).

Don't add `.clone()` everywhere the compiler complains. Cloning is sometimes the right answer, but if it appeared only to make the error go away, you are hiding an ownership question that will come back later.

## Study order

The core route goes through chapters 01–07 in order: without ownership you can't understand errors, and without errors you can't understand traits. After chapter 07 you can follow a route for your task: speeding up programs, backend, system utilities, games, embedded devices, WebAssembly, data or security. The routes are described on the page [Learning routes](../00-FOUNDATION/roadmap/README.en.md).

Write code from the first lesson. Reading about ownership is not enough: the rules make sense once the compiler has rejected your own code and you have found out why. The exercises after each lesson and the task sets in [18-PRACTICE](../18-PRACTICE/README.en.md) exist for exactly this.

## Common mistakes

Reading only the first line of the message. The line `mismatched types` says nothing about where the type was expected; that is visible in the labels below.

Searching the internet for an error before trying `rustc --explain`. The compiler's explanation matches your version of the language, while a forum answer may be out of date.

Learning everything at once: async, macros and unsafe code before ownership and traits. These topics build on the basics, and without them their errors look random.

## Exercises

1. Build the `double("21")` example and find all five parts from the list above in the message. Fix the code in two ways: change the variable's type, and parse the string with the `parse` method.
2. Run `rustc --explain E0382` and retell the example from the description in your own words.
3. Open [Learning routes](../00-FOUNDATION/roadmap/README.en.md) and pick a route. Write down which chapters it includes.

## Sources

- [Rust Compiler Error Index](https://doc.rust-lang.org/error_codes/)
- [The Rust Programming Language, 1.3. Hello, Cargo!](https://doc.rust-lang.org/book/ch01-03-hello-cargo.html)
- [rustc book: Lints](https://doc.rust-lang.org/rustc/lints/index.html)
