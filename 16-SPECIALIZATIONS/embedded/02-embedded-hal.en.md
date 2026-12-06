---
id: embedded-hal
type: lesson
title: "embedded-hal and drivers"
level: advanced
status: review
prerequisites: [no-std, traits, generics, traits-for-testability]
edition: 2024
source_hash: "f2bfadf6675c"
---

# embedded-hal and drivers

A temperature sensor connects to an STM32, an ESP32 and an RP2040 over the same I2C bus, but the peripheral registers of these chips differ. The `embedded-hal` crate solves this with traits: a chip's HAL implements `I2c`, `SpiDevice`, `OutputPin`, `DelayNs`, and a sensor driver is written once, generic over those traits. Version 1.0 came out in January 2024 and has been stable since.

## What you will learn

- Understand the layers: PAC, HAL, driver, application.
- Write a device driver generic over the `embedded-hal` traits.
- Test a driver on your computer without a board.
- Share one bus between several devices.

## Layers

| Layer | Example | What it does |
|---|---|---|
| PAC (peripheral access crate) | `stm32f4`, `rp2040-pac` | Generated from the vendor's SVD file: registers as types |
| HAL | `stm32f4xx-hal`, `rp2040-hal`, `esp-hal` | A convenient safe API on top of the PAC, implements the `embedded-hal` traits |
| Driver | `bme280`, `ssd1306` | Works with a specific device through traits, knows nothing about the chip |
| Application | your firmware | Connects the HAL and the drivers |

## A driver generic over the bus

The TMP102 sensor exposes temperature in register 0x00: 12 signed bits, 0.0625 °C per step. The driver needs only one bus operation: write the register number and read two bytes. In `embedded-hal` that's the `I2c::write_read` method. So the example compiles without dependencies, the trait is declared by hand here, with the same signature as in `embedded_hal::i2c::I2c`:

```rust
/// A simplified copy of embedded_hal::i2c::I2c: only the method the driver needs.
pub trait I2c {
    type Error: core::fmt::Debug;
    fn write_read(&mut self, address: u8, write: &[u8], read: &mut [u8]) -> Result<(), Self::Error>;
}

pub struct Tmp102<I> {
    i2c: I,
    address: u8,
}

impl<I: I2c> Tmp102<I> {
    pub fn new(i2c: I, address: u8) -> Self {
        Self { i2c, address }
    }

    /// Temperature in hundredths of a degree, without floating point.
    pub fn read_centi_celsius(&mut self) -> Result<i32, I::Error> {
        let mut buf = [0u8; 2];
        self.i2c.write_read(self.address, &[0x00], &mut buf)?;
        let raw = i16::from_be_bytes(buf) >> 4; // the shift preserves the sign
        Ok(raw as i32 * 625 / 100)
    }

    /// Give the bus back when the driver is no longer needed.
    pub fn release(self) -> I {
        self.i2c
    }
}

// A fake bus for checking on a computer.
struct MockI2c {
    responses: Vec<[u8; 2]>,
    log: Vec<(u8, Vec<u8>)>,
}

impl I2c for MockI2c {
    type Error = &'static str;
    fn write_read(&mut self, address: u8, write: &[u8], read: &mut [u8]) -> Result<(), Self::Error> {
        self.log.push((address, write.to_vec()));
        let bytes = self.responses.pop().ok_or("нет ответа от устройства")?;
        read.copy_from_slice(&bytes);
        Ok(())
    }
}

fn main() {
    let bus = MockI2c { responses: vec![[0xE7, 0x00], [0x19, 0x10]], log: Vec::new() };
    let mut sensor = Tmp102::new(bus, 0x48);
    for _ in 0..3 {
        match sensor.read_centi_celsius() {
            Ok(c) => println!("{}.{:02} °C", c / 100, (c % 100).abs()),
            Err(e) => println!("ошибка: {e}"),
        }
    }
    let bus = sensor.release();
    println!("запросов: {}, адрес {:#04x}, регистр {:?}", bus.log.len(), bus.log[0].0, bus.log[0].1);
}
```

