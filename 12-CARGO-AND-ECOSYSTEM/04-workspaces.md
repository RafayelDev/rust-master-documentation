---
id: workspaces
type: lesson
title: "Рабочие пространства"
level: intermediate
status: review
prerequisites: [packages-and-crates, dependencies-and-semver]
edition: 2024
---

# Рабочие пространства

Рабочее пространство (workspace) объединяет несколько пакетов с общим `Cargo.lock` и общей папкой `target/`. Зависимость, которую используют пять крейтов, собирается один раз, а `cargo test` в корне проверяет всё сразу. Так устроены почти все крупные проекты на Rust: сам `rustc`, Tokio, Bevy.

## Что вы узнаете

- Создавать workspace с несколькими пакетами.
- Наследовать версии зависимостей и метаданные из корня.
- Запускать команды для одного пакета или для всех.
- Решать, когда разбивать проект на крейты.

## Структура

```text
shop/
├── Cargo.toml          # корень рабочего пространства
├── Cargo.lock          # один на всё пространство
├── target/             # одна папка сборки
└── crates/
    ├── shop-core/      # доменная логика, без ввода-вывода
    ├── shop-db/        # хранение, зависит от shop-core
    └── shop-api/       # HTTP-сервер, зависит от обоих
```

Корневой `Cargo.toml`:

```toml
[workspace]
resolver = "3"
members = ["crates/*"]

[workspace.package]
edition = "2024"
license = "MIT OR Apache-2.0"
rust-version = "1.85"

[workspace.dependencies]
serde = { version = "1", features = ["derive"] }
tokio = { version = "1", features = ["rt-multi-thread", "macros"] }
shop-core = { path = "crates/shop-core" }

[workspace.lints.rust]
unsafe_code = "forbid"
```

`crates/shop-db/Cargo.toml` наследует настройки:

```toml
[package]
name = "shop-db"
version = "0.1.0"
edition.workspace = true
license.workspace = true

[dependencies]
shop-core.workspace = true
serde.workspace = true

[lints]
workspace = true
```

Версия `serde` записана в одном месте. Пакет может добавить features поверх наследованных: `serde = { workspace = true, features = ["rc"] }`.

## Команды

```text
cargo build                     # все пакеты (или default-members)
cargo test -p shop-core         # один пакет
cargo run -p shop-api           # исполняемый файл из конкретного пакета
cargo test --workspace          # все, даже если корень сам является пакетом
cargo check --workspace --exclude shop-api
```

Если корневой `Cargo.toml` содержит ещё и `[package]`, workspace называется корневым пакетом, и команды без `-p` применяются к нему. `default-members = ["crates/shop-api"]` задаёт пакеты для команд без флагов.

## Зачем делить на крейты

Разделение на крейты имеет смысл, когда граница уже есть в архитектуре:

- Видимость. `pub(crate)` прячет детали внутри крейта, и `shop-api` физически не может обратиться к внутренностям `shop-db`.
- Скорость сборки. Крейт — единица компиляции. Изменение в `shop-api` не перекомпилирует `shop-core`, а независимые крейты собираются параллельно.
- Зависимости. `shop-core` без Tokio и драйверов БД проще тестировать и переиспользовать.

Обратная сторона: каждый новый крейт добавляет `Cargo.toml`, публичный API и время на линковку. Пять крейтов по сто строк хуже одного на пятьсот.

## Типичные ошибки

Указывать версии зависимостей в каждом пакете отдельно. Через полгода `serde` встречается в трёх версиях требований, а `cargo update` ведёт себя непредсказуемо. Держите версии в `[workspace.dependencies]`.

Делать циклическую зависимость между крейтами. Cargo её не разрешит; обычно это знак, что общий тип нужно вынести в третий крейт.

Забывать `resolver`. В workspace он задаётся в корне. Для редакции 2024 по умолчанию действует resolver 3, но в виртуальном workspace (без `[package]`) его нужно указать явно, иначе Cargo выдаст предупреждение.

## Упражнения

1. Разделите свой проект на `-core` и бинарный крейт в одном workspace.
2. Переведите все общие зависимости в `[workspace.dependencies]`.
3. Измените файл в бинарном крейте и посмотрите в выводе `cargo build`, какие крейты перекомпилировались.

## Источники

- [The Cargo Book: Workspaces](https://doc.rust-lang.org/cargo/reference/workspaces.html)
- [The Rust Programming Language, 14.3. Cargo Workspaces](https://doc.rust-lang.org/book/ch14-03-cargo-workspaces.html)
- [The Cargo Book: Dependency Resolution](https://doc.rust-lang.org/cargo/reference/resolver.html)
