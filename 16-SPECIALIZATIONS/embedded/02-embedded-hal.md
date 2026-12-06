---
id: embedded-hal
type: lesson
title: "embedded-hal и драйверы"
level: advanced
status: review
prerequisites: [no-std, traits, generics, traits-for-testability]
edition: 2024
---

# embedded-hal и драйверы

Датчик температуры подключается к STM32, ESP32 и RP2040 по одной и той же шине I2C, но регистры периферии у этих чипов разные. Крейт `embedded-hal` решает это трейтами: HAL конкретного чипа реализует `I2c`, `SpiDevice`, `OutputPin`, `DelayNs`, а драйвер датчика пишется один раз, обобщённо по этим трейтам. Версия 1.0 вышла в январе 2024 года и с тех пор стабильна.

## Что вы узнаете

- Понимать слои: PAC, HAL, драйвер, приложение.
- Писать драйвер устройства, обобщённый по трейтам `embedded-hal`.
- Тестировать драйвер на компьютере без платы.
- Делить одну шину между несколькими устройствами.

## Слои

| Слой | Пример | Что делает |
|---|---|---|
| PAC (peripheral access crate) | `stm32f4`, `rp2040-pac` | Генерируется из SVD-файла производителя: регистры как типы |
| HAL | `stm32f4xx-hal`, `rp2040-hal`, `esp-hal` | Удобный безопасный API поверх PAC, реализует трейты `embedded-hal` |
| Драйвер | `bme280`, `ssd1306` | Работает с конкретным устройством через трейты, не знает про чип |
| Приложение | ваша прошивка | Связывает HAL и драйверы |

## Драйвер, обобщённый по шине

Датчик TMP102 отдаёт температуру в регистре 0x00: 12 бит со знаком, шаг 0,0625 °C. Драйверу нужна только одна операция шины: записать номер регистра и прочитать два байта. В `embedded-hal` это метод `I2c::write_read`. Чтобы пример компилировался без зависимостей, трейт здесь объявлен вручную, с той же сигнатурой, что в `embedded_hal::i2c::I2c`:

```rust
/// Упрощённая копия embedded_hal::i2c::I2c: только метод, нужный драйверу.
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

    /// Температура в сотых долях градуса, без чисел с плавающей точкой.
    pub fn read_centi_celsius(&mut self) -> Result<i32, I::Error> {
        let mut buf = [0u8; 2];
        self.i2c.write_read(self.address, &[0x00], &mut buf)?;
        let raw = i16::from_be_bytes(buf) >> 4; // сдвиг сохраняет знак
        Ok(raw as i32 * 625 / 100)
    }

    /// Вернуть шину, когда драйвер больше не нужен.
    pub fn release(self) -> I {
        self.i2c
    }
}

// Поддельная шина для проверки на компьютере.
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

Байты `0x19 0x10` дают 401 шаг по 0,0625 °C, то есть 25,0625 °C; целочисленное деление отбрасывает хвост. Для `0xE7 0x00` срабатывает арифметический сдвиг `i16`: он сохраняет знаковый бит, и получается −400 шагов, −25 °C.

Драйвер владеет шиной (`i2c: I`), а метод `release` возвращает её обратно. Это обычный приём в embedded-драйверах: владение гарантирует, что никто другой не вклинится в транзакцию.

Для настоящих тестов есть крейт `embedded-hal-mock`. Он проверяет и ответы, и то, что драйвер отправил ровно ожидаемые байты.

## Подключение к настоящему чипу

С крейтом `embedded-hal` драйвер выглядит так же, меняется только трейт:

<!-- editorial: ignore-reason нужны крейт embedded-hal 1.0 и HAL конкретного чипа; создание шины зависит от платы и показано комментарием -->

```rust,ignore
use embedded_hal::i2c::I2c;

impl<I: I2c> Tmp102<I> {
    // ...тот же код, I::Error теперь реализует embedded_hal::i2c::Error
}

// В приложении: HAL чипа создаёт объект, реализующий I2c.
// let i2c = /* например, esp_hal::i2c::master::I2c::new(...) */;
let mut sensor = Tmp102::new(i2c, 0x48);
let t = sensor.read_centi_celsius().unwrap();
```

Ошибки шины в `embedded-hal` 1.0 реализуют трейт `embedded_hal::i2c::Error`. Его метод `kind()` возвращает `ErrorKind` (например, `NoAcknowledge`), так что драйвер может отличить «устройство не ответило» от «шина занята», не зная типа ошибки конкретного HAL.

## Одна шина, несколько устройств

На одной шине I2C или SPI обычно висит несколько устройств, а драйвер хочет владеть шиной. Крейт `embedded-hal-bus` даёт обёртки, которые делят шину: `RefCellDevice` для однопоточного кода, `CriticalSectionDevice` для кода с прерываниями. Для SPI в `embedded-hal` 1.0 есть два трейта: `SpiBus` — шина целиком, `SpiDevice` — шина плюс свой вывод выбора устройства (CS). Драйверы пишут против `SpiDevice`, и тогда управление CS и разделение шины берёт на себя обёртка.

Для асинхронного кода (Embassy) существует `embedded-hal-async` с теми же трейтами, но методы там `async fn`.

## Типичные ошибки

Писать драйвер против конкретного HAL, например принимать `stm32f4xx_hal::i2c::I2c`. Такой драйвер не перенести на другой чип и не протестировать на компьютере. Принимайте обобщённый `I: I2c`.

Использовать числа с плавающей точкой в драйвере без необходимости. На микроконтроллере без FPU это программная эмуляция и лишние килобайты кода. Целые числа в фиксированных единицах (сотые градуса, миллиамперы) обычно достаточны.

Путать трейты `embedded-hal` 0.2 и 1.0. Это несовместимые версии, и драйвер для одной не подходит к HAL другой. Проверяйте версию в `Cargo.toml` у HAL и драйвера.

## Упражнения

1. Добавьте в драйвер метод `set_one_shot`, который записывает регистр конфигурации, и расширьте поддельную шину методом `write`.
2. Напишите тест, который проверяет, что при ошибке шины драйвер возвращает её, а не панику.
3. Найдите на docs.rs драйвер для знакомого вам датчика и посмотрите, какие трейты `embedded-hal` он требует.

## Источники

- [Документация крейта embedded-hal](https://docs.rs/embedded-hal)
- [embedded-hal 1.0: migration guide](https://github.com/rust-embedded/embedded-hal/blob/master/docs/migrating-from-0.2-to-1.0.md)
- [Документация крейта embedded-hal-bus](https://docs.rs/embedded-hal-bus)
- [The Embedded Rust Book: portability](https://docs.rust-embedded.org/book/portability/)
- [Awesome Embedded Rust: drivers](https://github.com/rust-embedded/awesome-embedded-rust#driver-crates)