```output
25.06 °C
-25.00 °C
ошибка: нет ответа от устройства
запросов: 3, адрес 0x48, регистр [0]
```

The bytes `0x19 0x10` give 401 steps of 0.0625 °C, which is 25.0625 °C; integer division drops the tail. For `0xE7 0x00` the arithmetic shift on `i16` kicks in: it preserves the sign bit, and the result is −400 steps, −25 °C.

The driver owns the bus (`i2c: I`), and the `release` method hands it back. This is a common technique in embedded drivers: ownership guarantees nobody else squeezes into a transaction.

For real tests there's the `embedded-hal-mock` crate. It checks both the responses and that the driver sent exactly the expected bytes.

## Connecting to a real chip

With the `embedded-hal` crate the driver looks the same; only the trait changes:

<!-- editorial: ignore-reason needs the embedded-hal 1.0 crate and a specific chip's HAL; creating the bus depends on the board and is shown as a comment -->

```rust,ignore
use embedded_hal::i2c::I2c;

impl<I: I2c> Tmp102<I> {
    // ...the same code, I::Error now implements embedded_hal::i2c::Error
}

// In the application: the chip HAL creates an object implementing I2c.
// let i2c = /* for example, esp_hal::i2c::master::I2c::new(...) */;
let mut sensor = Tmp102::new(i2c, 0x48);
let t = sensor.read_centi_celsius().unwrap();
```

Bus errors in `embedded-hal` 1.0 implement the `embedded_hal::i2c::Error` trait. Its `kind()` method returns an `ErrorKind` (for example, `NoAcknowledge`), so a driver can tell "the device didn't respond" from "the bus is busy" without knowing the specific HAL's error type.

## One bus, several devices

Usually several devices hang off one I2C or SPI bus, while a driver wants to own the bus. The `embedded-hal-bus` crate provides wrappers that share a bus: `RefCellDevice` for single-threaded code, `CriticalSectionDevice` for code with interrupts. For SPI, `embedded-hal` 1.0 has two traits: `SpiBus` is the whole bus, `SpiDevice` is the bus plus its own chip-select (CS) pin. Drivers are written against `SpiDevice`, and then the wrapper takes care of CS and sharing the bus.

For asynchronous code (Embassy) there's `embedded-hal-async` with the same traits, but the methods are `async fn`.

## Common mistakes

Writing a driver against a specific HAL, for example taking `stm32f4xx_hal::i2c::I2c`. Such a driver can't be moved to another chip or tested on a computer. Take a generic `I: I2c`.

Using floating-point numbers in a driver without need. On a microcontroller without an FPU that's software emulation and extra kilobytes of code. Integers in fixed units (hundredths of a degree, milliamps) are usually enough.

Mixing up the `embedded-hal` 0.2 and 1.0 traits. These versions are incompatible, and a driver for one doesn't fit a HAL for the other. Check the version in `Cargo.toml` for both the HAL and the driver.

## Exercises

1. Add a `set_one_shot` method to the driver that writes the configuration register, and extend the fake bus with a `write` method.
2. Write a test that checks the driver returns a bus error rather than panicking.
3. Find a driver on docs.rs for a sensor you know and see which `embedded-hal` traits it requires.

## Sources

- [embedded-hal crate documentation](https://docs.rs/embedded-hal)
- [embedded-hal 1.0: migration guide](https://github.com/rust-embedded/embedded-hal/blob/master/docs/migrating-from-0.2-to-1.0.md)
- [embedded-hal-bus crate documentation](https://docs.rs/embedded-hal-bus)
- [The Embedded Rust Book: portability](https://docs.rust-embedded.org/book/portability/)
- [Awesome Embedded Rust: drivers](https://github.com/rust-embedded/awesome-embedded-rust#driver-crates)
