---
id: error-trait-and-conversion
type: lesson
title: "Трейт Error и преобразование ошибок"
level: intermediate
status: review
prerequisites: [custom-error-types]
edition: 2024
---

# Трейт Error и преобразование ошибок

Функция загрузки конфигурации читает файл (ошибка `io::Error`) и разбирает число (ошибка `ParseIntError`). Чтобы в ней работал `?`, обе ошибки должны превращаться в один тип. Механизм для этого — трейт `From`, а трейт `Error` с методом `source` позволяет сохранить исходную причину и напечатать всю цепочку.

## Что вы узнаете

- Реализовать `From` для своего типа ошибки, чтобы `?` преобразовывал ошибки сам.
- Сохранять исходную ошибку и возвращать её из `source`.
- Печатать цепочку причин.
- Использовать `Box<dyn Error>` и понимать его ограничения.

## From и оператор ?

```rust
use std::fmt;
use std::num::ParseIntError;

#[derive(Debug)]
enum LoadError {
    Io(std::io::Error),
    Parse(ParseIntError),
}

impl fmt::Display for LoadError {
    fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        match self {
            LoadError::Io(_) => write!(f, "не удалось прочитать файл"),
            LoadError::Parse(_) => write!(f, "в файле не число"),
        }
    }
}

impl std::error::Error for LoadError {
    fn source(&self) -> Option<&(dyn std::error::Error + 'static)> {
        match self {
            LoadError::Io(e) => Some(e),
            LoadError::Parse(e) => Some(e),
        }
    }
}

impl From<std::io::Error> for LoadError {
    fn from(e: std::io::Error) -> Self {
        LoadError::Io(e)
    }
}

impl From<ParseIntError> for LoadError {
    fn from(e: ParseIntError) -> Self {
        LoadError::Parse(e)
    }
}

fn load_limit(path: &str) -> Result<u32, LoadError> {
    let text = std::fs::read_to_string(path)?;
    let n = text.trim().parse::<u32>()?;
    Ok(n)
}

fn report(e: &dyn std::error::Error) {
    print!("ошибка: {e}");
    let mut cause = e.source();
    while let Some(c) = cause {
        print!(" <- {c}");
        cause = c.source();
    }
    println!();
}

std::fs::write("limit.txt", "12a").unwrap();
match load_limit("limit.txt") {
    Ok(n) => println!("{n}"),
    Err(e) => report(&e),
}
std::fs::remove_file("limit.txt").unwrap();
```

```output
ошибка: в файле не число <- invalid digit found in string
```

`?` вызывает `From::from` для ошибки, если её тип отличается от типа ошибки функции. Поэтому в `load_limit` нет ни одного `map_err`. Метод `source` возвращает причину, и `report` проходит по цепочке до конца.

Обратите внимание, что `Display` у `LoadError` не включает текст причины. Сообщение каждого уровня описывает только свой уровень, а цепочку собирает тот, кто печатает. Иначе одна фраза повторяется в выводе дважды.

## Контекст

`From` теряет информацию: из `io::Error` не видно, какой файл не открылся. Если контекст нужен, добавляйте его явно, а не через `From`:

```rust
#[derive(Debug)]
struct ReadError {
    path: String,
    source: std::io::Error,
}

impl std::fmt::Display for ReadError {
    fn fmt(&self, f: &mut std::fmt::Formatter<'_>) -> std::fmt::Result {
        write!(f, "не удалось прочитать {}", self.path)
    }
}

impl std::error::Error for ReadError {
    fn source(&self) -> Option<&(dyn std::error::Error + 'static)> {
        Some(&self.source)
    }
}

fn read(path: &str) -> Result<String, ReadError> {
    std::fs::read_to_string(path).map_err(|source| ReadError { path: path.to_string(), source })
}

let err = read("no-such-file.txt").unwrap_err();
println!("{err}");
println!("{:?}", err.source.kind());
```

```output
не удалось прочитать no-such-file.txt
NotFound
```

## Box<dyn Error>

Когда различать ошибки не нужно, можно вернуть `Box<dyn std::error::Error>`. Для него в стандартной библиотеке есть `From` от любого типа, реализующего `Error`, и от `&str` и `String`. Поэтому `?` работает с любыми ошибками сразу:

```rust
use std::error::Error;

fn run() -> Result<u32, Box<dyn Error>> {
    let a: u32 = "40".parse()?;
    if a > 100 {
        return Err("слишком много".into());
    }
    let b: u32 = "2".parse()?;
    Ok(a + b)
}

println!("{:?}", run().map_err(|e| e.to_string()));
```

```output
Ok(42)
```

Цена — вызывающий код видит только сообщение. Проверить конкретный тип можно через `e.downcast_ref::<ParseIntError>()`, но это уже признак того, что нужен свой тип ошибки. `Box<dyn Error>` хорош в `main`, тестах и небольших программах. Если ошибку передают между потоками, пишут `Box<dyn Error + Send + Sync>`.

## Типичные ошибки

Реализовать `From` для `String` в типе ошибки библиотеки, чтобы `?` принимал строки. Это возвращает к строковым ошибкам через черный ход.

Реализовать `From<io::Error>` и после этого не иметь возможности сказать, какая операция ввода-вывода не удалась. Если в функции несколько файловых операций, добавляйте контекст через `map_err`.

Возвращать из `source` ошибку, которая уже напечатана в `Display`. Выбирайте одно: либо включаете текст причины в сообщение, либо отдаёте её через `source`.

## Упражнения

1. Добавьте в `LoadError` вариант `Empty` для пустого файла и проверьте его в `load_limit`.
2. Перепишите `load_limit` так, чтобы ошибка чтения содержала путь к файлу.
3. Напишите функцию, которая принимает `&dyn Error` и возвращает глубину цепочки причин.

## Источники

- [The Rust Programming Language, 9.2. Propagating Errors](https://doc.rust-lang.org/book/ch09-02-recoverable-errors-with-result.html#propagating-errors)
- [`std::error::Error::source`](https://doc.rust-lang.org/std/error/trait.Error.html#method.source)
- [`std::convert::From`](https://doc.rust-lang.org/std/convert/trait.From.html)
- [Rust by Example: Boxing errors](https://doc.rust-lang.org/rust-by-example/error/multiple_error_types/boxing_errors.html)
