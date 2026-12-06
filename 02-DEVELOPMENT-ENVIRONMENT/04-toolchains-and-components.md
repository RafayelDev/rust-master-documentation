---
id: toolchains-and-components
type: lesson
title: "Наборы инструментов и компоненты: stable, beta, nightly"
level: beginner
status: review
prerequisites: [installing-rust]
edition: 2024
---

# Наборы инструментов и компоненты: stable, beta, nightly

Набор инструментов (toolchain) — это компилятор, Cargo и стандартная библиотека одной версии для одной платформы. rustup хранит несколько наборов рядом и выбирает нужный для каждого проекта. Так один проект собирается на stable, а другой — на nightly или на конкретной старой версии.

## Что вы узнаете

- Установить nightly или конкретную версию и переключаться между наборами.
- Закрепить версию компилятора за проектом файлом `rust-toolchain.toml`.
- Добавить компоненты (rustfmt, Clippy, исходники std) и целевые платформы.

## Установка и выбор набора

```console
$ rustup toolchain install nightly
$ rustup toolchain install 1.80.0
$ rustup toolchain list
stable-x86_64-pc-windows-msvc (default)
nightly-x86_64-pc-windows-msvc
1.80.0-x86_64-pc-windows-msvc
```

Набор можно указать для одной команды через `+`:

```console
$ cargo +nightly build
$ cargo +1.80.0 check
```

Так удобно проверять, собирается ли библиотека на минимальной поддерживаемой версии (MSRV). Чтобы сменить набор по умолчанию, выполните `rustup default nightly`. Для одного каталога работает `rustup override set nightly`; привязка хранится в настройках rustup на вашей машине и в репозиторий не попадает.

## rust-toolchain.toml

Чтобы все разработчики и CI собирали проект одной версией, положите в корень проекта файл `rust-toolchain.toml`:

```toml
[toolchain]
channel = "1.85.0"
components = ["rustfmt", "clippy"]
targets = ["wasm32-unknown-unknown"]
```

Когда в каталоге есть такой файл, rustup сам устанавливает указанный набор при первом вызове `cargo` и использует его. Порядок приоритета: `cargo +набор`, затем переменная `RUSTUP_TOOLCHAIN`, затем `override`, затем `rust-toolchain.toml`, затем набор по умолчанию.

Закрепляйте версию в приложениях, где важна воспроизводимость. В библиотеках обычно не закрепляют, а указывают в `Cargo.toml` минимальную версию полем `rust-version`.

## Компоненты

Компонент — часть набора, которую можно поставить отдельно. Минимальная установка содержит только `rustc`, `cargo` и `rust-std`:

```console
$ rustup component list --installed
cargo-x86_64-pc-windows-msvc
rust-std-x86_64-pc-windows-msvc
rustc-x86_64-pc-windows-msvc
```

Часто нужные компоненты:

| Компонент | Зачем |
|---|---|
| `rustfmt` | форматирование кода, `cargo fmt` |
| `clippy` | дополнительные проверки, `cargo clippy` |
| `rust-src` | исходники стандартной библиотеки для rust-analyzer и сборки std |
| `rust-analyzer` | языковой сервер для редакторов без встроенной загрузки |
| `llvm-tools` | профилирование покрытия и работа с объектными файлами |
| `miri` (nightly) | интерпретатор для поиска неопределённого поведения |

Устанавливаются они командой `rustup component add rustfmt clippy`.

## Целевые платформы

Чтобы собрать программу для другой платформы, нужна стандартная библиотека под эту платформу:

```console
$ rustup target add wasm32-unknown-unknown
$ cargo build --target wasm32-unknown-unknown
```

Для некоторых платформ нужен ещё и компоновщик этой платформы. Подробно об этом урок «Кросс-компиляция» в главе [«Cargo и экосистема»](../12-CARGO-AND-ECOSYSTEM/README.md).

## Nightly: когда он нужен

Nightly нужен для нестабильных возможностей (`#![feature(...)]`), для Miri и для некоторых флагов компилятора вроде `-Z`. Для обычной разработки достаточно stable. Если нужна возможность nightly, ставьте конкретную дату, например `nightly-2026-11-01`: nightly меняется каждый день, и сборка, прошедшая сегодня, завтра может упасть.

## Типичные ошибки

Включить `rustup default nightly` ради одного эксперимента и забыть. Через месяц код, работающий у вас, не собирается у коллег на stable. Используйте `cargo +nightly` для разовых команд.

Получить `error: 'cargo-clippy' is not installed` и решить, что Clippy нужно скачивать отдельно. Он ставится одной командой: `rustup component add clippy`.

Закрепить в `rust-toolchain.toml` версию и забыть её обновлять. Через год проект собирается старым компилятором, а новые версии зависимостей требуют более свежий. Обновляйте закреплённую версию вместе с зависимостями.

## Упражнения

1. Установите компоненты `rustfmt` и `clippy` и проверьте их командой `rustup component list --installed`.
2. Создайте `rust-toolchain.toml` с `channel = "stable"` и выполните `rustup show` в каталоге проекта. Что изменилось в строке active because?
3. Соберите проект командой `cargo +1.80.0 check`. Если проект использует новые возможности, какую ошибку выдаст старый компилятор?

## Источники

- [The rustup book: Toolchains](https://rust-lang.github.io/rustup/concepts/toolchains.html)
- [The rustup book: Overrides](https://rust-lang.github.io/rustup/overrides.html)
- [The rustup book: Components](https://rust-lang.github.io/rustup/concepts/components.html)
