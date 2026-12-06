---
id: no-std
type: lesson
title: "Программы без std"
level: advanced
status: review
prerequisites: [memory-layout, unsafe-superpowers, cross-compilation, binary-size]
edition: 2024
---

# Программы без std

Атрибут `#![no_std]` отключает стандартную библиотеку. Остаётся `core`: типы, трейты, итераторы, `Option`, `Result`, срезы, форматирование. Пропадает всё, что требует операционной системы: файлы, потоки, сеть, время, а без аллокатора ещё и `Vec`, `String`, `Box`. Так пишут прошивки микроконтроллеров, загрузчики, ядра ОС и библиотеки, которые должны работать везде.

## Что вы узнаете

- Различать `core`, `alloc` и `std`.
- Собирать минимальную программу для микроконтроллера.
- Писать код без кучи и проверять его на компьютере.
- Делать библиотеку, которая работает и с `std`, и без неё.

## Три уровня библиотеки

| Крейт | Что даёт | Что требует |
|---|---|---|
| `core` | Примитивные типы, трейты, итераторы, `Option`, `Result`, `fmt`, атомики | Ничего |
| `alloc` | `Vec`, `String`, `Box`, `Rc`, `Arc`, `BTreeMap` | Глобальный аллокатор |
| `std` | Файлы, потоки, сеть, время, `HashMap`, `println!` | Операционная система |

`std` реэкспортирует `core` и `alloc`, поэтому `std::option::Option` и `core::option::Option` — один и тот же тип. Код, который использует только `core::`, работает и в обычной программе.

## Минимальная прошивка

Для микроконтроллера на ядре Cortex-M программа выглядит так:

<!-- editorial: ignore-reason собирается только для целевой платформы thumbv7em-none-eabihf с крейтами cortex-m-rt и panic-halt и файлом memory.x, описывающим память конкретного чипа -->

```rust,ignore
#![no_std]
#![no_main]

use cortex_m_rt::entry;
use panic_halt as _; // обработчик паники: остановиться в бесконечном цикле

#[entry]
fn main() -> ! {
    let mut counter: u32 = 0;
    loop {
        counter = counter.wrapping_add(1);
        cortex_m::asm::nop();
    }
}
```

Здесь три отличия от обычной программы:

- `#![no_main]`: нет среды выполнения, которая вызвала бы `main`. Точку входа задаёт макрос `#[entry]` из `cortex-m-rt`, а тот размещает таблицу векторов прерываний по адресу, с которого процессор начинает работу.
- `main` возвращает `!`. Возвращаться некуда: операционной системы нет, и прошивка работает, пока есть питание.
- Обработчик паники обязателен. Без `std` никто не печатает сообщение и не завершает процесс. Функцию с атрибутом `#[panic_handler]` пишете вы или подключаете крейт вроде `panic-halt` (остановиться) или `panic-probe` (передать сообщение отладчику).

Сборка и прошивка:

```text
rustup target add thumbv7em-none-eabihf
cargo build --release --target thumbv7em-none-eabihf
probe-rs run --chip STM32F411CEUx target/thumbv7em-none-eabihf/release/firmware
```

Цель и команду запуска удобно записать в `.cargo/config.toml`, чтобы работали обычные `cargo build` и `cargo run`:

```toml
[build]
target = "thumbv7em-none-eabihf"

[target.thumbv7em-none-eabihf]
runner = "probe-rs run --chip STM32F411CEUx"
```

## Код без кучи

Без аллокатора коллекции имеют фиксированный размер, известный при компиляции. Константные обобщения подходят для этого идеально. Вот кольцевой буфер для отсчётов датчика, который использует только `core`:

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

    /// Возвращает значение обратно, если буфер полон.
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

// Буфер можно положить в static: размер известен заранее.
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

Логику прошивки, которая не трогает железо, выгодно писать так, чтобы она собиралась и на компьютере. Тогда её проверяют обычными `cargo test`, а на плату попадает уже отлаженный код. Готовые коллекции фиксированного размера есть в крейте `heapless`: `Vec<T, N>`, `String<N>`, очереди.

`static mut` здесь только для иллюстрации размещения. Обращение к нему требует `unsafe`, и в реальной прошивке такой буфер оборачивают в мьютекс критической секции или отдают во владение одной задаче (об этом урок про RTIC и Embassy).

## Если куча всё же нужна

Крейт `alloc` подключается явно, а аллокатор объявляется атрибутом `#[global_allocator]`:

<!-- editorial: ignore-reason собирается только для целевой платформы без std с крейтом embedded-alloc; код показывает подключение, а не программу целиком -->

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
    // SAFETY: вызывается один раз до первого выделения памяти.
    unsafe { HEAP.init(&raw mut HEAP_MEM as usize, HEAP_SIZE) }
}
```

На устройстве с десятками килобайт памяти куча опасна фрагментацией: через неделю работы выделение памяти может не найти свободного блока. Поэтому многие прошивки обходятся без неё вовсе.

## Библиотека для обоих миров

Библиотека может поддерживать `std` как необязательную возможность:

```toml
[features]
default = ["std"]
std = []
```

<!-- editorial: ignore-reason фрагмент lib.rs с атрибутом уровня крейта; проверка собирает блоки как исполняемые программы -->

```rust,ignore
#![cfg_attr(not(feature = "std"), no_std)]

#[cfg(feature = "std")]
impl std::error::Error for ParseError {}
```

Пользователь на микроконтроллере подключает её с `default-features = false`. Начиная с Rust 1.81 трейт `Error` есть и в `core` (`core::error::Error`), так что этот конкретный пример можно писать без условия. Для файлов, времени и потоков условие по-прежнему нужно.

## Типичные ошибки

Подключить зависимость, которая тянет `std`. Сборка для `thumbv7em-none-eabihf` упадёт с ошибкой «can't find crate for `std`». Проверяйте у зависимостей поддержку `no_std` и отключайте их возможности по умолчанию.

Писать `std::` по привычке в библиотеке, которая должна работать без `std`. Используйте `core::` и `alloc::`: в обычной сборке это те же самые типы.

Рассчитывать на `x.sqrt()` и `x.sin()`. В `core` таких методов у `f32` нет: в `no_std`-крейте вызов `sqrt` даёт ошибку E0599 (проверено на rustc 1.100), хотя `abs` работает. Эти функции берут из крейта `libm`.

Считать, что `#![no_std]` делает программу маленькой. Размер определяют форматирование, паники и обобщения. Об этом урок про размер исполняемого файла.

## Упражнения

1. Добавьте в `RingBuffer` метод `is_full` и итератор по элементам без удаления.
2. Соберите библиотеку из одного файла с `#![no_std]` для цели `thumbv7em-none-eabihf` командой `cargo build --target`. Какая ошибка появится, если добавить `println!`?
3. Сделайте `RingBuffer::push` перезаписывающим самое старое значение и напишите для него тест.

## Источники

- [The Embedded Rust Book](https://docs.rust-embedded.org/book/)
- [The Embedonomicon](https://docs.rust-embedded.org/embedonomicon/)
- [Документация core](https://doc.rust-lang.org/core/)
- [Документация alloc](https://doc.rust-lang.org/alloc/)
- [Справочник Rust: атрибут no_std](https://doc.rust-lang.org/reference/names/preludes.html#the-no_std-attribute)
