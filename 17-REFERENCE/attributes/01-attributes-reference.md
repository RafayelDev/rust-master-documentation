---
id: attributes-reference
type: reference
title: "Атрибуты"
status: review
---

# Атрибуты

Атрибут — метаданные, прикреплённые к элементу кода. `#[атрибут]` относится к следующему элементу, `#![атрибут]` — к элементу, внутри которого стоит (в начале `lib.rs` или `main.rs` — ко всему крейту). Здесь собраны встроенные атрибуты и самые частые атрибуты из популярных крейтов.

## Пример

```rust
#![allow(clippy::needless_return)] // уровень крейта: только в начале файла

use std::fmt;

#[derive(Debug, Clone, Copy, PartialEq, Eq, Hash, Default)]
#[repr(u8)]
enum Level {
    #[default]
    Info = 1,
    Warn = 2,
}

#[must_use = "результат проверки нужно обработать"]
fn validate(x: i32) -> Result<i32, String> {
    if x >= 0 { Ok(x) } else { Err(format!("{x} < 0")) }
}

#[inline]
fn double(x: i32) -> i32 {
    x * 2
}

#[deprecated(since = "0.4.0", note = "используйте double")]
#[allow(dead_code)]
fn twice(x: i32) -> i32 {
    double(x)
}

#[cfg(target_pointer_width = "64")]
const WORD: &str = "64 бита";
#[cfg(not(target_pointer_width = "64"))]
const WORD: &str = "не 64 бита";

struct Celsius(f64);

impl fmt::Display for Celsius {
    fn fmt(&self, f: &mut fmt::Formatter) -> fmt::Result {
        write!(f, "{:.1} °C", self.0)
    }
}

#[expect(unused_variables, reason = "пример ожидаемого предупреждения")]
fn main() {
    let unused = 1;
    println!("{:?} {} {}", Level::default(), Level::Warn as u8, size_of::<Level>());
    println!("{:?} {}", validate(-1), double(21));
    println!("{} {}", WORD.len() > 0, Celsius(21.456));
}
```

```output
Info 2 1
Err("-1 < 0") 42
true 21.5 °C
```

## Генерация кода: derive

| Атрибут | Что добавляет |
|---|---|
| `#[derive(Debug)]` | Вывод через `{:?}` |
| `#[derive(Clone, Copy)]` | Копирование; `Copy` требует `Clone` |
| `#[derive(PartialEq, Eq, PartialOrd, Ord)]` | Сравнение по полям в порядке объявления |
| `#[derive(Hash)]` | Хеширование для `HashMap` и `HashSet` |
| `#[derive(Default)]` | `Default::default()`; для перечислений вариант отмечается `#[default]` |
| `#[derive(Serialize, Deserialize)]` | Из `serde`; настраивается через `#[serde(...)]` |

## Условная компиляция

| Атрибут | Значение |
|---|---|
| `#[cfg(test)]` | Только при `cargo test` |
| `#[cfg(debug_assertions)]` | Только в отладочных сборках |
| `#[cfg(feature = "x")]` | Только при включённой возможности Cargo |
| `#[cfg(target_os = "linux")]`, `#[cfg(unix)]`, `#[cfg(windows)]` | Для платформы |
| `#[cfg(all(a, b))]`, `#[cfg(any(a, b))]`, `#[cfg(not(a))]` | Комбинации условий |
| `#[cfg_attr(условие, атрибут)]` | Применить атрибут, только если условие истинно |

В выражениях условие проверяет макрос `cfg!(...)`: он возвращает `bool`, но оба варианта кода компилируются.

## Предупреждения и диагностика

| Атрибут | Значение |
|---|---|
| `#[allow(lint)]`, `#[warn(lint)]`, `#[deny(lint)]`, `#[forbid(lint)]` | Уровень предупреждения для элемента |
| `#[expect(lint, reason = "...")]` | Как `allow`, но предупреждает, если ожидаемого предупреждения нет (Rust 1.81) |
| `#[must_use]` | Предупреждать, если результат функции или значение типа отброшено |
| `#[deprecated(since = "...", note = "...")]` | Предупреждать при использовании |
| `#[diagnostic::on_unimplemented(message = "...")]` | Своё сообщение, если тип не реализует трейт |
| `#[track_caller]` | Паника внутри функции указывает на место вызова |

