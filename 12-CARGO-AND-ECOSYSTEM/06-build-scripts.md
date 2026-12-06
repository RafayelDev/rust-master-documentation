---
id: build-scripts
type: lesson
title: "Сценарии сборки build.rs"
level: advanced
status: review
prerequisites: [profiles-and-build-config, ffi-calling-c]
edition: 2024
---

# Сценарии сборки build.rs

Файл `build.rs` в корне пакета — обычная программа на Rust, которую Cargo компилирует и запускает перед сборкой крейта. Она может скомпилировать C-код, сгенерировать Rust-код из схемы, найти системную библиотеку или встроить в программу хеш коммита. С Cargo сценарий общается через строки в стандартном выводе вида `cargo::директива=значение`.

## Что вы узнаете

- Понимать, когда запускается `build.rs` и что ему доступно.
- Генерировать код в `OUT_DIR` и подключать его через `include!`.
- Управлять пересборкой через `rerun-if-changed`.
- Компилировать C-код крейтом `cc`.

## Минимальный сценарий

```rust,no_run
// build.rs
use std::env;
use std::fs;
use std::path::Path;

fn main() {
    let out_dir = env::var("OUT_DIR").expect("Cargo задаёт OUT_DIR");
    let target = env::var("TARGET").unwrap_or_default();

    let code = format!("pub const BUILD_TARGET: &str = {target:?};\n");
    fs::write(Path::new(&out_dir).join("build_info.rs"), code).unwrap();

    // Пересобирать только при изменении самого сценария.
    println!("cargo::rerun-if-changed=build.rs");
}
```

В коде крейта сгенерированный файл подключается так:

<!-- editorial: ignore-reason OUT_DIR существует только при сборке через Cargo со сценарием build.rs -->

```rust,ignore
include!(concat!(env!("OUT_DIR"), "/build_info.rs"));

fn main() {
    println!("собрано для {BUILD_TARGET}");
}
```

Что важно знать о среде сценария:

- Cargo передаёт данные через переменные окружения: `OUT_DIR`, `TARGET`, `HOST`, `PROFILE`, `CARGO_CFG_TARGET_OS`, `CARGO_FEATURE_<ИМЯ>` для каждой включённой feature.
- Писать можно только в `OUT_DIR`. Изменение файлов в `src/` из сценария ломает воспроизводимость и может вызвать бесконечные пересборки.
- Зависимости сценария указываются в `[build-dependencies]`. При кросс-компиляции сценарий собирается для машины сборки (`HOST`), а не для целевой.

## Основные директивы

| Директива | Действие |
|---|---|
| `cargo::rerun-if-changed=PATH` | Перезапускать сценарий только при изменении файла или папки |
| `cargo::rerun-if-env-changed=VAR` | ...или переменной окружения |
| `cargo::rustc-link-lib=ssl` | Линковать с библиотекой |
| `cargo::rustc-link-search=native=/opt/lib` | Где искать библиотеки |
| `cargo::rustc-cfg=has_avx2` | Включить `#[cfg(has_avx2)]` в крейте |
| `cargo::rustc-check-cfg=cfg(has_avx2)` | Объявить этот cfg, чтобы не было предупреждения `unexpected_cfgs` |
| `cargo::rustc-env=GIT_HASH=abc123` | Задать переменную для `env!` в крейте |
| `cargo::warning=текст` | Показать предупреждение при сборке |

Без единой `rerun-if-changed` Cargo перезапускает сценарий при изменении любого файла пакета. С ней — только при изменении перечисленных путей.

Синтаксис `cargo::` с двумя двоеточиями требует Rust 1.77 или новее. В старых крейтах встречается `cargo:` с одним двоеточием; он по-прежнему работает.

## Компиляция C-кода

<!-- editorial: ignore-reason нужен крейт cc из build-dependencies и C-компилятор -->

```rust,ignore
// build.rs
fn main() {
    cc::Build::new()
        .file("csrc/checksum.c")
        .flag_if_supported("-O2")
        .compile("checksum");
    println!("cargo::rerun-if-changed=csrc/checksum.c");
}
```

Крейт `cc` сам выбирает компилятор (MSVC, gcc, clang) для целевой платформы, собирает статическую библиотеку в `OUT_DIR` и печатает нужные `rustc-link-lib` и `rustc-link-search`. Остаётся объявить функцию в `unsafe extern "C"`, как в уроке про FFI.

Для поиска системных библиотек используют `pkg-config` (Linux, macOS) или `vcpkg` (Windows). Крейты-обёртки вида `*-sys` обычно пробуют найти библиотеку в системе, а если не нашли — собирают её из исходников.

## Типичные ошибки

Делать в `build.rs` сетевые запросы. Сборка ломается без интернета и в песочницах вроде docs.rs. Скачивайте данные заранее и кладите в репозиторий.

Забывать `rerun-if-changed` для генерируемых из схемы файлов. Изменили `schema.proto`, а код не обновился: сценарий не перезапускался.

Генерировать код через `format!` с ручной расстановкой скобок. Для больших объёмов удобнее `quote` и `prettyplease`, а ошибки сразу видны в `OUT_DIR`.

## Упражнения

1. Напишите `build.rs`, который встраивает в программу результат `git rev-parse --short HEAD` через `rustc-env`. Подумайте, что делать, если git недоступен.
2. Сгенерируйте из CSV-файла таблицу констант в `OUT_DIR` и подключите её через `include!`.
3. Скомпилируйте небольшую C-функцию крейтом `cc` и вызовите её из Rust.

## Источники

- [The Cargo Book: Build Scripts](https://doc.rust-lang.org/cargo/reference/build-scripts.html)
- [The Cargo Book: Build Script Examples](https://doc.rust-lang.org/cargo/reference/build-script-examples.html)
- [Документация крейта cc](https://docs.rs/cc)
