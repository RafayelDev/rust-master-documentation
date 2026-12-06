---
id: no-std
type: lesson
title: "Programs without std"
level: advanced
status: review
prerequisites: [memory-layout, unsafe-superpowers, cross-compilation, binary-size]
edition: 2024
source_hash: "9f4b17229a5c"
---

# Programs without std

The `#![no_std]` attribute turns off the standard library. What remains is `core`: types, traits, iterators, `Option`, `Result`, slices, formatting. Everything that needs an operating system goes away: files, threads, networking, time, and without an allocator also `Vec`, `String` and `Box`. This is how microcontroller firmware, bootloaders, OS kernels and libraries that must run everywhere are written.

## What you will learn

- Tell apart `core`, `alloc` and `std`.
- Build a minimal program for a microcontroller.
- Write heap-free code and test it on your computer.
- Make a library that works both with and without `std`.

## Three library levels

| Crate | What it provides | What it requires |
|---|---|---|
| `core` | Primitive types, traits, iterators, `Option`, `Result`, `fmt`, atomics | Nothing |
| `alloc` | `Vec`, `String`, `Box`, `Rc`, `Arc`, `BTreeMap` | A global allocator |
| `std` | Files, threads, networking, time, `HashMap`, `println!` | An operating system |

`std` re-exports `core` and `alloc`, so `std::option::Option` and `core::option::Option` are the same type. Code that uses only `core::` works in an ordinary program too.

## Minimal firmware

For a Cortex-M microcontroller a program looks like this:

<!-- editorial: ignore-reason builds only for the thumbv7em-none-eabihf target with the cortex-m-rt and panic-halt crates and a memory.x file describing the memory of a specific chip -->

```rust,ignore
#![no_std]
#![no_main]

use cortex_m_rt::entry;
use panic_halt as _; // panic handler: stop in an infinite loop

#[entry]
fn main() -> ! {
    let mut counter: u32 = 0;
    loop {
        counter = counter.wrapping_add(1);
        cortex_m::asm::nop();
    }
}
```

There are three differences from an ordinary program:

- `#![no_main]`: there's no runtime to call `main`. The entry point is set by the `#[entry]` macro from `cortex-m-rt`, which places the interrupt vector table at the address the processor starts from.
- `main` returns `!`. There's nowhere to return to: there's no operating system, and the firmware runs as long as there's power.
- A panic handler is mandatory. Without `std` nobody prints a message or ends the process. You write a function with the `#[panic_handler]` attribute or pull in a crate like `panic-halt` (stop) or `panic-probe` (send the message to the debugger).

Building and flashing:

```text
rustup target add thumbv7em-none-eabihf
cargo build --release --target thumbv7em-none-eabihf
probe-rs run --chip STM32F411CEUx target/thumbv7em-none-eabihf/release/firmware
```

It's convenient to put the target and the run command in `.cargo/config.toml` so plain `cargo build` and `cargo run` work:

```toml
[build]
target = "thumbv7em-none-eabihf"

[target.thumbv7em-none-eabihf]
runner = "probe-rs run --chip STM32F411CEUx"
```

## Heap-free code

Without an allocator, collections have a fixed size known at compile time. Const generics fit this perfectly. Here's a ring buffer for sensor samples that uses only `core`:

```rust
pub struct RingBuffer<T: Copy, const N: usize> {
    buf: [T; N],
    head: usize,
    len: usize,
}

impl<T: Copy, const N: usize> RingBuffer<T, N> {
    pub const fn new(fill: T) -> Self {
        Self { buf: [fill; N], head: 0, len: 0 }
    }

    /// Returns the value back if the buffer is full.
    pub fn push(&mut self, value: T) -> Result<(), T> {
        if self.len == N {
            return Err(value);
        }
        self.buf[(self.head + self.len) % N] = value;
        self.len += 1;
        Ok(())
    }

    pub fn pop(&mut self) -> Option<T> {
        if self.len == 0 {
            return None;
        }
        let value = self.buf[self.head];
        self.head = (self.head + 1) % N;
        self.len -= 1;
        Some(value)
    }
}

// The buffer can go in a static: its size is known in advance.
static mut _SAMPLES: RingBuffer<u16, 64> = RingBuffer::new(0);

fn main() {
    let mut rb: RingBuffer<u16, 4> = RingBuffer::new(0);
    for sample in [10, 20, 30, 40, 50] {
        if let Err(lost) = rb.push(sample) {
            println!("буфер полон, отброшено {lost}");
        }
    }
    while let Some(x) = rb.pop() {
        print!("{x} ");
    }
    println!();
    println!("размер: {} байт", size_of::<RingBuffer<u16, 4>>());
}
```

