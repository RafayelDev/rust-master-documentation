---
id: wasm-bindgen
type: lesson
title: "wasm-bindgen and JavaScript"
level: intermediate
status: review
prerequisites: [wasm-basics, structs, result-and-question-mark]
edition: 2024
source_hash: "ff908f3f8c8c"
---

# wasm-bindgen and JavaScript

In the previous lesson a string was passed into Wasm by hand: allocate a buffer, copy the bytes, pass the address and length. `wasm-bindgen` generates that code for you on both sides: Rust functions take `&str`, `String`, structs and `Result`, and JavaScript gets an ordinary module with functions and classes. `wasm-pack` builds it all into a package you load in the browser or publish to npm.

## What you will learn

- Export functions, structs and methods to JavaScript.
- Import JavaScript functions into Rust.
- Return errors that become exceptions in JavaScript.
- Build a package with `wasm-pack` and load it on a page.

## The library

```toml
[package]
name = "words"
version = "0.1.0"
edition = "2024"

[lib]
crate-type = ["cdylib", "rlib"]

[dependencies]
wasm-bindgen = "0.2"
```

`rlib` next to `cdylib` is there so the same library can be tested with ordinary `cargo test` and used from other Rust crates.

<!-- editorial: ignore-reason needs the wasm-bindgen crate; the code was checked with cargo check using wasm-bindgen 0.2.130 on x86_64, and the functions only work in a Wasm environment -->

```rust,ignore
use std::collections::HashMap;
use wasm_bindgen::prelude::*;

#[wasm_bindgen]
extern "C" {
    // Importing a JavaScript function: console.log.
    #[wasm_bindgen(js_namespace = console)]
    fn log(s: &str);
}

#[wasm_bindgen]
pub fn greet(name: &str) -> String {
    format!("Привет, {name}!")
}

#[wasm_bindgen]
pub struct Counter {
    words: HashMap<String, u32>,
}

#[wasm_bindgen]
impl Counter {
    #[wasm_bindgen(constructor)]
    pub fn new() -> Counter {
        Counter { words: HashMap::new() }
    }

    pub fn add_text(&mut self, text: &str) {
        for word in text.split_whitespace() {
            *self.words.entry(word.to_lowercase()).or_default() += 1;
        }
    }

    pub fn count(&self, word: &str) -> u32 {
        self.words.get(&word.to_lowercase()).copied().unwrap_or(0)
    }

    #[wasm_bindgen(getter)]
    pub fn unique(&self) -> usize {
        self.words.len()
    }
}

#[wasm_bindgen]
pub fn parse_number(s: &str) -> Result<f64, JsError> {
    s.trim().parse::<f64>().map_err(|e| JsError::new(&format!("не число: {e}")))
}

// Runs once when the module loads.
#[wasm_bindgen(start)]
fn start() {
    log("модуль загружен");
}
```

What each attribute does:

- `#[wasm_bindgen]` on a function exports it. `&str` as input: the generated JavaScript encodes the string as UTF-8 and copies it into module memory itself. `String` as output: JavaScript gets an ordinary string, and the memory in Wasm is freed.
- On a struct and an `impl` block it creates a JavaScript class. `constructor` turns `new` into `new Counter()`, and `getter` turns a method into the `c.unique` property.
- `Result<T, JsError>` becomes an `Error` exception with your message in JavaScript. A panic in Wasm aborts the call too, but by default the message is lost (see below).
- `extern "C"` with `#[wasm_bindgen]` imports a JavaScript function. For the whole browser API there are ready-made bindings: the `js-sys` (JavaScript built-in objects) and `web-sys` (DOM, `fetch`, `canvas`) crates.
- `#[wasm_bindgen(start)]` is called when the module initializes.

## Building and loading

```text
cargo install wasm-pack
wasm-pack build --target web
```

The `pkg/` folder will contain `words_bg.wasm`, `words.js` with the glue code and `words.d.ts` with TypeScript types. Loading on a page:

```javascript
import init, { greet, Counter, parse_number } from "./pkg/words.js";

await init(); // loads the .wasm and calls start(): the console shows «модуль загружен»
console.log(greet("мир")); // Привет, мир!

const c = new Counter();
c.add_text("Rust и Wasm и JS");
console.log(c.count("и"), c.unique); // 2 4
c.free(); // free the struct memory in Wasm

try {
  parse_number("abc");
} catch (e) {
  console.log(e.message); // не число: invalid float literal
}
```

`c.free()` matters. The `Counter` object lives in Wasm memory, and JavaScript holds only its handle. The JavaScript garbage collector knows nothing about Wasm memory. With the `--weak-refs` flag, `wasm-bindgen` registers such objects in a `FinalizationRegistry` and frees them once the JavaScript object is collected. But when collection happens is unspecified, so for large structs an explicit `free()` is more reliable.

`--target web` produces an ES module for the browser. For bundlers like Vite and webpack there's `--target bundler`, and for Node.js `--target nodejs`.

## Panics and debugging

By default a panic in Wasm shows up in the console as `RuntimeError: unreachable`, with no message. The `console_error_panic_hook` crate redirects the panic message to `console.error`:

<!-- editorial: ignore-reason needs the wasm-bindgen and console_error_panic_hook crates and a Wasm environment -->

```rust,ignore
#[wasm_bindgen(start)]
fn start() {
    console_error_panic_hook::set_once();
}
```

Tests that need a browser or Node.js run through `wasm-bindgen-test` and `wasm-pack test --node` or `--headless --chrome`. Logic that doesn't touch JavaScript (like word counting in `Counter`) is easier to test with ordinary `cargo test`, which is what the `rlib` is for.

## The cost of the boundary

Every call through `wasm-bindgen` with a string copies it and re-encodes it from JavaScript's UTF-16 to Rust's UTF-8. For one call per button click that's invisible. For a million calls in a loop the boundary becomes the bottleneck. Pass data in large chunks: one call with an array instead of a thousand calls with a number. Typed arrays (`&[f32]`, `Vec<u8>`) are copied as a single block.

## Common mistakes

Not calling `free()` on long-lived objects created in a loop. Wasm memory grows even though the JavaScript objects are unreachable.

Expecting Rust code to beat JavaScript on any task. Short functions with frequent calls across the boundary are often slower than the same code in JavaScript. The gain shows up on heavy computation inside Wasm.

Using `std::time::Instant::now()` or `std::thread` on `wasm32-unknown-unknown`. They compile but panic when called. For time there's `js_sys::Date::now()` or `web_sys::Performance`.

## Exercises

1. Add a `top(n: usize) -> Vec<String>` method to `Counter` that returns the most frequent words, and look at its type in `words.d.ts`.
2. Import `window.alert` through `extern "C"` and call it from Rust.
3. Using `web-sys`, find a `<textarea>` element on the page and count the words in it on every input.

## Sources

- [The wasm-bindgen Guide](https://wasm-bindgen.github.io/wasm-bindgen/)
- [wasm-bindgen crate documentation](https://docs.rs/wasm-bindgen)
- [web-sys crate documentation](https://docs.rs/web-sys)
- [wasm-pack](https://github.com/drager/wasm-pack)
