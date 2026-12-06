---
id: cargo-features
type: lesson
title: "Features в Cargo"
level: intermediate
status: review
prerequisites: [dependencies-and-semver]
edition: 2024
---

# Features в Cargo

Feature — именованный флаг, который включает часть кода крейта и, возможно, дополнительные зависимости. Так библиотека для работы с датами может не тянуть `serde`, пока он не нужен, а HTTP-клиент — собираться без TLS. Пользователь выбирает features в своём `Cargo.toml`, а код крейта проверяет их через `#[cfg(feature = "...")]`.

## Что вы узнаете

- Объявлять features и опциональные зависимости.
- Писать код под `#[cfg(feature = "...")]`.
- Понимать, почему features должны быть аддитивными.
- Проверять сборку с разными наборами features.

## Объявление

```toml
[package]
name = "geo-units"
version = "0.3.0"
edition = "2024"

[dependencies]
serde = { version = "1", features = ["derive"], optional = true }

[features]
default = ["std"]
std = []
serde = ["dep:serde"]
fast-math = []
```

- `default` включается, если пользователь не написал `default-features = false`.
- `std = []` — флаг без зависимостей, только для условной компиляции.
- `serde = ["dep:serde"]` включает опциональную зависимость. Префикс `dep:` нужен, чтобы имя зависимости не превратилось в одноимённую feature автоматически.

Пользователь подключает так:

```toml
[dependencies]
geo-units = { version = "0.3", default-features = false, features = ["serde"] }
```

## Код под feature

```rust
#[derive(Debug, Clone, Copy)]
#[cfg_attr(feature = "serde", derive(serde::Serialize, serde::Deserialize))]
pub struct Meters(pub f64);

impl Meters {
    #[cfg(feature = "fast-math")]
    pub fn sqrt(self) -> f64 {
        // приближённый алгоритм
        self.0.sqrt()
    }

    #[cfg(not(feature = "fast-math"))]
    pub fn sqrt(self) -> f64 {
        self.0.sqrt()
    }
}

let m = Meters(16.0);
println!("{}", m.sqrt());
println!("serde включён: {}", cfg!(feature = "serde"));
```

```output
4
serde включён: false
```

`#[cfg_attr(feature = "serde", ...)]` добавляет атрибут только при включённой feature, поэтому без неё крейт не зависит от `serde`. Макрос `cfg!` возвращает `bool` во время компиляции: удобно для логов и тестов, но обе ветки кода всё равно должны компилироваться.

## Features аддитивны

В одном дереве зависимостей крейт собирается один раз. Если `a` включил у `geo-units` feature `serde`, а `b` — `fast-math`, Cargo соберёт `geo-units` с обеими. Отсюда главное правило: включение feature только добавляет возможности и никогда не ломает код, который работал без неё.

Плохие примеры, которые нарушают это правило:

- две взаимоисключающие features (`backend-openssl` и `backend-rustls`), которые не компилируются вместе;
- feature, которая удаляет публичную функцию;
- feature `no-std`, отключающая стандартную библиотеку. Правильно наоборот: feature `std`, которая её добавляет.

Если взаимоисключение неизбежно, сделайте понятную ошибку компиляции:

<!-- editorial: ignore-reason пример показывает реакцию на сочетание features, которое нельзя включить в одиночном блоке -->

```rust,ignore
#[cfg(all(feature = "backend-openssl", feature = "backend-rustls"))]
compile_error!("включите только один TLS-бэкенд");
```

## Проверка комбинаций

```text
cargo build --no-default-features
cargo build --all-features
cargo test --features serde
cargo tree -e features        # кто включил какую feature
```

В CI полезно собрать хотя бы три варианта: без features по умолчанию, по умолчанию и со всеми. Для полного перебора есть сторонний `cargo-hack` (`cargo hack check --feature-powerset`).

## Типичные ошибки

Добавлять feature на каждую мелочь. Каждая feature удваивает число возможных конфигураций, а проверяются из них обычно две.

Забывать `dep:` и получать неявную feature с именем зависимости, которую пользователи начинают включать напрямую.

Тестировать только с `--all-features`. Код без features ломается незаметно: например, импорт используется только под `#[cfg]` и даёт предупреждение или ошибку в другой конфигурации.

## Упражнения

1. Добавьте в свой крейт feature `serde` с `cfg_attr` для структуры и проверьте сборку с ней и без неё.
2. Выполните `cargo tree -e features -i serde` в большом проекте и найдите, кто включает `serde`.
3. Переделайте feature `no-std` в аддитивную feature `std`.

## Источники

- [The Cargo Book: Features](https://doc.rust-lang.org/cargo/reference/features.html)
- [The Rust Reference: Conditional compilation](https://doc.rust-lang.org/reference/conditional-compilation.html)
