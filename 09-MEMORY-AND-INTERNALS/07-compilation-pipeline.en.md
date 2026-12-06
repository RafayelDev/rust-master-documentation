---
id: compilation-pipeline
type: lesson
title: "How Rust compiles: HIR, MIR, LLVM"
level: advanced
status: review
prerequisites: [monomorphization-and-dispatch]
edition: 2024
source_hash: "9f9dc940a451"
---

# How Rust compiles: HIR, MIR, LLVM

`rustc` turns source code into machine code through several intermediate representations. Knowing them is practical: borrow errors are born at the MIR level, a slow build often comes down to LLVM, and flags like `--emit` show each stage. This lesson follows the path from text to executable.

## What you will learn

- The sequence of stages: parsing, macro expansion, HIR, type checking, MIR, LLVM IR, machine code, linking.
- At which stage type checking, borrow checking and monomorphization happen.
- How to look at the intermediate representations and find where build time goes.

## Stages

| Stage | What happens | What you can see |
|---|---|---|
| Lexing and parsing | Text becomes tokens, then an AST | Syntax errors |
| Macro expansion and name resolution | Macros expand, `use` items are bound to items | `cargo expand` |
| HIR | A simplified tree: `for` becomes `loop` with `match`, `?` becomes `match` | `-Zunpretty=hir` (nightly) |
| Type and trait checking | Type inference, selecting trait implementations | Errors E0308, E0277 |
| MIR | A graph of basic blocks with explicit moves and drops | `--emit mir` |
| Borrow checking | Runs on MIR | Errors E0499, E0502, E0505 |
| Monomorphization and codegen | Generic functions are copied per type, MIR is translated to LLVM IR | `--emit llvm-ir` |
| LLVM | Optimizations and machine code generation for the target platform | `--emit asm` |
| Linking | Object files and libraries are combined into an executable | Linker errors |

## MIR with your own eyes

Take a small file and ask the compiler to emit MIR:

```rust
fn add_one(v: Vec<i32>) -> Vec<i32> {
    let mut v = v;
    v.push(1);
    v
}

fn main() {
    let v = add_one(vec![]);
    println!("{}", v.len());
}
```

```output
1
```

```text
rustc --emit mir -o add.mir add.rs
```

An excerpt of `add.mir` for the `add_one` function (rustc 1.100):

```text
bb0: {
    _2 = move _1;
    _4 = &mut _2;
    _3 = Vec::<i32>::push(move _4, const 1_i32) -> [return: bb1, unwind: bb2];
}

bb1: {
    _0 = move _2;
    return;
}

bb2 (cleanup): {
    drop(_2) -> [return: bb3, unwind terminate(cleanup)];
}
```

The function is split into basic blocks `bb0`, `bb1`… Variables are numbered (`_0` is the return value, `_1` is the parameter), every move is written explicitly (`move _1`), and block `bb2` describes what to drop if `push` panics. Since all moves, borrows and drops are explicit in MIR, borrow checking runs on it: it tracks which variables are initialized and which borrows are active at each point in the graph.

## Where build time goes

```text
cargo build --timings
```

The command produces an HTML report in `target/cargo-timings/` with each crate's compile time and the degree of parallelism. Common causes of slow builds:

- LLVM processes a lot of code because of monomorphization: large generic functions called with many types;
- procedural macros and `syn` are compiled first and hold up everything else;
- one large crate doesn't parallelize as well as several small ones;
- linking a large binary takes seconds; faster linkers (`lld`, `mold`) cut that down.

Nightly supports `-Zself-profile`, which shows the time of each query inside the compiler.

## Incremental compilation

In a debug build `rustc` saves query results in `target/` and on the next build recomputes only what depends on the changed code. That's why the second build after editing one function is noticeably faster than the first. In a release build incrementality is off by default for better optimization.

## Common mistakes

Expecting `cargo check` to find every build error. `check` stops after borrow checking and doesn't run code generation, so it won't see linker errors and some const evaluation errors.

Judging build speed by a clean build. For day-to-day work, what matters is the incremental rebuild after a small edit.

Trying to speed up the build without looking at `--timings`.

## Exercises

1. Run `rustc --emit mir` on a function with `if let` and find the branch in the output.
2. Run `cargo build --timings` on your project and find the crate that keeps the build sequential the longest.
3. Compare the time of `cargo check` and `cargo build` after changing one line.

## Sources

- [Rust Compiler Development Guide: Overview of the compiler](https://rustc-dev-guide.rust-lang.org/overview.html)
- [Rust Compiler Development Guide: The MIR](https://rustc-dev-guide.rust-lang.org/mir/index.html)
- [The rustc book: Command-line arguments (--emit)](https://doc.rust-lang.org/rustc/command-line-arguments.html#--emit-specifies-the-types-of-output-files-to-generate)
- [The Cargo Book: Reporting build timings](https://doc.rust-lang.org/cargo/reference/timings.html)
