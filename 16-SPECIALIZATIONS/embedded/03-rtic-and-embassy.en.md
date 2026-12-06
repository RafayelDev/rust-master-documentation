---
id: rtic-and-embassy
type: lesson
title: "RTIC and Embassy"
level: advanced
status: review
prerequisites: [embedded-hal, async-basics, interior-mutability]
edition: 2024
source_hash: "6987107c657f"
---

# RTIC and Embassy

Firmware rarely does one thing: it blinks an LED, polls a sensor, reacts to a button press and receives data over UART. An endless loop with checks in `main` quickly turns into a tangle of flags. RTIC and Embassy are two frameworks that give firmware tasks. No operating system, no heap, and compiler-checked access to shared data.

## What you will learn

- Understand why data shared between an interrupt and the main code is the core difficulty of firmware.
- Describe tasks and shared resources in RTIC.
- Write asynchronous tasks with Embassy.
- Choose between them.

## The shared data problem

An interrupt can fire between any two machine operations of the main code. If an interrupt handler and `main` modify the same variable, you get a data race, just as between threads. Without a framework you close it with a critical section: disable interrupts, change the data, enable them again. The `critical-section` crate and the `Mutex<RefCell<T>>` type from `cortex-m` do this safely but verbosely, and every such section delays all interrupts, even those unrelated to that data.

## RTIC: tasks on hardware priorities

RTIC (Real-Time Interrupt-driven Concurrency) uses the processor's interrupt controller as the scheduler. Each task has a priority. A higher-priority task preempts a lower-priority one, and the hardware does it, with no software context switch. Resources shared between tasks are declared explicitly, and the macro computes at compile time where a lock is needed:

<!-- editorial: ignore-reason builds only for a Cortex-M target with the rtic 2, rtic-monotonics crates and a specific chip's HAL; creating the LED depends on the board -->

```rust,ignore
#![no_std]
#![no_main]

use panic_probe as _;

#[rtic::app(device = stm32f4xx_hal::pac, dispatchers = [USART1])]
mod app {
    use rtic_monotonics::systick::prelude::*;
    systick_monotonic!(Mono, 1000);

    #[shared]
    struct Shared {
        presses: u32,
    }

    #[local]
    struct Local {
        led: Led,
    }

    #[init]
    fn init(cx: init::Context) -> (Shared, Local) {
        Mono::start(cx.core.SYST, 16_000_000);
        let led = make_led(cx.device); // pin setup through the HAL
        blink::spawn().ok();
        (Shared { presses: 0 }, Local { led })
    }

    // A software task: asynchronous, priority 1.
    #[task(local = [led], shared = [presses], priority = 1)]
    async fn blink(mut cx: blink::Context) {
        loop {
            cx.local.led.toggle();
            let n = cx.shared.presses.lock(|p| *p);
            Mono::delay((500 + n * 100).millis()).await;
        }
    }

    // A hardware task: the EXTI0 interrupt handler, priority 2.
    #[task(binds = EXTI0, shared = [presses], priority = 2)]
    fn button(mut cx: button::Context) {
        cx.shared.presses.lock(|p| *p += 1);
    }
}
```

`led` is a local resource: only `blink` owns it, and accessing it needs no lock. `presses` is shared. In `blink` access goes through `lock` because `button` can preempt it. In `button` `lock` is required by the syntax too, but since it has the highest priority among the resource's users, the macro reduces it to direct access. An RTIC lock doesn't disable all interrupts; it raises the priority threshold to exactly the needed level (the Stack Resource Policy). Deadlock is impossible by construction.

## Embassy: async without an operating system

Embassy comes from asynchronous Rust. Tasks are `async fn`s, the executor runs them on a single stack, and peripheral interrupts wake the tasks waiting on them. When there's nothing to wait for, the processor sleeps. Embassy is also a set of HALs (`embassy-stm32`, `embassy-rp`, `embassy-nrf`), timers, USB, networking and Bluetooth with their own asynchronous APIs:

<!-- editorial: ignore-reason builds only for the RP2040 with the embassy-executor 0.7, embassy-rp, embassy-time, defmt and panic-probe crates; newer embassy-executor versions changed how tasks are spawned -->

```rust,ignore
#![no_std]
#![no_main]

use embassy_executor::Spawner;
use embassy_rp::gpio::{Input, Level, Output, Pull};
use embassy_time::Timer;
use {defmt_rtt as _, panic_probe as _};

#[embassy_executor::task]
async fn blink(mut led: Output<'static>) {
    loop {
        led.toggle();
        Timer::after_millis(500).await;
    }
}

#[embassy_executor::main]
async fn main(spawner: Spawner) {
    let p = embassy_rp::init(Default::default());
    spawner.spawn(blink(Output::new(p.PIN_25, Level::Low))).unwrap();

    let mut button = Input::new(p.PIN_15, Pull::Up);
    loop {
        button.wait_for_falling_edge().await; // the processor sleeps until the press
        defmt::info!("нажата кнопка");
    }
}
```

Task memory is allocated statically: the `#[embassy_executor::task]` macro creates fixed-size storage for each task, so no heap is needed. Data shared between tasks goes through `embassy_sync`: `Channel`, `Signal`, `Mutex`. These are asynchronous counterparts of the channels and mutexes from the concurrency chapter.

## Which to choose

| | RTIC | Embassy |
|---|---|---|
| Model | Tasks on interrupt priorities | Asynchronous tasks on an executor |
| Preemption | Yes, in hardware | Not within an executor; several executors at different priorities |
| Shared data | Resources with locks computed at compile time | `embassy_sync`: channels, signals, mutexes |
| HAL | Any that implements `embedded-hal` | Its own async HALs plus any `embedded-hal-async` |
| Strength | Hard real time, response-time analysis | Networking, USB, Bluetooth, many waiting tasks |

If a guaranteed interrupt response latency matters, pick RTIC. If the firmware mostly waits for events (packets, presses, timers), Embassy gives simpler code. RTIC 2 supports `async` tasks too, and Embassy lets you run several executors at different interrupt priorities, so the lines between them blur.

## Common mistakes

Doing long work in a high-priority task (RTIC) or in a task without `await` (Embassy). In the first case all lower-priority tasks are delayed; in the second, every task on that executor, because the executor is cooperative.

Blocking waits in an async task: a flag-polling loop or a blocking `delay`. Use `Timer::after(...).await` and the HAL's async methods.

Holding a `lock` in RTIC longer than needed to read or write. While the resource is locked, tasks that use it can't preempt the current one.

## Exercises

1. In the RTIC example, make the button press counter a shared resource and blink the LED as many times as there were presses.
2. In the Embassy example, pass the press event from `main` to the `blink` task through `embassy_sync::signal::Signal` and change the blink rate on it.
3. Read the Stack Resource Policy section of the RTIC book and explain why deadlock is impossible in RTIC.

## Sources

- [The RTIC Book](https://rtic.rs/)
- [Embassy Book](https://embassy.dev/book/)
- [embassy-executor crate documentation](https://docs.rs/embassy-executor)
- [critical-section crate documentation](https://docs.rs/critical-section)
- [The Embedded Rust Book: concurrency](https://docs.rust-embedded.org/book/concurrency/)
