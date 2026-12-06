---
id: project-embedded-blink
type: project
title: "Project: blinking an LED on a microcontroller"
level: advanced
status: review
prerequisites: [no-std, embedded-hal, rtic-and-embassy, cross-compilation, panic]
edition: 2024
source_hash: "0a40e1183162"
---

# Project: blinking an LED on a microcontroller

You'll make an LED blink on a Raspberry Pi Pico (RP2040) with a Rust program and no operating system. Then the blinker becomes a small but real firmware: a button changes the mode, the rate comes from a timer rather than a busy loop, and the state goes out over a debug channel. The "Hello, world" of embedded systems looks simple, but memory layout, the bootloader, the panic handler, interrupts and debugging all meet in it.

## What you will build

A firmware for the Pico (a Pico W or any RP2040 board will do; on a different board you'll have to change the HAL and the pin numbers):

- the LED blinks with a period of 1 s;
- pressing a button on pin GP15 cycles through modes: 1 Hz → 4 Hz → "heartbeat" (two short flashes and a pause) → 1 Hz;
- every switch writes a line to the debug channel through `defmt`;
- a panic turns the LED on permanently and writes a message to the debug channel.

```text
$ cargo run --release
      Erasing ✔ 100% [####################] 12.00 KiB @  48.12 KiB/s
  Programming ✔ 100% [####################] 12.00 KiB @  31.85 KiB/s
INFO  blink started, mode = Slow
INFO  button pressed, mode = Fast
INFO  button pressed, mode = Heartbeat
```

The `probe-rs` output above shows the format; your size and speed will differ.

## Requirements

Lessons: ["Programs without std"](../../16-SPECIALIZATIONS/embedded/01-no-std.en.md), ["embedded-hal and drivers"](../../16-SPECIALIZATIONS/embedded/02-embedded-hal.en.md), ["RTIC and Embassy"](../../16-SPECIALIZATIONS/embedded/03-rtic-and-embassy.en.md), ["Cross-compilation"](../../12-CARGO-AND-ECOSYSTEM/10-cross-compilation.en.md), ["Panics and when they are acceptable"](../../06-ERROR-HANDLING/01-panic.en.md), ["State machines with types"](../../15-SOFTWARE-ARCHITECTURE/05-state-machines.en.md).

Hardware: a Raspberry Pi Pico, the on-board LED (GP25 on a Pico without W) or an external LED with a 330 Ω resistor, a button between GP15 and ground. Flashing and debugging need an SWD debugger (a second Pico with the `debugprobe` firmware, or a Raspberry Pi Debug Probe). Without a debugger you can flash over UF2 with `elf2uf2-rs`, but then there's no `defmt` output and no step debugging.

Tools: the `thumbv6m-none-eabi` target, `probe-rs` (`cargo install probe-rs-tools`), `flip-link`.

Crates: `embassy-rp`, `embassy-executor`, `embassy-time`, `embassy-sync`, `defmt`, `defmt-rtt`, `panic-probe`. A variant without Embassy: `rp2040-hal` (or `rp-pico`), `cortex-m-rt`, a timer with an interrupt, or RTIC.

## Milestones

### 1. Project template and first firmware

Start from the `blinky` example in the Embassy repository (`examples/rp`) or from the `rp2040-project-template`. Work out what `memory.x`, `.cargo/config.toml` (the target, `runner = "probe-rs run --chip RP2040"`) and the `#![no_std]` and `#![no_main]` attributes do.

Done when: `cargo run --release` flashes the board, the LED blinks, and you can explain in your own words how the processor learns the address of your program's first instruction.

### 2. A timer instead of a busy loop

If the example makes its delay with a loop, replace it with `embassy_time::Timer::after_millis(...)`. Between ticks the processor sleeps (`wfe`) rather than spinning.

Done when: the blink period doesn't depend on the CPU clock or the optimization level (check a build without `--release`).

### 3. The button and debouncing

GP15 as an input with a pull-up, `wait_for_falling_edge().await`. A mechanical button produces a burst of pulses over a few milliseconds; ignore presses for 30–50 ms after the first one.

Done when: one press changes the mode by exactly one step, and a hundred presses in a row by exactly a hundred.

### 4. Two tasks and shared state

The blink task and the button task run at the same time. The mode is passed through `embassy_sync::signal::Signal` or a `Channel`, not through a `static mut`. Modes are an enum, and the transition is a `next()` method.

Done when: changing the mode during the long "heartbeat" pause takes effect right away, not after the pause ends. Hint: `select` between the timer and the signal.

### 5. Panics and debugging

The `panic-probe` panic handler prints a message through `defmt`. Write your own: turn the LED on and enter an infinite loop, so a panic is visible even without a debugger. Trigger a panic on purpose (say, on a long button press) and check both channels.

Done when: a long press gives a permanently lit LED and a panic message with a line number in the `probe-rs` output.

### 6. Size and memory

`cargo size --release -- -A` (from `cargo-binutils`) shows the section sizes. `flip-link` rearranges the stack so that its overflow causes a hardware exception instead of silently corrupting static data.

Done when: the README has the sizes of `.text`, `.data` and `.bss`, and you've checked that recursion without an exit leads to a HardFault exception rather than strange behavior.

### 7. Extras

- PWM: a smooth "breathing" LED with `embassy_rp::pwm`.
- The same firmware on RTIC and a comparison of the code.
- Low-power sleep between events and measuring the current with a multimeter.

## How to check the result

- The three modes cycle with the button, without skips or double triggers.
- The `defmt` output shows every switch and the panic message.
- The mode logic (`Mode::next`, the flash schedule) lives in a module with no hardware dependencies and is covered by tests that run on the host with `cargo test --target <your host target>` or in a separate workspace crate.
- `cargo clippy --release -- -D warnings` for the `thumbv6m-none-eabi` target is clean.

## Sources

- [The Embedded Rust Book](https://docs.rust-embedded.org/book/)
- [Embassy book](https://embassy.dev/book/)
- [Embassy examples for RP2040](https://github.com/embassy-rs/embassy/tree/main/examples/rp)
- [probe-rs documentation](https://probe.rs/docs/)
- [defmt documentation](https://defmt.ferrous-systems.com/)
