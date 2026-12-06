---
id: ffi-exposing-rust
type: lesson
title: "Библиотека на Rust для C"
level: advanced
status: review
prerequisites: [ffi-calling-c]
edition: 2024
---

# Библиотека на Rust для C

Обратная задача: вы написали быстрый разборщик на Rust и хотите вызывать его из программы на C, C++, Swift или Go. Все эти языки умеют вызывать функции с соглашением о вызовах C. Значит, библиотека на Rust должна экспортировать такие функции, собраться как `cdylib` или `staticlib` и аккуратно передавать владение памятью через границу.

## Что вы узнаете

- Экспортировать функции через `extern "C"` и `#[unsafe(no_mangle)]`.
- Собирать динамическую или статическую библиотеку.
- Передавать в C непрозрачные объекты Rust и освобождать их.
- Сообщать об ошибках без паники через границу языков.

## Тип крейта

```toml
[package]
name = "textstats"
version = "0.1.0"
edition = "2024"

[lib]
crate-type = ["cdylib", "staticlib"]
```

`cdylib` даёт `libtextstats.so`, `textstats.dll` или `libtextstats.dylib`, `staticlib` — `libtextstats.a` или `textstats.lib` для статической компоновки.

## Экспорт функций

```rust
use std::ffi::{c_char, CStr};

/// Возвращает число слов в строке или -1, если указатель нулевой
/// или строка не в UTF-8.
///
/// # Safety
///
/// `text` — NULL или указатель на строку с нулём в конце.
#[unsafe(no_mangle)]
pub unsafe extern "C" fn ts_word_count(text: *const c_char) -> i64 {
    if text.is_null() {
        return -1;
    }
    // SAFETY: вызывающий гарантирует корректную C-строку.
    let s = unsafe { CStr::from_ptr(text) };
    match s.to_str() {
        Ok(s) => s.split_whitespace().count() as i64,
        Err(_) => -1,
    }
}

let n = unsafe { ts_word_count(c"раз два  три".as_ptr()) };
let bad = unsafe { ts_word_count(std::ptr::null()) };
println!("{n} {bad}");
```

```output
3 -1
```

- `extern "C"` задаёт соглашение о вызовах C.
- `#[unsafe(no_mangle)]` сохраняет имя функции как есть, чтобы компоновщик нашёл `ts_word_count`. В редакции 2024 атрибут записывается через `unsafe(...)`: два символа с одинаковым именем в программе — UB, и за уникальность отвечаете вы.
- Префикс `ts_` заменяет пространства имён, которых в C нет.
- Литерал `c"..."` создаёт `&CStr` с нулём в конце прямо в коде; здесь он нужен, чтобы вызвать функцию из Rust для проверки.

На стороне C объявление выглядит так: `int64_t ts_word_count(const char *text);`.

## Непрозрачные объекты

Сложное состояние передают в C как указатель на непрозрачный тип. C хранит указатель и передаёт его обратно, но внутрь не заглядывает:

```rust
pub struct Counter {
    words: u64,
    lines: u64,
}

#[unsafe(no_mangle)]
pub extern "C" fn ts_counter_new() -> *mut Counter {
    Box::into_raw(Box::new(Counter { words: 0, lines: 0 }))
}

/// # Safety
/// `c` получен из `ts_counter_new` и ещё не освобождён; `len` байт по `data` доступны для чтения.
#[unsafe(no_mangle)]
pub unsafe extern "C" fn ts_counter_feed(c: *mut Counter, data: *const u8, len: usize) {
    let (Some(c), false) = (unsafe { c.as_mut() }, data.is_null()) else { return };
    let bytes = unsafe { std::slice::from_raw_parts(data, len) };
    let text = String::from_utf8_lossy(bytes);
    c.words += text.split_whitespace().count() as u64;
    c.lines += text.lines().count() as u64;
}

#[unsafe(no_mangle)]
pub extern "C" fn ts_counter_words(c: *const Counter) -> u64 {
    unsafe { c.as_ref() }.map_or(0, |c| c.words)
}

/// # Safety
/// `c` получен из `ts_counter_new` или равен NULL; после вызова использовать его нельзя.
#[unsafe(no_mangle)]
pub unsafe extern "C" fn ts_counter_free(c: *mut Counter) {
    if !c.is_null() {
        drop(unsafe { Box::from_raw(c) });
    }
}

let c = ts_counter_new();
let chunk = "первая строка\nвторая";
unsafe {
    ts_counter_feed(c, chunk.as_ptr(), chunk.len());
    let more = " ещё";
    ts_counter_feed(c, more.as_ptr(), more.len());
}
println!("{}", ts_counter_words(c));
unsafe { ts_counter_free(c) };
```

```output
4
```

`Box::into_raw` передаёт владение в C, `Box::from_raw` возвращает его в Rust для уничтожения. Одна сторона, Rust, и выделяет память, и освобождает её, поэтому аллокаторы не смешиваются. Пользователь C обязан вызвать `ts_counter_free` ровно один раз: это часть контракта, и её надо написать в заголовочном файле.

`ts_counter_words` объявлена безопасной функцией, хотя разыменовывает указатель. Это допустимо только для удобства примера; в настоящей библиотеке все функции, принимающие указатели, стоит объявлять `unsafe extern "C"`.

## Ошибки и паника

Паника, вышедшая за `extern "C"`, аварийно завершает процесс. Если внутри возможна паника, перехватывайте её:

<!-- editorial: ignore-reason фрагмент показывает шаблон обработки, функция parse_config не определена -->
```rust,ignore
#[unsafe(no_mangle)]
pub extern "C" fn ts_parse(input: *const c_char) -> i32 {
    std::panic::catch_unwind(|| parse_config(input)).unwrap_or(-2)
}
```

Ошибки передают кодами возврата, а подробности — через отдельную функцию вроде `ts_last_error()`, которая возвращает строку последней ошибки в текущем потоке.

## Типичные ошибки

Возвращать в C `&str` или `String`. C не знает их представления; возвращайте `*mut c_char` из `CString::into_raw` и экспортируйте функцию освобождения, которая вызывает `CString::from_raw`.

Освобождать в C через `free()` объект, под который Rust выделил память. Нужна экспортируемая функция освобождения.

Принимать `bool`, `char` или перечисление Rust от C без проверки. Значение, которое C передаст «не по правилам» (например, 2 для `bool`), — UB. Принимайте целые числа и проверяйте.

## Упражнения

1. Добавьте функцию `ts_counter_lines` и заголовочный файл `textstats.h` вручную.
2. Соберите библиотеку как `cdylib`, напишите программу на C, которая её использует, и скомпилируйте с `-ltextstats`.
3. Реализуйте `ts_last_error` на `thread_local!` и `CString`.

## Источники

- [The Rustonomicon: FFI, Calling Rust code from C](https://doc.rust-lang.org/nomicon/ffi.html#calling-rust-code-from-c)
- [The Rust Reference: Linkage](https://doc.rust-lang.org/reference/linkage.html)
- [The Rust Edition Guide: Unsafe attributes](https://doc.rust-lang.org/edition-guide/rust-2024/unsafe-attributes.html)
- [`Box::into_raw`](https://doc.rust-lang.org/std/boxed/struct.Box.html#method.into_raw)
