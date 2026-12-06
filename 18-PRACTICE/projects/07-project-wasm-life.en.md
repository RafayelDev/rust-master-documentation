---
id: project-wasm-life
type: project
title: "Project: Conway's Game of Life in the browser with Wasm"
level: intermediate
status: review
prerequisites: [wasm-basics, wasm-bindgen, vec, measure-first, binary-size]
edition: 2024
source_hash: "93f4c58f076e"
---

# Project: Conway's Game of Life in the browser with Wasm

You'll write Conway's cellular automaton: the logic in Rust compiled to WebAssembly, the drawing on a `<canvas>` from JavaScript. The rules fit in two lines, so all your attention goes to the boundary between Rust and JavaScript: what to pass across it, how not to copy the grid every frame, and where the time actually goes.

## What you will build

A page with a 256 × 256 grid, "pause", "step", "clear" and "random" buttons, and a frames-per-second counter. Clicking a cell toggles it. The rules (B3/S23):

- a dead cell with exactly three live neighbors comes alive;
- a live cell with two or three neighbors survives;
- every other cell dies or stays dead.

The grid wraps around into a torus: the right edge neighbors the left one, the top neighbors the bottom.

```text
$ wasm-pack build --target web --release
[INFO]: :-) Your wasm pkg is ready to publish at ./pkg.
$ python -m http.server 8000
```

Then open `http://localhost:8000` in a browser.

## Requirements

Lessons: ["WebAssembly basics"](../../16-SPECIALIZATIONS/webassembly/01-wasm-basics.en.md), ["wasm-bindgen and JavaScript"](../../16-SPECIALIZATIONS/webassembly/02-wasm-bindgen.en.md), ["Vectors: Vec<T>"](../../05-DATA-STRUCTURES/07-vec.en.md), ["Iterators"](../../05-DATA-STRUCTURES/10-iterators.en.md), ["Unit tests"](../../13-TESTING-AND-QUALITY/01-unit-tests.en.md), ["Measure first: profiling"](../../14-PERFORMANCE/01-measure-first.en.md), ["Binary size"](../../14-PERFORMANCE/08-binary-size.en.md).

Tools: the `wasm32-unknown-unknown` target (`rustup target add wasm32-unknown-unknown`), `wasm-pack`, any static HTTP server. Crates: `wasm-bindgen`; `js-sys` for random numbers (`Math.random`) or `getrandom` with `wasm_js` support; `web-sys` for milestone 5.

## Milestones

### 1. Logic without a browser

`struct Universe { width: u32, height: u32, cells: Vec<u8> }`, where `0` is a dead cell and `1` a live one. Methods `tick(&mut self)`, `toggle(row, col)`, `get(row, col)`. `tick` computes the next generation into a second buffer and swaps the buffers with `std::mem::swap` instead of allocating a new `Vec` on every step.

Done when: unit tests on the normal target (`cargo test`) check a "blinker" (period 2), a "block" (unchanged) and a "glider" (moves one cell diagonally every 4 generations), including across the torus boundary.

### 2. Building to Wasm and the first frame

Mark `Universe` with `#[wasm_bindgen]`, add a constructor and `render() -> String` with `◻`/`◼` characters. In `index.js` load the module, call `tick` and put the string into a `<pre>` via `requestAnimationFrame`.

Done when: the browser shows an animated glider.

### 3. No copying the grid

A string every frame means an allocation and copying 65,536 characters. Instead export `cells_ptr() -> *const u8`, and in JavaScript create `new Uint8Array(wasm.memory.buffer, ptr, width * height)` and draw on a `<canvas>`. Keep in mind: if Wasm memory grows, the old `buffer` becomes invalid, and the view has to be created again.

Done when: in the browser profiler (the Performance tab) each frame has one `tick` call and a drawing loop, with no strings and no array copies.

### 4. Measure where the time goes

Add an FPS counter. Turn on the browser profiler and see which costs more: `tick` in Wasm or the `fillRect` drawing in JavaScript. Usually it's the drawing, and then speeding up the Rust side is pointless. Try drawing only the cells that changed, or drawing through `ImageData` with a single `putImageData` call.

Done when: the README has the `tick` time and the drawing time before and after the change, plus the browser and machine.

### 5. Controls

"Pause", "step", "clear" and "random" buttons and a click on a cell. Converting click coordinates into a row and column happens in JavaScript. Random fill happens on the Rust side with `js_sys::Math::random()`.

Done when: a click while paused toggles a cell, and "step" advances exactly one generation.

### 6. Module size

Look at the size of `pkg/*_bg.wasm`. In `Cargo.toml` set a `release` profile with `opt-level = "s"`, `lto = true`, `codegen-units = 1`, and, if it's installed, run `wasm-opt -Oz`. Check with `twiggy top` what takes the space.

Done when: the size before and after is written down, and you know the three largest functions in the module.

### 7. Extras

- The grid as a bit array: 8 cells per byte. Compare `tick` speed and memory size.
- Loading patterns in RLE format from LifeWiki.
- Drawing through WebGL or WebGPU (see the lesson ["Graphics with wgpu"](../../16-SPECIALIZATIONS/game-development/03-rendering-with-wgpu.en.md)).

## How to check the result

- `cargo test` on the host target passes; the automaton logic doesn't depend on `wasm_bindgen`.
- `wasm-pack test --headless --firefox` (or `--chrome`) runs at least one test in a browser.
- A glider sent across the boundary returns to its starting point after `4 × width` generations.
- The FPS counter on a 256 × 256 grid keeps up with the screen refresh rate on an ordinary laptop; if not, the profiler shows where the time goes, and the README explains it.

## Sources

- [Rust and WebAssembly book, the Conway's Game of Life tutorial](https://rustwasm.github.io/docs/book/game-of-life/introduction.html)
- [wasm-bindgen guide](https://rustwasm.github.io/docs/wasm-bindgen/)
- [wasm-pack documentation](https://rustwasm.github.io/docs/wasm-pack/)
- [MDN: WebAssembly.Memory](https://developer.mozilla.org/en-US/docs/WebAssembly/JavaScript_interface/Memory)
