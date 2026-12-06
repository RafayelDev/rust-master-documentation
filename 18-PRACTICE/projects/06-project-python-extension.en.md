---
id: project-python-extension
type: project
title: "Project: speed up a Python module with PyO3"
level: intermediate
status: review
prerequisites: [measure-first, rewriting-hot-paths, rust-from-other-languages, rayon, benchmarks]
edition: 2024
source_hash: "21b598119cf0"
---

# Project: speed up a Python module with PyO3

You'll take a slow function from a Python program, rewrite it in Rust, and plug it back in as an ordinary module installed with `pip`. The Python code around it doesn't change. This is the most common reason people come to learn Rust: not to rewrite everything, but to replace one hot spot and prove with a measurement that the replacement was worth it.

## What you will build

The worked example is counting word frequencies across a large set of texts. In Python it looks innocent:

```python
import re
from collections import Counter

WORD = re.compile(r"\w+")

def word_counts(texts: list[str]) -> dict[str, int]:
    c = Counter()
    for t in texts:
        c.update(w.lower() for w in WORD.findall(t))
    return dict(c)
```

You'll make a `fastwords` package with a function of the same signature and the same result:

```text
$ maturin develop --release
$ python bench.py
python:   word_counts  N.NN s
fastwords.word_counts  N.NN s  (×K)
results equal: True
```

Your own numbers go in place of `N.NN` and `K`, and those are what you write in the README. How much faster it gets can't be said in advance: it depends on the corpus and the machine. If you're speeding up your own code rather than this example, any pure function that takes a noticeable share of time in the profiler will do.

## Requirements

Lessons: ["Measure first: profiling"](../../14-PERFORMANCE/01-measure-first.en.md), ["Rewriting a hot path in Rust: a method"](../../14-PERFORMANCE/07-rewriting-hot-paths.en.md), ["Rust from Python (PyO3), Node.js and other languages"](../../11-UNSAFE-AND-FFI/08-rust-from-other-languages.en.md), ["Strings: String, &str and UTF-8"](../../05-DATA-STRUCTURES/06-strings.en.md), ["HashMap and BTreeMap"](../../05-DATA-STRUCTURES/08-hashmap-and-btreemap.en.md), ["Data parallelism with Rayon"](../../10-CONCURRENCY-AND-ASYNC/07-rayon.en.md), ["Benchmarks with criterion"](../../13-TESTING-AND-QUALITY/06-benchmarks.en.md).

Tools: Python 3.9+, `maturin` (`pip install maturin`), a virtual environment. Crates: `pyo3` with the `extension-module` feature; `rayon` for milestone 5.

## Milestones

### 1. Measure before writing Rust

Assemble a corpus: say, 50,000 paragraphs from any open text collection, saved to a file. Write a `bench.py` that loads the corpus, calls the function five times and prints the best time. Run `python -m cProfile` or `py-spy` on the whole program the function lives in, and make sure it really is hot.

Done when: you have a number for "this many seconds of the program's total time go to this function". If the share is under 20%, making the function ten times faster gives the program less than 20%; decide whether to go on.

### 2. An empty module

`maturin new -b pyo3 fastwords`, a function `#[pyfunction] fn hello() -> &'static str`, `maturin develop`, a call from Python.

Done when: `python -c "import fastwords; print(fastwords.hello())"` works in the virtual environment.

### 3. A direct port

`fn word_counts(texts: Vec<String>) -> HashMap<String, usize>`. PyO3 converts `list[str]` and `dict` itself. Reproduce the word splitting exactly: `\w` in Python means Unicode letters, digits and `_`, so `char::is_alphanumeric() || c == '_'` is close, but check it with tests. Python's `lower()` and Rust's `to_lowercase()` don't agree on every character (for example, `İ`).

Done when: a Python test (`pytest`) compares the results of the two implementations on the whole corpus and on a set of edge cases: an empty string, punctuation only, Cyrillic, `İstanbul`, emoji.

### 4. Remove extra copies

`Vec<String>` copies every string from Python into Rust. Take `Vec<PyBackedStr>` or `&Bound<'_, PyList>` and read the strings without copying. Inside the function don't create a `String` for every word: look up `HashMap<String, usize>` by `&str` with `entry_ref` from `hashbrown`, or `get_mut` with a fallback to insertion.

Done when: a measurement shows what this milestone gained over the direct port. Write down both numbers.

### 5. Parallelism and the GIL

Release the GIL during the computation (`py.allow_threads(|| ...)`; in newer PyO3 versions the method may have a different name, so check the documentation for your version). Split the texts into chunks, count each chunk into its own `HashMap` with `rayon`, and merge them.

Done when: on an 8-core machine the function is faster than the single-threaded version, and Python threads running alongside it don't freeze.

### 6. Wheels and CI

`maturin build --release` produces a `.whl`. Set up GitHub Actions with `maturin generate-ci github`: wheels for Linux, macOS and Windows.

Done when: `pip install fastwords-*.whl` in a clean environment on another machine works without Rust installed.

### 7. Extras

- Return the result as a `numpy` array through the `numpy` crate if it goes on into numerical code.
- Compare with the same function in Cython, and in `numba` if it's numerical.

## How to check the result

- `pytest` compares the Python and Rust results on the corpus and edge cases: they're equal.
- `bench.py` prints the time of both implementations on the same corpus; the README has a table for milestones 3–5 with a description of the machine.
- `cargo test` for the pure Rust logic moved into functions without `pyo3`, and `cargo clippy -- -D warnings`.
- The time of the whole program, not just the function, went down. Write that number down too: it is the result of the project.

## Sources

- [PyO3 user guide](https://pyo3.rs/)
- [maturin documentation](https://www.maturin.rs/)
- [Python `re` module documentation: the `\w` syntax](https://docs.python.org/3/library/re.html#regular-expression-syntax)
- [`char::to_lowercase` documentation](https://doc.rust-lang.org/std/primitive.char.html#method.to_lowercase)