```output
буфер полон, отброшено 50
10 20 30 40 
размер: 24 байт
```

Firmware logic that doesn't touch hardware pays to write so that it also builds on your computer. Then you check it with ordinary `cargo test`, and already-debugged code ends up on the board. Ready-made fixed-size collections live in the `heapless` crate: `Vec<T, N>`, `String<N>`, queues.

`static mut` is here only to illustrate placement. Accessing it requires `unsafe`, and in real firmware such a buffer is wrapped in a critical-section mutex or placed under the ownership of a single task (the RTIC and Embassy lesson covers this).

## If you do need a heap

The `alloc` crate is pulled in explicitly, and the allocator is declared with the `#[global_allocator]` attribute:

<!-- editorial: ignore-reason builds only for a target without std with the embedded-alloc crate; the code shows the setup rather than a whole program -->

```rust,ignore
#![no_std]
extern crate alloc;

use alloc::vec::Vec;
use embedded_alloc::LlffHeap as Heap;

#[global_allocator]
static HEAP: Heap = Heap::empty();

fn init_heap() {
    use core::mem::MaybeUninit;
    const HEAP_SIZE: usize = 4096;
    static mut HEAP_MEM: [MaybeUninit<u8>; HEAP_SIZE] = [MaybeUninit::uninit(); HEAP_SIZE];
    // SAFETY: called once before the first allocation.
    unsafe { HEAP.init(&raw mut HEAP_MEM as usize, HEAP_SIZE) }
}
```

On a device with tens of kilobytes of memory, a heap is dangerous because of fragmentation: after a week of running, an allocation may fail to find a free block. That's why many firmwares do without one entirely.

## A library for both worlds

A library can support `std` as an optional feature:

```toml
[features]
default = ["std"]
std = []
```

<!-- editorial: ignore-reason a fragment of lib.rs with a crate-level attribute; the checker builds blocks as executable programs -->

```rust,ignore
#![cfg_attr(not(feature = "std"), no_std)]

#[cfg(feature = "std")]
impl std::error::Error for ParseError {}
```

A user on a microcontroller depends on it with `default-features = false`. Since Rust 1.81 the `Error` trait is also in `core` (`core::error::Error`), so this particular example can be written without the condition. For files, time and threads the condition is still needed.

## Common mistakes

Pulling in a dependency that brings in `std`. A build for `thumbv7em-none-eabihf` fails with "can't find crate for `std`". Check dependencies for `no_std` support and turn off their default features.

Writing `std::` out of habit in a library that must work without `std`. Use `core::` and `alloc::`: in a normal build they're the same types.

Counting on `x.sqrt()` and `x.sin()`. `f32` has no such methods in `core`: in a `no_std` crate calling `sqrt` gives error E0599 (checked on rustc 1.100), although `abs` works. These functions come from the `libm` crate.

Assuming `#![no_std]` makes a program small. Size is driven by formatting, panics and generics. The lesson on binary size covers this.

## Exercises

1. Add an `is_full` method to `RingBuffer` and an iterator over elements that doesn't remove them.
2. Build a single-file library with `#![no_std]` for the `thumbv7em-none-eabihf` target using `cargo build --target`. What error appears if you add `println!`?
3. Make `RingBuffer::push` overwrite the oldest value and write a test for it.

## Sources

- [The Embedded Rust Book](https://docs.rust-embedded.org/book/)
- [The Embedonomicon](https://docs.rust-embedded.org/embedonomicon/)
- [core documentation](https://doc.rust-lang.org/core/)
- [alloc documentation](https://doc.rust-lang.org/alloc/)
- [The Rust Reference: the no_std attribute](https://doc.rust-lang.org/reference/names/preludes.html#the-no_std-attribute)
