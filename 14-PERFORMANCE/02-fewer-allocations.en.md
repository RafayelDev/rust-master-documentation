---
id: fewer-allocations
type: lesson
title: "Fewer allocations"
level: intermediate
status: review
prerequisites: [measure-first, strings, vec]
edition: 2024
source_hash: "f1ab51e47c74"
---

# Fewer allocations

A heap allocation is a call into the allocator, which looks for a free block, sometimes takes a lock, and sometimes calls into the OS. Each one is cheap on its own, but a million allocations in a parsing loop show up in the profile as `malloc`, `free` and `memcpy`. Most of the time they can be removed without complicating the code: borrow instead of copying, allocate up front, and reuse buffers.

## What you will learn

- Count allocations instead of guessing about them.
- Replace `String` with `&str` where the data already exists.
- Use `with_capacity`, `clear` and buffer reuse.
- Apply `Cow` and collections with inline storage.

## Example: parsing CSV

Instead of guessing, let's count allocations. A wrapper global allocator increments a counter on every `alloc` and `realloc`, as in the allocators lesson:

```rust
use std::alloc::{GlobalAlloc, Layout, System};
use std::sync::atomic::{AtomicUsize, Ordering};

struct Counting;

static ALLOCS: AtomicUsize = AtomicUsize::new(0);

unsafe impl GlobalAlloc for Counting {
    unsafe fn alloc(&self, layout: Layout) -> *mut u8 {
        ALLOCS.fetch_add(1, Ordering::Relaxed);
        unsafe { System.alloc(layout) }
    }
    unsafe fn dealloc(&self, ptr: *mut u8, layout: Layout) {
        unsafe { System.dealloc(ptr, layout) }
    }
    unsafe fn realloc(&self, ptr: *mut u8, layout: Layout, new_size: usize) -> *mut u8 {
        ALLOCS.fetch_add(1, Ordering::Relaxed);
        unsafe { System.realloc(ptr, layout, new_size) }
    }
}

#[global_allocator]
static GLOBAL: Counting = Counting;

fn count<R>(f: impl FnOnce() -> R) -> (R, usize) {
    let before = ALLOCS.load(Ordering::Relaxed);
    let r = f();
    (r, ALLOCS.load(Ordering::Relaxed) - before)
}

// Naive: a new String and a new Vec for every line.
fn parse_naive(input: &str) -> Vec<Vec<String>> {
    input
        .lines()
        .map(|line| line.split(',').map(|f| f.trim().to_string()).collect())
        .collect()
}

// No allocations per field: slices refer to the original text.
fn parse_borrowed(input: &str) -> Vec<Vec<&str>> {
    input.lines().map(|line| line.split(',').map(str::trim).collect()).collect()
}

// Column sum with a reused buffer.
fn column_sum(input: &str, col: usize) -> f64 {
    let mut fields: Vec<&str> = Vec::with_capacity(8);
    let mut sum = 0.0;
    for line in input.lines() {
        fields.clear();
        fields.extend(line.split(',').map(str::trim));
        if let Some(v) = fields.get(col).and_then(|f| f.parse::<f64>().ok()) {
            sum += v;
        }
    }
    sum
}

fn main() {
    let mut csv = String::new();
    for i in 0..1000 {
        csv.push_str(&format!("item{i}, {}.5, склад-{}\n", i % 100, i % 7));
    }

    let (rows, n) = count(|| parse_naive(&csv));
    println!("наивный разбор: {} строк, {n} выделений", rows.len());
    let (rows, n) = count(|| parse_borrowed(&csv));
    println!("срезы: {} строк, {n} выделений", rows.len());
    let (sum, n) = count(|| column_sum(&csv, 1));
    println!("сумма столбца: {sum}, {n} выделений");
}
```

```output
наивный разбор: 1000 строк, 4009 выделений
срезы: 1000 строк, 1009 выделений
сумма столбца: 50000, 1 выделений
```

The naive version creates a `String` for each of the three fields and a `Vec` for each line, which is four allocations per line. The slice version keeps only the `Vec` per line: the fields refer to the original text. As for the column sum, it doesn't store lines at all, and it reuses one `fields` buffer through `clear()`: memory allocated once stays with the vector.

## Techniques

Borrow instead of copying. A function that only reads a string takes `&str`, not `String`. A struct that lives no longer than the input data stores `&'a str`.

Allocate up front when the size is known or can be estimated:

```rust
let words = ["мир", "труд", "май"];
let mut out = String::with_capacity(words.iter().map(|w| w.len() + 1).sum());
for w in words {
    out.push_str(w);
    out.push(' ');
}
println!("{} байт, ёмкость {}", out.len(), out.capacity());
```

```output
23 байт, ёмкость 23
```

Without `with_capacity`, the string would reallocate several times as it grew. The same goes for `Vec::with_capacity` and `HashMap::with_capacity`, and `collect()` from an iterator with a known length allocates once on its own.

Reuse buffers in a loop: `buf.clear()` instead of `let buf = Vec::new()` on every iteration. For reading lines from a file, `reader.read_line(&mut line)` with one `String` instead of the `lines()` iterator, which creates a new string each time.

Use `Cow<str>` when a change is rarely needed:

```rust
use std::borrow::Cow;

fn normalize(s: &str) -> Cow<'_, str> {
    if s.contains('\t') {
        Cow::Owned(s.replace('\t', "    "))
    } else {
        Cow::Borrowed(s)
    }
}

for s in ["без табуляции", "с\tтабуляцией"] {
    let n = normalize(s);
    let kind = if matches!(n, Cow::Borrowed(_)) { "заимствовано" } else { "скопировано" };
    println!("{kind}: {n}");
}
```

```output
заимствовано: без табуляции
скопировано: с    табуляцией
```

For small collections that usually fit in a few elements, the `smallvec` and `arrayvec` crates store the first N elements right inside the struct, with no heap. For many short strings there are `compact_str` and interning (one copy of each unique string).

## What not to do

Don't rewrite everything with references and lifetimes on principle. A `String` in a configuration struct created once costs nothing. Optimize the places the profiler showed to be hot.

## Common mistakes

`.clone()` to "calm down" the borrow checker in a hot loop. Often it's enough to change the order of operations or narrow the scope of a reference.

`format!` in a loop to build a `HashMap` key. Use a tuple `(a, b)` as the key or `write!` into a reused string.

Calling `to_string()` on arguments only to pass them to a function that takes `&str`.

## Exercises

1. Hook the allocation counter into your program and find the function that allocates most often.
2. Rewrite line-by-line file reading from `lines()` to `read_line` with one buffer and compare the number of allocations.
3. Write a function `escape_html(&str) -> Cow<str>` that copies the string only if it contains `<`, `>` or `&`.

## Sources

- [The Rust Performance Book: Heap Allocations](https://nnethercote.github.io/perf-book/heap-allocations.html)
- [std::borrow::Cow](https://doc.rust-lang.org/std/borrow/enum.Cow.html)
- [std::alloc::GlobalAlloc](https://doc.rust-lang.org/std/alloc/trait.GlobalAlloc.html)
- [Vec: Capacity and reallocation](https://doc.rust-lang.org/std/vec/struct.Vec.html#capacity-and-reallocation)
