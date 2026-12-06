---
id: conversion-traits
type: lesson
title: "From, Into, TryFrom, AsRef"
level: intermediate
status: review
prerequisites: [traits, trait-bounds]
edition: 2024
---

# From, Into, TryFrom, AsRef

`String::from("x")`, `"x".into()`, `u8::try_from(300)`, функция, принимающая и `&str`, и `PathBuf`, — всё это четыре трейта преобразования из `std::convert`. Они задают единый словарь: если тип умеет превращаться в другой, это выражается одним из них, а не методом `to_something` с произвольным именем.

## Что вы узнаете

- Реализовать `From` и получить `Into` бесплатно.
- Описать преобразование, которое может не удаться, через `TryFrom`.
- Принимать в функции «что угодно, похожее на строку или путь» через `AsRef` и `Into`.

## From и Into

```rust
#[derive(Debug)]
struct Rgb(u8, u8, u8);

impl From<u32> for Rgb {
    fn from(hex: u32) -> Self {
        Rgb((hex >> 16) as u8, (hex >> 8) as u8, hex as u8)
    }
}

impl From<Rgb> for String {
    fn from(c: Rgb) -> String {
        format!("#{:02x}{:02x}{:02x}", c.0, c.1, c.2)
    }
}

let orange = Rgb::from(0xFF8800);
println!("{orange:?}");

let back: String = orange.into();
println!("{back}");

let teal: Rgb = 0x008080.into();
println!("{teal:?}");
```

```output
Rgb(255, 136, 0)
#ff8800
Rgb(0, 128, 128)
```

Реализуйте `From`, а не `Into`. Стандартная библиотека содержит обобщённую реализацию `impl<T, U: From<T>> Into<U> for T`, поэтому `into()` появляется автоматически. Вызов `.into()` требует, чтобы целевой тип был известен: из аннотации переменной, типа параметра функции или возвращаемого значения.

`From` должен быть дешёвым и не терять смысл. `From<u32> for Rgb` годится, а `From<f64> for i32` в стандартной библиотеке нет как раз потому, что дробная часть потерялась бы молча.

## TryFrom

Если преобразование может не удаться, реализуется `TryFrom` с типом ошибки:

```rust
#[derive(Debug)]
struct Percent(u8);

impl TryFrom<i32> for Percent {
    type Error = String;

    fn try_from(v: i32) -> Result<Self, Self::Error> {
        if (0..=100).contains(&v) {
            Ok(Percent(v as u8))
        } else {
            Err(format!("{v} вне диапазона 0..=100"))
        }
    }
}

println!("{:?}", Percent::try_from(42));
println!("{:?}", Percent::try_from(-1));

let p: Result<Percent, _> = 250.try_into();
println!("{p:?}");
println!("{:?}", u8::try_from(300_i32).is_err());
```

```output
Ok(Percent(42))
Err("-1 вне диапазона 0..=100")
Err("250 вне диапазона 0..=100")
true
```

Как и с `Into`, `TryInto` появляется сам. Для числовых типов стандартная библиотека уже реализует `TryFrom` для всех сужающих преобразований, и это безопасная замена `as`, который обрезает значение молча.

## Into в параметрах

`Into` в параметре функции избавляет вызывающего от явного преобразования:

```rust
struct Label {
    text: String,
}

impl Label {
    fn new(text: impl Into<String>) -> Self {
        Label { text: text.into() }
    }
}

let a = Label::new("из &str");
let b = Label::new(String::from("из String"));
let owned = String::from("переиспользуем");
let c = Label::new(owned);
println!("{} | {} | {}", a.text, b.text, c.text);
```

```output
из &str | из String | переиспользуем
```

Если вызывающий передаёт `String`, она перемещается без копирования. Если `&str` — копируется один раз. Это удобно для конструкторов, которые всё равно хранят `String`.

## AsRef

`AsRef<T>` — дешёвое преобразование ссылки в ссылку. Его используют, когда функции нужно только прочитать данные:

```rust
use std::path::{Path, PathBuf};

fn extension_of<P: AsRef<Path>>(path: P) -> Option<String> {
    path.as_ref().extension().map(|e| e.to_string_lossy().into_owned())
}

println!("{:?}", extension_of("report.pdf"));
println!("{:?}", extension_of(String::from("archive.tar.gz")));
println!("{:?}", extension_of(PathBuf::from("Makefile")));
```

```output
Some("pdf")
Some("gz")
None
```

Так устроены `std::fs::read_to_string`, `File::open` и большинство функций, принимающих путь. Разница с `Into`: `AsRef` не забирает владение и не выделяет память, а `Into<String>` создаёт новую строку, если передана ссылка.

## Типичные ошибки

Реализовать `Into` вместо `From`. Это работает, но лишает тип `From`, и `?` не сможет использовать преобразование для ошибок.

Использовать `From` для преобразования, которое может не удаться, и паниковать внутри. Для этого есть `TryFrom`.

Злоупотреблять `impl Into<T>` в параметрах. Каждый такой параметр делает функцию обобщённой: увеличивается время компиляции, а сигнатура сложнее читается. Для внутреннего кода хватит конкретного типа.

## Упражнения

1. Реализуйте `TryFrom<&str> for Rgb`, который разбирает строку вида `#ff8800`.
2. Напишите функцию `fn count_lines(path: impl AsRef<Path>) -> std::io::Result<usize>`.
3. Объясните, почему `let x = 5_u8.into();` не компилируется, и исправьте строку.

## Источники

- [`std::convert`](https://doc.rust-lang.org/std/convert/index.html)
- [Rust by Example: From and Into](https://doc.rust-lang.org/rust-by-example/conversion/from_into.html)
- [Rust by Example: TryFrom and TryInto](https://doc.rust-lang.org/rust-by-example/conversion/try_from_try_into.html)
- [Rust API Guidelines: Conversions (C-CONV-TRAITS)](https://rust-lang.github.io/api-guidelines/interoperability.html#conversions-use-the-standard-traits-from-asref-asmut-c-conv-traits)
