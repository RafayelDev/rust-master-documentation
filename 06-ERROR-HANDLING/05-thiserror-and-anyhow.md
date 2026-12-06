---
id: thiserror-and-anyhow
type: lesson
title: "thiserror и anyhow"
level: intermediate
status: review
prerequisites: [error-trait-and-conversion]
edition: 2024
---

# thiserror и anyhow

В прошлом уроке на тип ошибки с двумя вариантами ушло около сорока строк: `Display`, `Error::source`, два `From`. Крейт `thiserror` генерирует этот код по атрибутам. Крейт `anyhow` решает другую задачу: даёт приложению один тип ошибки, к которому можно добавлять контекст на каждом уровне.

## Что вы узнаете

- Описать тип ошибки библиотеки через `thiserror`.
- Добавлять контекст к ошибкам приложения через `anyhow::Context`.
- Выбрать между ними: `thiserror` — для кода, чьи ошибки разбирает вызывающий, `anyhow` — для кода, который их только сообщает.

## Подключение

```toml
[dependencies]
thiserror = "2"
anyhow = "1"
```

Оба крейта поддерживает один автор, они не зависят друг от друга и часто используются вместе: библиотеки проекта на `thiserror`, двоичный крейт на `anyhow`.

## thiserror

<!-- editorial: ignore-reason пример использует внешний крейт thiserror, проверка компилирует блоки без зависимостей -->
```rust,ignore
use std::num::ParseIntError;
use thiserror::Error;

#[derive(Debug, Error)]
pub enum LoadError {
    #[error("не удалось прочитать {path}")]
    Io {
        path: String,
        #[source]
        source: std::io::Error,
    },
    #[error("в файле не число")]
    Parse(#[from] ParseIntError),
    #[error("лимит {0} больше допустимого {max}", max = 1000)]
    TooLarge(u32),
}

pub fn load_limit(path: &str) -> Result<u32, LoadError> {
    let text = std::fs::read_to_string(path)
        .map_err(|source| LoadError::Io { path: path.to_string(), source })?;
    let n: u32 = text.trim().parse()?;
    if n > 1000 {
        return Err(LoadError::TooLarge(n));
    }
    Ok(n)
}
```

Что генерирует `derive(Error)`:

- `#[error("...")]` становится реализацией `Display`. В строке можно ссылаться на поля по имени (`{path}`) или по номеру (`{0}`).
- `#[source]` помечает поле, которое возвращает `Error::source`. Поле с именем `source` помечается автоматически.
- `#[from]` дополнительно генерирует `From<ParseIntError> for LoadError`, поэтому `?` в `load_limit` работает без `map_err`.
- `#[error(transparent)]` передаёт `Display` и `source` вложенной ошибке. Это удобно для варианта-обёртки, который не добавляет своего сообщения.

Получается обычный тип: в публичном API нет следов `thiserror`, и вызывающий код делает `match` по вариантам как раньше.

## anyhow

<!-- editorial: ignore-reason пример использует внешний крейт anyhow, проверка компилирует блоки без зависимостей -->
```rust,ignore
use anyhow::{bail, Context, Result};

struct Config {
    port: u16,
}

fn load_config(path: &str) -> Result<Config> {
    let text = std::fs::read_to_string(path)
        .with_context(|| format!("не удалось прочитать {path}"))?;
    let port = text
        .trim()
        .parse::<u16>()
        .context("порт должен быть числом от 0 до 65535")?;
    if port < 1024 {
        bail!("порт {port} зарезервирован");
    }
    Ok(Config { port })
}

fn main() -> Result<()> {
    let config = load_config("server.conf").context("запуск сервера")?;
    println!("порт {}", config.port);
    Ok(())
}
```

- `anyhow::Result<T>` — это `Result<T, anyhow::Error>`. В `anyhow::Error` превращается любая ошибка, которая реализует `std::error::Error + Send + Sync + 'static`.
- `.context(...)` и `.with_context(|| ...)` оборачивают ошибку новым сообщением, а исходная становится её причиной. Второй вариант строит строку только при ошибке.
- `bail!(...)` — это `return Err(anyhow!(...))`.
- Когда `main` возвращает `Err`, `anyhow` печатает сообщение верхнего уровня и затем список причин под заголовком `Caused by:`. Если `server.conf` нет, первой строкой будет «запуск сервера», за ней «не удалось прочитать server.conf» и текст ошибки ОС.

`Context` работает и для `Option`: `map.get(key).context("нет ключа")?` превращает `None` в ошибку с сообщением.

Если вызывающему всё же нужно узнать тип ошибки, есть `err.downcast_ref::<std::io::Error>()`. Но если такие проверки появляются в нескольких местах, этому коду нужен собственный тип ошибки.

## Что выбрать

| Ситуация | Инструмент |
|---|---|
| Библиотека, опубликованная на crates.io | `thiserror` или ручная реализация |
| Внутренний модуль, ошибки которого обрабатывают по видам | `thiserror` |
| Двоичный крейт: CLI, сервис, скрипт | `anyhow` |
| Тесты и примеры | `anyhow` или `Box<dyn Error>` |

`anyhow::Error` в публичном API библиотеки лишает пользователя возможности сделать `match`. Это главная причина не использовать его там.

## Типичные ошибки

Писать `#[from]` для каждого вложенного типа. Две операции ввода-вывода в одной функции дадут одинаковый вариант `Io`, и вы не узнаете, какая из них упала. Для таких случаев поле `source` и явный `map_err` с контекстом лучше.

Добавлять текст причины в `#[error("ошибка чтения: {0}")]` для варианта с `#[from]`. `anyhow` и другие отчёты напечатают причину ещё раз в цепочке.

Вызывать `.context()` с одной и той же фразой на каждом уровне. Контекст должен отвечать на вопрос «что делали», а не повторять «произошла ошибка».

## Упражнения

1. Перепишите `LoadError` из прошлого урока на `thiserror` и сравните объём кода.
2. Напишите CLI на `anyhow`, который читает два файла и складывает числа из них. Добейтесь, чтобы при ошибке было видно, какой файл виноват.
3. Найдите в своём проекте место, где ошибки сравниваются по тексту, и замените строку перечислением.

## Источники

- [Документация thiserror](https://docs.rs/thiserror)
- [Документация anyhow](https://docs.rs/anyhow)
- [`std::error::Error`](https://doc.rust-lang.org/std/error/trait.Error.html)
