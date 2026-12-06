---
id: code-coverage
type: lesson
title: "Code coverage"
level: intermediate
status: review
prerequisites: [unit-tests, integration-tests]
edition: 2024
source_hash: "030649448c83"
---

# Code coverage

Coverage shows which lines and branches ran during the tests. It doesn't say the code is correct: a line may have run without a single check of its result. But an uncovered line is definitely untested, and the report quickly reveals forgotten error branches. In Rust, coverage is built on LLVM instrumentation, enabled by the `-C instrument-coverage` flag.

## What you will learn

- Build a coverage report with `cargo llvm-cov`.
- Understand the difference between line, function and branch coverage.
- Exclude code from the report and export data in CI.
- Avoid turning the coverage percentage into a goal.

## What "covered" means

```rust
fn shipping_cost(weight_kg: f64, express: bool) -> Result<u32, String> {
    if weight_kg <= 0.0 {
        return Err("вес должен быть положительным".into());
    }
    let base = if weight_kg < 1.0 { 300 } else { 300 + (weight_kg * 50.0) as u32 };
    Ok(if express { base * 2 } else { base })
}

println!("{:?}", shipping_cost(2.0, false));
println!("{:?}", shipping_cost(0.5, true));
```

```output
Ok(400)
Ok(600)
```

These two calls run every line of the function except `return Err(...)`. Line coverage will be high, even though the error for zero weight has never been checked. Branch coverage is more precise: it separately counts whether each side of each `if` ran. But it won't notice either that `weight_kg = f64::NAN` passes the `<= 0.0` check and yields a cost of 300.

## `cargo llvm-cov`

The third-party `cargo-llvm-cov` builds the tests with instrumentation, runs them and builds the report. It needs the `llvm-tools-preview` component.

```text
rustup component add llvm-tools-preview
cargo install cargo-llvm-cov

cargo llvm-cov                         # per-file summary in the terminal
cargo llvm-cov --html --open           # HTML with highlighted lines
cargo llvm-cov --lcov --output-path lcov.info   # for Codecov and similar
cargo llvm-cov --branch                # branch coverage, needs nightly
```

The summary shows, for each file, the percentage of covered regions, functions and lines. A region is a contiguous piece of code with no branches; it's the most precise of the stable metrics.

An alternative is `cargo-tarpaulin`; it works mainly on Linux x86_64 and uses its own data collection mechanism.

## Exclusions

Code that doesn't need coverage (debug `Debug` implementations, a `main` that parses arguments) can be excluded. `cargo llvm-cov` has the `--ignore-filename-regex` flag for this, and nightly has the `#[coverage(off)]` attribute. Exclude little and deliberately: if exclusion becomes a habit, the report loses its meaning.

## How to use coverage

It's useful to look at what's uncovered in changed code. Services like Codecov show coverage line by line in a pull request: you can see that a new error branch has no test.

It's harmful to set a goal of "90% coverage". People start writing tests for the percentage: calling functions without checks just to execute the lines. A threshold in CI makes sense only as protection against a sharp drop, not as a quality bar.

## Common mistakes

Treating 100% coverage as proof that there are no bugs. The `NAN` example above passes with full line coverage.

Measuring coverage of unit tests only. By default `cargo llvm-cov` counts unit and integration tests, and doc tests too (the latter with the `--doctests` flag on nightly). Make sure the report includes what you think it does.

Including generated code and test utilities in the report. Coverage of files from `tests/` or code from `build.rs` distorts the final number.

## Exercises

1. Build an HTML report for your project and find three uncovered error-handling branches. Write tests for them.
2. Add a test that checks `shipping_cost(f64::NAN, false)` and fix the function.
3. Set up `lcov.info` export and view the report in an editor extension that highlights coverage (for example, Coverage Gutters for VS Code).

## Sources

- [The rustc book: Instrumentation-based Code Coverage](https://doc.rust-lang.org/rustc/instrument-coverage.html)
- [cargo-llvm-cov](https://github.com/taiki-e/cargo-llvm-cov)
- [The Rust Unstable Book: coverage_attribute](https://doc.rust-lang.org/unstable-book/language-features/coverage-attribute.html)
