---
id: result-and-question-mark
type: lesson
title: "Result и оператор ?"
level: beginner
status: review
prerequisites: [panic]
edition: 2024
---

# Result и оператор ?

Функция, которая может завершиться ошибкой, возвращает `Result<T, E>`: либо `Ok(значение)`, либо `Err(ошибка)`. Вызывающий код не может взять значение, не решив, что делать с ошибкой. Оператор `?` делает самый частый выбор — передать ошибку дальше — одним символом.

## Что вы узнаете

- Возвращать `Result` и обрабатывать его через `match`, `if let` и методы.
- Передавать ошибки вверх оператором `?`.
- Возвращать `Result` из `main`.
- Преобразовывать ошибки через `map_err` и `ok_or`.

## Result

```rust
use std::num::ParseIntError;

fn parse_pair(s: &str) -> Result<(i32, i32), ParseIntError> {
    let (a, b) = s.split_once(',').unwrap_or((s, "0"));
    let x = match a.trim().parse::<i32>() {
        Ok(v) => v,
        Err(e) => return Err(e),
    };
    let y = match b.trim().parse::<i32>() {
        Ok(v) => v,
        Err(e) => return Err(e),
    };
    Ok((x, y))
}

println!("{:?}", parse_pair("3, 4"));
println!("{:?}", parse_pair("3, x"));
```

```output
Ok((3, 4))
Err(ParseIntError { kind: InvalidDigit })
```

`Result` — перечисление с двумя вариантами, как `Option`, только у неудачи есть значение — описание ошибки. Если результат функции, возвращающей `Result`, проигнорировать, компилятор предупредит `unused_must_use`.

## Оператор ?

Конструкция `match ... Err(e) => return Err(e)` повторяется так часто, что для неё есть оператор:

```rust
use std::num::ParseIntError;

fn parse_pair(s: &str) -> Result<(i32, i32), ParseIntError> {
    let (a, b) = s.split_once(',').unwrap_or((s, "0"));
    let x = a.trim().parse::<i32>()?;
    let y = b.trim().parse::<i32>()?;
    Ok((x, y))
}

fn sum_pairs(lines: &[&str]) -> Result<i32, ParseIntError> {
    let mut total = 0;
    for line in lines {
        let (x, y) = parse_pair(line)?;
        total += x + y;
    }
    Ok(total)
}

println!("{:?}", sum_pairs(&["1,2", "3,4"]));
println!("{:?}", sum_pairs(&["1,2", "oops"]));
```

```output
Ok(10)
Err(ParseIntError { kind: InvalidDigit })
```

`выражение?` извлекает значение из `Ok`, а при `Err` немедленно возвращает ошибку из текущей функции. Если тип ошибки функции отличается, `?` попытается преобразовать её через `From`; об этом урок [«Трейт Error и преобразование ошибок»](04-error-trait-and-conversion.md).

`?` работает только в функциях, которые сами возвращают `Result` (или `Option`, для `Option`). В функции с результатом `()` компилятор выдаст E0277.

## Методы Result

```rust
let good: Result<i32, String> = Ok(5);
let bad: Result<i32, String> = Err("нет данных".into());

println!("{:?} {:?}", good.as_ref().map(|v| v * 2), bad.as_ref().map(|v| v * 2));
println!("{} {}", good.clone().unwrap_or(0), bad.clone().unwrap_or(0));
println!("{:?}", bad.as_ref().map_err(|e| e.chars().count()));
println!("{:?}", good.as_ref().ok());
println!("{}", bad.is_err());

let port: Result<u16, String> = "70000".parse::<u16>().map_err(|e| format!("порт: {e}"));
println!("{port:?}");
let first: Result<char, &str> = "".chars().next().ok_or("пустая строка");
println!("{first:?}");
```

```output
Ok(10) Err("нет данных")
5 0
Err(10)
Some(5)
true
Err("порт: number too large to fit in target type")
Err("пустая строка")
```

- `map` и `map_err` преобразуют значение успеха или ошибки.
- `and_then` продолжает цепочку операцией, которая тоже может не удаться.
- `unwrap_or`, `unwrap_or_else`, `unwrap_or_default` подставляют значение при ошибке.
- `ok()` превращает `Result` в `Option`, отбрасывая ошибку; `ok_or` у `Option` делает обратное.

## Result в main

`main` может возвращать `Result`. Если он вернёт `Err`, программа напечатает ошибку через `Debug` и завершится с ненулевым кодом:

```rust
use std::fs;

fn main() -> Result<(), Box<dyn std::error::Error>> {
    let text = fs::read_to_string("Cargo.toml").unwrap_or_default();
    let lines = text.lines().count();
    let limit: usize = "100".parse()?;
    println!("{}", lines <= limit);
    Ok(())
}
```

```output
true
```

`Box<dyn std::error::Error>` принимает ошибку любого типа, поэтому `?` в таком `main` работает с ошибками разных функций. Для приложений это удобная отправная точка; как сделать лучше, рассказывает урок [«thiserror и anyhow»](05-thiserror-and-anyhow.md).

## Типичные ошибки

Использовать `?` в функции, которая возвращает `()`:

```rust,compile_fail,E0277
fn load() {
    let n: i32 = "5".parse()?;
    println!("{n}");
}
```

Поменяйте тип результата на `Result<(), ...>` или обработайте ошибку на месте.

Терять контекст ошибки. `ParseIntError { kind: InvalidDigit }` не говорит, какой файл и какая строка. Добавляйте контекст через `map_err` или собственный тип ошибки.

Превращать каждую ошибку в `String`. Это удобно сначала, но вызывающий код больше не может отличить «файл не найден» от «нет прав» иначе как сравнением строк. Для библиотек делайте свой тип ошибки (урок [«Собственные типы ошибок»](03-custom-error-types.md)).

## Упражнения

1. Напишите `fn read_number(path: &str) -> Result<i64, String>`, которая читает файл и разбирает его содержимое как число. Используйте `?` и `map_err`.
2. Перепишите `sum_pairs` через итераторы и `collect::<Result<Vec<_>, _>>()`.
3. Напишите `main`, возвращающий `Result`, и проверьте код выхода программы при ошибке (`echo $?` или `$LASTEXITCODE`).

## Источники

- [The Rust Programming Language, 9.2. Recoverable Errors with Result](https://doc.rust-lang.org/book/ch09-02-recoverable-errors-with-result.html)
- [`std::result`](https://doc.rust-lang.org/std/result/index.html)
- [The Rust Reference: The question mark operator](https://doc.rust-lang.org/reference/expressions/operator-expr.html#the-question-mark-operator)