## Представление в памяти и FFI

| Атрибут | Значение |
|---|---|
| `#[repr(C)]` | Раскладка полей как в C |
| `#[repr(u8)]`, `#[repr(i32)]` | Тип дискриминанта перечисления |
| `#[repr(transparent)]` | Та же раскладка, что у единственного поля |
| `#[repr(packed)]`, `#[repr(align(N))]` | Без выравнивания полей; минимальное выравнивание N |
| `#[unsafe(no_mangle)]` | Не искажать имя символа (в редакции 2024 обязательно с `unsafe`) |
| `#[unsafe(export_name = "...")]` | Задать имя символа |
| `#[link(name = "z")]` | Компоновать с нативной библиотекой |
| `unsafe extern "C" { ... }` | Блок объявлений внешних функций (в редакции 2024 — с `unsafe`) |

## Оптимизация

| Атрибут | Значение |
|---|---|
| `#[inline]`, `#[inline(always)]`, `#[inline(never)]` | Подсказка о встраивании |
| `#[cold]` | Функция вызывается редко; оптимизатор уберёт её с горячего пути |
| `#[target_feature(enable = "avx2")]` | Включить расширение процессора для одной функции |

## Тесты и документация

| Атрибут | Значение |
|---|---|
| `#[test]` | Функция-тест |
| `#[should_panic(expected = "...")]` | Тест проходит, если функция паникует с этим текстом |
| `#[ignore = "причина"]` | Пропускать тест без `--ignored` |
| `#[doc = "..."]`, `///`, `//!` | Документация; `///` — сокращение для `#[doc]` |
| `#[doc(hidden)]` | Скрыть элемент из документации |
| `#[doc(alias = "...")]` | Дополнительное имя для поиска в rustdoc |

## Модули, макросы, прочее

| Атрибут | Значение |
|---|---|
| `#[path = "файл.rs"]` | Взять модуль из другого файла |
| `#[macro_export]` | Экспортировать `macro_rules!` из крейта |
| `#[proc_macro]`, `#[proc_macro_derive(Имя)]`, `#[proc_macro_attribute]` | Процедурные макросы |
| `#[non_exhaustive]` | Внешний код не может перечислить все варианты или поля; можно добавлять новые без нарушения совместимости |
| `#[global_allocator]` | Глобальный аллокатор |
| `#[panic_handler]` | Обработчик паники в `no_std` |
| `#![no_std]`, `#![no_main]` | Без стандартной библиотеки, без обычной точки входа |
| `#![forbid(unsafe_code)]` | Запретить небезопасный код в крейте |
| `#![recursion_limit = "256"]` | Предел рекурсии раскрытия макросов |

## Атрибуты крейтов

| Атрибут | Крейт | Значение |
|---|---|---|
| `#[tokio::main]`, `#[tokio::test]` | `tokio` | Асинхронные `main` и тесты |
| `#[serde(rename_all = "camelCase")]`, `#[serde(default)]`, `#[serde(skip)]` | `serde` | Настройка сериализации |
| `#[error("...")]`, `#[from]` | `thiserror` | Сообщения и преобразования ошибок |
| `#[derive(Parser)]`, `#[arg(short, long)]` | `clap` | Разбор аргументов командной строки |
| `#[instrument]` | `tracing` | Span для вызова функции |
| `#[wasm_bindgen]` | `wasm-bindgen` | Экспорт в JavaScript |
| `#[pyfunction]`, `#[pyclass]` | `pyo3` | Экспорт в Python |

## Источники

- [The Rust Reference: Attributes](https://doc.rust-lang.org/reference/attributes.html)
- [The Rust Reference: Conditional compilation](https://doc.rust-lang.org/reference/conditional-compilation.html)
- [The Rust Reference: Type layout](https://doc.rust-lang.org/reference/type-layout.html)
