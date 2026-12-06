---
id: rtic-and-embassy
type: lesson
title: "RTIC и Embassy"
level: advanced
status: review
prerequisites: [embedded-hal, async-basics, interior-mutability]
edition: 2024
---

# RTIC и Embassy

Прошивка редко делает одно дело: она мигает светодиодом, опрашивает датчик, отвечает на нажатие кнопки и принимает данные по UART. Бесконечный цикл с проверками в `main` быстро превращается в клубок флагов. RTIC и Embassy — два фреймворка, которые дают прошивке задачи. Без операционной системы, без кучи, и с проверкой компилятором доступа к общим данным.

## Что вы узнаете

- Понимать, почему общие данные между прерыванием и основным кодом — главная трудность прошивки.
- Описывать задачи и общие ресурсы в RTIC.
- Писать асинхронные задачи на Embassy.
- Выбирать между ними.

## Проблема общих данных

Прерывание может случиться между любыми двумя командами основного кода. Если обработчик прерывания и `main` меняют одну переменную, получается гонка данных, как между потоками. Без фреймворка её закрывают критической секцией: отключить прерывания, поменять данные, включить обратно. Крейт `critical-section` и тип `Mutex<RefCell<T>>` из `cortex-m` делают это безопасно, но громоздко, и каждая такая секция задерживает все прерывания, даже не связанные с этими данными.

## RTIC: задачи на аппаратных приоритетах

RTIC (Real-Time Interrupt-driven Concurrency) использует контроллер прерываний процессора как планировщик. Каждая задача имеет приоритет. Задача с более высоким приоритетом вытесняет задачу с более низким, и это делает аппаратура, без программного переключения контекста. Ресурсы, общие для задач, объявляются явно, и макрос при компиляции вычисляет, где нужна блокировка:

<!-- editorial: ignore-reason собирается только для целевой платформы Cortex-M с крейтами rtic 2, rtic-monotonics и HAL конкретного чипа; создание светодиода зависит от платы -->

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
        let led = make_led(cx.device); // настройка вывода через HAL
        blink::spawn().ok();
        (Shared { presses: 0 }, Local { led })
    }

    // Программная задача: асинхронная, приоритет 1.
    #[task(local = [led], shared = [presses], priority = 1)]
    async fn blink(mut cx: blink::Context) {
        loop {
            cx.local.led.toggle();
            let n = cx.shared.presses.lock(|p| *p);
            Mono::delay((500 + n * 100).millis()).await;
        }
    }

    // Аппаратная задача: обработчик прерывания EXTI0, приоритет 2.
    #[task(binds = EXTI0, shared = [presses], priority = 2)]
    fn button(mut cx: button::Context) {
        cx.shared.presses.lock(|p| *p += 1);
    }
}
```

`led` — локальный ресурс: им владеет только `blink`, и доступ к нему не требует блокировки. `presses` — общий. В `blink` доступ идёт через `lock`, потому что её может вытеснить `button`. В `button` `lock` тоже нужен по синтаксису, но так как у неё наивысший приоритет среди пользователей ресурса, макрос сводит его к прямому доступу. Блокировка RTIC не отключает все прерывания, а поднимает порог приоритета ровно до нужного уровня (Stack Resource Policy). Взаимоблокировка при этом невозможна по построению.

## Embassy: async без операционной системы

Embassy идёт от асинхронного Rust. Задачи — это `async fn`, исполнитель крутит их в одном стеке, а прерывания периферии будят те задачи, которые ждут. Когда ждать нечего, процессор засыпает. Embassy — это также набор HAL (`embassy-stm32`, `embassy-rp`, `embassy-nrf`), таймеры, USB, сеть и Bluetooth со своими асинхронными API:

<!-- editorial: ignore-reason собирается только для RP2040 с крейтами embassy-executor 0.7, embassy-rp, embassy-time, defmt и panic-probe; в более новых версиях embassy-executor изменился способ запуска задач -->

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
        button.wait_for_falling_edge().await; // процессор спит до нажатия
        defmt::info!("нажата кнопка");
    }
}
```

Выделение памяти для задач статическое: макрос `#[embassy_executor::task]` создаёт для каждой задачи место фиксированного размера, поэтому куча не нужна. Общие данные между задачами передают через `embassy_sync`: `Channel`, `Signal`, `Mutex`. Это асинхронные аналоги каналов и мьютексов из главы о многопоточности.

## Что выбрать

| | RTIC | Embassy |
|---|---|---|
| Модель | Задачи на приоритетах прерываний | Асинхронные задачи на исполнителе |
| Вытеснение | Есть, аппаратное | Нет внутри исполнителя; несколько исполнителей с разными приоритетами |
| Общие данные | Ресурсы с вычисленными при компиляции блокировками | `embassy_sync`: каналы, сигналы, мьютексы |
| HAL | Любой, реализующий `embedded-hal` | Свои асинхронные HAL плюс любые `embedded-hal-async` |
| Сильная сторона | Жёсткое реальное время, анализ времени отклика | Сеть, USB, Bluetooth, много ожидающих задач |

Если важна гарантированная задержка реакции на прерывание, берут RTIC. Если прошивка в основном ждёт событий — пакетов, нажатий, таймеров — Embassy даёт более простой код. RTIC 2 тоже поддерживает `async`-задачи, а Embassy позволяет запустить несколько исполнителей с разными приоритетами прерываний, так что границы между ними размываются.

## Типичные ошибки

Делать долгую работу в задаче с высоким приоритетом (RTIC) или в задаче без `await` (Embassy). В первом случае задерживаются все задачи с меньшим приоритетом, во втором — вообще все задачи этого исполнителя, потому что исполнитель кооперативный.

Блокирующее ожидание в асинхронной задаче: цикл опроса флага или блокирующий `delay`. Используйте `Timer::after(...).await` и асинхронные методы HAL.

Держать `lock` в RTIC дольше, чем нужно для чтения или записи. Пока ресурс заблокирован, задачи, которые его используют, не могут вытеснить текущую.

## Упражнения

1. В примере RTIC сделайте счётчик нажатий кнопки общим ресурсом и мигайте светодиодом столько раз, сколько было нажатий.
2. В примере Embassy передайте событие нажатия из `main` в задачу `blink` через `embassy_sync::signal::Signal` и меняйте по нему частоту мигания.
3. Прочитайте в книге RTIC раздел о Stack Resource Policy и объясните, почему в RTIC невозможна взаимоблокировка.

## Источники

- [The RTIC Book](https://rtic.rs/)
- [Embassy Book](https://embassy.dev/book/)
- [Документация крейта embassy-executor](https://docs.rs/embassy-executor)
- [Документация крейта critical-section](https://docs.rs/critical-section)
- [The Embedded Rust Book: concurrency](https://docs.rust-embedded.org/book/concurrency/)
