---
id: rust-from-other-languages
type: lesson
title: "Rust from Python (PyO3), Node.js and other languages"
level: intermediate
status: review
prerequisites: [ffi-exposing-rust, error-design]
edition: 2024
source_hash: "5e04ecda2ce7"
---

# Rust from Python (PyO3), Node.js and other languages

A common way for Rust to enter a company isn't a full rewrite but a module for a hot spot in a Python or JavaScript program. That's how polars, pydantic-core and ruff work in the Python world, and SWC, Rspack and Biome in the JavaScript world. Every popular environment has tools that take care of the C ABI, type conversion and package building.

## What you will learn

- Write a Python module with PyO3 and build it with maturin.
- Understand which types cross between Python and Rust and what each boundary crossing costs.
- Know the equivalent tools for Node.js, Ruby, Java and mobile platforms.

## PyO3 and maturin

```text
pip install maturin
maturin new --bindings pyo3 fastcount
```

<!-- editorial: ignore-reason the example uses the external pyo3 crate and is built with maturin -->
```rust,ignore
use pyo3::prelude::*;
use std::collections::HashMap;

/// Counts word frequencies. Runs without the GIL.
#[pyfunction]
fn word_counts(py: Python<'_>, text: String) -> HashMap<String, usize> {
    py.allow_threads(|| {
        let mut counts = HashMap::new();
        for w in text.split_whitespace() {
            *counts.entry(w.to_lowercase()).or_insert(0) += 1;
        }
        counts
    })
}

#[pyfunction]
fn parse_port(s: &str) -> PyResult<u16> {
    s.parse().map_err(|e| pyo3::exceptions::PyValueError::new_err(format!("порт: {e}")))
}

#[pymodule]
fn fastcount(m: &Bound<'_, PyModule>) -> PyResult<()> {
    m.add_function(wrap_pyfunction!(word_counts, m)?)?;
    m.add_function(wrap_pyfunction!(parse_port, m)?)?;
    Ok(())
}
```

```text
maturin develop --release
python -c "import fastcount; print(fastcount.word_counts('a b a'))"
```

- `#[pyfunction]` creates a wrapper that converts arguments from Python objects to Rust types and back: `str` ↔ `String`/`&str`, `dict` ↔ `HashMap`, `list` ↔ `Vec`.
- `PyResult<T>` and `PyErr` turn into Python exceptions. The error from `parse_port` arrives in Python as a `ValueError`.
- `py.allow_threads` releases the global interpreter lock (GIL) for the duration of the computation, and other Python threads keep running.
- `maturin develop` builds the module and installs it into the current virtual environment; `maturin build --release` builds wheels for publishing on PyPI.

## The cost of the boundary

Each call from Python into Rust costs an argument conversion. For a `String` that's copying the whole string, for a `list` of a million numbers it's building a `Vec` of a million elements. So the gains come from functions that do a lot of work per call, not from functions that Python calls in a loop, one per element. For numeric arrays use the `numpy` crate for PyO3: it gives access to a NumPy array's buffer without copying.

## Other languages

| Environment | Tool | Build |
|---|---|---|
| Node.js | napi-rs (Node-API) | `@napi-rs/cli`, an npm package with prebuilt binaries |
| Browser and Node.js | wasm-bindgen | `wasm-pack`, lesson [wasm-bindgen](../16-SPECIALIZATIONS/webassembly/02-wasm-bindgen.en.md) |
| Ruby | magnus, rb-sys | A gem with a native extension |
| Java, Kotlin | jni | JNI; the library is loaded with `System.loadLibrary` |
| Swift, Kotlin (mobile) | UniFFI | Generates bindings from an interface description |
| C# | csbindgen, a hand-written C ABI | P/Invoke |
| Go | C ABI + cgo | A `staticlib` and a header from cbindgen |

## Common mistakes

Calling a Rust function from Python in a per-element loop. The conversion overhead eats the gain; pass the whole array in one call.

Holding the GIL during long computations. The other Python threads will wait; use `allow_threads`.

Panicking in a module function. PyO3 catches the panic and turns it into a `PanicException`, but that signals a bug in the code, not a way to report bad data. Return a `PyErr`.

## Exercises

1. Build `fastcount` with maturin and compare the time of `word_counts` with `collections.Counter` on a large text.
2. Add a function that takes a `Vec<f64>` and returns the mean, and measure how much time goes into converting a list of a million numbers.
3. Do the same for Node.js with napi-rs.

## Sources

- [The PyO3 user guide](https://pyo3.rs/)
- [Maturin User Guide](https://www.maturin.rs/)
- [NAPI-RS](https://napi.rs/)
- [The UniFFI user guide](https://mozilla.github.io/uniffi-rs/)
