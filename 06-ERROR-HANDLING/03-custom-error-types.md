---
id: custom-error-types
type: lesson
title: "Собственные типы ошибок"
level: intermediate
status: review
prerequisites: [result-and-question-mark, enums]
edition: 2024
---

# Собственные типы ошибок

`Result<Config, String>` работает, пока ошибку нужно только показать человеку. Как только вызывающему коду нужно решить, что делать — повторить запрос, взять значение по умолчанию, вернуть пользователю 404 или 500, — строки не хватает. Нужен тип, по которому можно сделать `match`.

## Что вы узнаете

- Описать ошибки модуля перечислением с данными.
- Реализовать для него `Display` и `std::error::Error`.
- Обрабатывать разные виды ошибок по-разному в вызывающем коде.

## Перечисление ошибок

```rust
use std::fmt;

#[derive(Debug, PartialEq)]
enum ConfigError {
    Missing(&'static str),
    InvalidPort { value: String },
    OutOfRange { field: &'static str, min: u32, max: u32, got: u32 },
}

impl fmt::Display for ConfigError {
    fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        match self {
            ConfigError::Missing(key) => write!(f, "не задан параметр {key}"),
            ConfigError::InvalidPort { value } => write!(f, "некорректный порт: {value:?}"),
            ConfigError::OutOfRange { field, min, max, got } => {
                write!(f, "{field} = {got}, допустимо {min}..={max}")
            }
        }
    }
}

impl std::error::Error for ConfigError {}

struct Config {
    port: u16,
    workers: u32,
}

fn parse(port: Option<&str>, workers: u32) -> Result<Config, ConfigError> {
    let raw = port.ok_or(ConfigError::Missing("port"))?;
    let port = raw
        .parse::<u16>()
        .map_err(|_| ConfigError::InvalidPort { value: raw.to_string() })?;
    if !(1..=64).contains(&workers) {
        return Err(ConfigError::OutOfRange { field: "workers", min: 1, max: 64, got: workers });
    }
    Ok(Config { port, workers })
}

for (p, w) in [(Some("8080"), 4), (None, 4), (Some("http"), 4), (Some("80"), 100)] {
    match parse(p, w) {
        Ok(c) => println!("ok: {}:{}", c.port, c.workers),
        Err(e) => println!("ошибка: {e}"),
    }
}
```

```output
ok: 8080:4
ошибка: не задан параметр port
ошибка: некорректный порт: "http"
ошибка: workers = 100, допустимо 1..=64
```

Каждый вариант несёт данные, нужные для понимания ошибки. `Display` формирует сообщение для человека, `Debug` (через `derive`) — для отладки. Пустая реализация `std::error::Error` делает тип совместимым с остальной экосистемой: его можно положить в `Box<dyn Error>` и обернуть в другие ошибки.

## Обработка по видам

Вызывающий код решает, что делать с каждым видом ошибки:

```rust
#[derive(Debug)]
enum FetchError {
    NotFound,
    Timeout { after_ms: u64 },
    Server(u16),
}

fn fetch(path: &str) -> Result<String, FetchError> {
    match path {
        "/ok" => Ok("данные".into()),
        "/slow" => Err(FetchError::Timeout { after_ms: 3000 }),
        "/broken" => Err(FetchError::Server(503)),
        _ => Err(FetchError::NotFound),
    }
}

fn fetch_or_default(path: &str) -> Result<String, FetchError> {
    match fetch(path) {
        Err(FetchError::NotFound) => Ok(String::new()),
        Err(FetchError::Timeout { .. }) => fetch(path),
        other => other,
    }
}

println!("{:?}", fetch_or_default("/missing"));
println!("{:?}", fetch_or_default("/broken"));
```

```output
Ok("")
Err(Server(503))
```

Отсутствующий ресурс превращается в пустое значение, тайм-аут — в повторную попытку, остальные ошибки передаются выше. Со строковой ошибкой такой код пришлось бы писать через сравнение текста сообщений.

## Структура или перечисление

Перечисление подходит, когда вызывающему коду нужно различать виды ошибок. Если вид ошибки не важен, а нужны подробности для сообщения, хватит структуры: `struct ParseError { line: usize, message: String }`. Стандартная библиотека использует смешанный подход: `std::io::Error` — структура с методом `kind()`, который возвращает перечисление `ErrorKind`. Так набор видов можно расширять, не ломая код пользователей.

## Типичные ошибки

Забыть `Display` и пытаться реализовать `Error`. Трейт `Error` требует `Debug` и `Display`, и компилятор выдаст E0277.

Делать один вариант `Other(String)` на все случаи. Через полгода половина ошибок окажется в нём, и тип снова станет строкой. Добавляйте варианты для случаев, которые вызывающий код обрабатывает по-разному.

Добавлять в сообщение `Display` текст вложенной ошибки и одновременно возвращать её из `source`. При печати цепочки ошибок текст повторится дважды. Как правильно связывать ошибки, показывает следующий урок.

## Упражнения

1. Опишите перечислением ошибки разбора даты в формате `ГГГГ-ММ-ДД`: неверный формат, месяц вне диапазона, день вне диапазона.
2. Реализуйте для него `Display` и `Error` и напишите функцию разбора.
3. Напишите вызывающую функцию, которая при неверном дне подставляет последний день месяца, а остальные ошибки передаёт выше.

## Источники

- [The Rust Programming Language, 9.2. Recoverable Errors with Result](https://doc.rust-lang.org/book/ch09-02-recoverable-errors-with-result.html)
- [`std::error::Error`](https://doc.rust-lang.org/std/error/trait.Error.html)
- [`std::fmt::Display`](https://doc.rust-lang.org/std/fmt/trait.Display.html)
- [`std::io::ErrorKind`](https://doc.rust-lang.org/std/io/enum.ErrorKind.html)
