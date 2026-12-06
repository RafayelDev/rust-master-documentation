---
id: rewriting-hot-paths
type: lesson
title: "Rewriting a hot path in Rust: a method"
level: intermediate
status: review
prerequisites: [measure-first, rust-from-other-languages]
edition: 2024
source_hash: "020182e64796"
---

# Rewriting a hot path in Rust: a method

A common reason to learn Rust is to speed up an existing program in Python, JavaScript, Java or Ruby. Rewriting the whole thing is almost never necessary: usually the time goes into one or two sections, and replacing exactly those gives most of the gain. This lesson describes how to choose the section, draw the boundary, and make sure the new version is both faster and correct.

## What you will learn

- Find a section whose port will pay off.
- Draw the boundary between the old code and the Rust module.
- Check that the new implementation behaves like the old one.
- Measure the gain together with the cost of calling across the boundary.

## Step 1. Find the section

Profile the original program with its native tool: `py-spy` or `cProfile` for Python, the Chrome DevTools profiler or `--cpu-prof` for Node.js, async-profiler for the JVM. A good candidate:

- takes a large share of the time (if the section takes 30% of the time, even an infinitely fast replacement speeds up the program by at most 1.4 times);
- does computation rather than waiting for the network or a database;
- has a narrow interface: simple data in and out (strings, numbers, arrays), not objects with a dozen methods.

Parsing text formats, image and signal processing, numeric loops, compression, string search and matching are usually good fits. Code that mostly calls other services won't get faster.

## Step 2. Draw the boundary

Every call across a language boundary costs time to convert data. So the boundary goes around the loop, not inside it: the Rust function receives the whole file or the whole array and returns the result, rather than being called a million times for each element.

| Source language | Tool | Lesson |
|---|---|---|
| Python | PyO3 and maturin | [Rust from Python, Node.js and other languages](../11-UNSAFE-AND-FFI/08-rust-from-other-languages.en.md) |
| JavaScript in the browser | wasm-bindgen | [wasm-bindgen](../16-SPECIALIZATIONS/webassembly/02-wasm-bindgen.en.md) |
| Node.js | napi-rs | [Rust from Python, Node.js and other languages](../11-UNSAFE-AND-FFI/08-rust-from-other-languages.en.md) |
| C, C++, Go, Java and others | C ABI | [Exposing a Rust library to C](../11-UNSAFE-AND-FFI/06-ffi-exposing-rust.en.md) |

If an FFI boundary is inconvenient, a separate process can be an option: a Rust utility that reads stdin and writes stdout, or a small service.

## Step 3. Pin down the behavior

The riskiest part of a port is subtle differences in behavior: how empty strings, Unicode, rounding and the order of elements with equal keys are handled. Before rewriting, collect a set of real inputs and outputs from the old implementation. Then compare the new one against it, and during the port keep both versions and compare them on random data:

```rust
use std::borrow::Cow;
use std::collections::HashMap;

// Reference: a direct port of the old program's logic, no optimizations.
fn top_words_reference(text: &str) -> Vec<(String, usize)> {
    let mut counts: HashMap<String, usize> = HashMap::new();
    for word in text.split_whitespace() {
        *counts.entry(word.to_lowercase()).or_default() += 1;
    }
    let mut v: Vec<_> = counts.into_iter().collect();
    v.sort_by(|a, b| b.1.cmp(&a.1).then_with(|| a.0.cmp(&b.0)));
    v
}

// New version: doesn't copy a word that needs no lowercasing.
fn top_words_fast(text: &str, needs_lowering: fn(&str) -> bool) -> Vec<(String, usize)> {
    let mut counts: HashMap<Cow<'_, str>, usize> = HashMap::new();
    for word in text.split_whitespace() {
        let key: Cow<'_, str> =
            if needs_lowering(word) { word.to_lowercase().into() } else { word.into() };
        *counts.entry(key).or_default() += 1;
    }
    let mut v: Vec<_> = counts.into_iter().map(|(k, n)| (k.into_owned(), n)).collect();
    v.sort_by(|a, b| b.1.cmp(&a.1).then_with(|| a.0.cmp(&b.0)));
    v
}

// First attempt: "the word has uppercase letters".
fn has_uppercase(w: &str) -> bool {
    w.chars().any(char::is_uppercase)
}

// Fix: "at least one character changes when lowercased".
fn changes_on_lowercase(w: &str) -> bool {
    w.chars().any(|c| c.to_lowercase().ne(std::iter::once(c)))
}

let samples = ["", "Раз два ДВА раз", "a A a b", "  пробелы   вокруг  ", "Ǆ ǆ ǅ"];
let checks: [(&str, fn(&str) -> bool); 2] =
    [("has_uppercase", has_uppercase), ("changes_on_lowercase", changes_on_lowercase)];
for (name, check) in checks {
    let bad: Vec<&str> = samples
        .iter()
        .copied()
        .filter(|s| top_words_fast(s, check) != top_words_reference(s))
        .collect();
    println!("{name}: расхождения на {bad:?}");
}
```

```output
has_uppercase: расхождения на ["Ǆ ǆ ǅ"]
changes_on_lowercase: расхождения на []
```

The comparison immediately found a bug in the first attempt. Here `ǆ` has three forms: lowercase `ǆ`, uppercase `Ǆ`, and titlecase `ǅ`, used at the start of a word. The titlecase form doesn't count as uppercase (`is_uppercase` returns `false`), so the first version left `ǅ` as is, and the word was counted separately. The fixed check asks exactly what's needed: will the character change when lowercased. Property testing from chapter 13 is good at finding such inputs.

## Step 4. Measure with the boundary

Compare the time of the whole operation from the calling code's point of view, including data conversion across the boundary. The Rust function itself may be much faster, but if copying strings from Python and back takes as long as the old implementation, there's no gain. Typical solutions: pass bytes instead of lists of strings, return a finished result instead of intermediate structures, use the buffer protocol or `numpy` arrays without copying.

## Step 5. Roll out gradually

Keep the option to switch back to the old implementation with a configuration flag. Enable the new one for part of the load, compare results and metrics, then expand. This approach is covered in detail in the lesson [Migrating a codebase to Rust incrementally](../15-SOFTWARE-ARCHITECTURE/07-incremental-migration.en.md).

## Common mistakes

Rewriting a section that the profile didn't show as hot. Speeding up a part that takes 5% of the time is invisible to the user.

Calling the Rust function inside a loop on the Python or JavaScript side, one element at a time. The boundary costs eat the gain.

Comparing the new version only on "good" data. Discrepancies show up on empty inputs, Unicode, very large numbers and NaN.

## Exercises

1. Profile your Python or JavaScript program and choose one section using the criteria from step 1. Estimate the maximum possible speedup of the whole program.
2. For the chosen section, write a set of twenty "input, expected output" pairs taken from the real behavior of the old version.
3. Port the section to Rust, connect it to the original program, and measure the time including data transfer.

## Sources

- [The PyO3 user guide](https://pyo3.rs/)
- [napi-rs](https://napi.rs/)
- [The Rust Performance Book](https://nnethercote.github.io/perf-book/)
- [Amdahl's law (Wikipedia)](https://en.wikipedia.org/wiki/Amdahl%27s_law)
