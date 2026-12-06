---
id: bindgen-and-cbindgen
type: lesson
title: "bindgen и cbindgen"
level: advanced
status: review
prerequisites: [ffi-calling-c, ffi-exposing-rust]
edition: 2024
---

# bindgen и cbindgen

Объявлять сотни функций и структур C вручную долго, а каждая опечатка в типе — неопределённое поведение, которое компилятор не заметит. `bindgen` читает заголовочный файл C и генерирует объявления на Rust. `cbindgen` делает обратное: по коду на Rust создаёт заголовочный файл для C и C++.

## Что вы узнаете

- Генерировать привязки к библиотеке C через `bindgen` в `build.rs`.
- Устроить крейты по схеме `foo-sys` и `foo`.
- Создавать заголовок для своей библиотеки через `cbindgen`.

## bindgen в сценарии сборки

`bindgen` использует libclang, поэтому на машине сборки должен быть установлен Clang.

```toml
[build-dependencies]
bindgen = "0.72"
```

<!-- editorial: ignore-reason сценарий сборки требует внешнего крейта bindgen и установленного libclang -->
```rust,ignore
// build.rs
use std::env;
use std::path::PathBuf;

fn main() {
    println!("cargo:rustc-link-lib=z");
    println!("cargo:rerun-if-changed=wrapper.h");

    let bindings = bindgen::Builder::default()
        .header("wrapper.h")
        .allowlist_function("compress.*|uncompress.*|zlibVersion")
        .parse_callbacks(Box::new(bindgen::CargoCallbacks::new()))
        .generate()
        .expect("не удалось сгенерировать привязки");

    let out = PathBuf::from(env::var("OUT_DIR").unwrap());
    bindings.write_to_file(out.join("bindings.rs")).unwrap();
}
```

`wrapper.h` содержит одну строку `#include <zlib.h>`. Привязки записываются в `OUT_DIR` и подключаются в коде:

<!-- editorial: ignore-reason файл bindings.rs создаётся сценарием сборки и в среде проверки отсутствует -->
```rust,ignore
#![allow(non_upper_case_globals, non_camel_case_types, non_snake_case)]
include!(concat!(env!("OUT_DIR"), "/bindings.rs"));
```

`allowlist_function` ограничивает генерацию нужными функциями: без него `bindgen` выдаст объявления для всего, что подключает заголовок, включая системные типы.

## Схема foo-sys

В экосистеме принято разделять две ответственности:

- `foo-sys` содержит только сгенерированные `unsafe`-объявления и логику поиска или сборки библиотеки в `build.rs`. В `Cargo.toml` у него указано `links = "foo"`, чтобы Cargo не допустил двух копий одной нативной библиотеки в графе зависимостей.
- `foo` зависит от `foo-sys` и даёт безопасный API в стиле Rust.

Так устроены `libz-sys` и `flate2`, `openssl-sys` и `openssl`, `libsqlite3-sys` и `rusqlite`. Прежде чем писать привязки, проверьте crates.io: скорее всего, `-sys` крейт уже существует.

## cbindgen

Для библиотеки из урока [«Библиотека на Rust для C»](06-ffi-exposing-rust.md) заголовок можно не писать руками:

```text
cargo install cbindgen
cbindgen --lang c --output textstats.h
```

`cbindgen` находит в крейте функции `extern "C"` с `#[unsafe(no_mangle)]` и типы `#[repr(C)]`, а непрозрачные типы вроде `Counter` объявляет как `typedef struct Counter Counter;`. Doc-комментарии переносятся в заголовок. Настройки (префиксы, стиль, защита от повторного включения) задаются в `cbindgen.toml`. Генерацию тоже можно встроить в `build.rs` через крейт `cbindgen`.

## Типичные ошибки

Хранить сгенерированные привязки только для своей платформы. Размеры `long`, выравнивание структур и значения констант различаются; генерируйте привязки при сборке или держите отдельные файлы для каждой целевой платформы.

Генерировать привязки без allowlist. Получается файл в десятки тысяч строк, а компиляция замедляется.

Публиковать `-sys` крейт без поля `links`. Две версии крейта, подключающие одну библиотеку C, приведут к конфликту символов при компоновке.

## Упражнения

1. Сгенерируйте привязки к `zlib` и вызовите `zlibVersion()`.
2. Напишите поверх них безопасную функцию `fn compress(data: &[u8]) -> Vec<u8>`.
3. Сгенерируйте заголовок для `textstats` через `cbindgen` и сравните его с написанным вручную.

## Источники

- [The bindgen User Guide](https://rust-lang.github.io/rust-bindgen/)
- [cbindgen](https://github.com/mozilla/cbindgen)
- [The Cargo Book: The links Manifest Key](https://doc.rust-lang.org/cargo/reference/build-scripts.html#the-links-manifest-key)
- [The Cargo Book: Build Scripts](https://doc.rust-lang.org/cargo/reference/build-scripts.html)
