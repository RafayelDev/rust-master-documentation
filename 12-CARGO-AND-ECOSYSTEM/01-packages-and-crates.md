---
id: packages-and-crates
type: lesson
title: "Пакеты, крейты и модули"
level: beginner
status: review
prerequisites: [modules-and-paths, first-project]
edition: 2024
---

# Пакеты, крейты и модули

Три слова описывают три уровня организации кода. Модуль — пространство имён внутри файла или папки. Крейт — единица компиляции: одна библиотека или один исполняемый файл. Пакет — то, что описано одним `Cargo.toml`: он может содержать библиотеку, несколько программ, примеры, тесты и бенчмарки. Этот урок разбирает, как Cargo находит все эти части.

## Что вы узнаете

- Различать пакет, крейт и модуль.
- Держать в одном пакете библиотеку и несколько исполняемых файлов.
- Знать стандартную раскладку папок, по которой Cargo находит цели сборки.
- Выносить логику в библиотеку, чтобы её можно было тестировать и переиспользовать.

## Раскладка пакета

```text
inventory/
├── Cargo.toml
├── src/
│   ├── lib.rs          # библиотечный крейт inventory
│   ├── main.rs         # исполняемый файл inventory
│   ├── stock.rs        # модуль inventory::stock
│   └── bin/
│       ├── import.rs   # исполняемый файл import
│       └── report/
│           └── main.rs # исполняемый файл report
├── examples/
│   └── basic.rs        # cargo run --example basic
├── tests/
│   └── api.rs          # интеграционный тест
└── benches/
    └── speed.rs        # cargo bench
```

Cargo находит цели сборки по расположению файлов, без настройки:

| Путь | Цель | Команда |
|---|---|---|
| `src/lib.rs` | Библиотека, не больше одной на пакет | `cargo build --lib` |
| `src/main.rs` | Исполняемый файл с именем пакета | `cargo run` |
| `src/bin/*.rs`, `src/bin/*/main.rs` | Дополнительные исполняемые файлы | `cargo run --bin import` |
| `examples/*.rs` | Примеры | `cargo run --example basic` |
| `tests/*.rs` | Интеграционные тесты | `cargo test` |
| `benches/*.rs` | Бенчмарки | `cargo bench` |

Каждая цель — отдельный крейт. Исполняемые файлы и тесты подключают библиотеку пакета по имени, как внешнюю зависимость: `use inventory::stock::Item;`.

## Библиотека плюс тонкий main

Стандартный приём: вся логика в `lib.rs`, а `main.rs` только разбирает аргументы и вызывает библиотеку.

```rust
mod inventory {
    pub mod stock {
        #[derive(Debug)]
        pub struct Item {
            pub sku: String,
            pub qty: u32,
        }

        pub fn low_stock(items: &[Item], threshold: u32) -> Vec<&str> {
            items.iter().filter(|i| i.qty < threshold).map(|i| i.sku.as_str()).collect()
        }
    }
}

use inventory::stock::{low_stock, Item};

let items = vec![
    Item { sku: "A-1".into(), qty: 3 },
    Item { sku: "B-2".into(), qty: 40 },
];
println!("{:?}", low_stock(&items, 10));
```

```output
["A-1"]
```

Здесь модуль `inventory` объявлен прямо в файле, чтобы пример компилировался отдельно. В пакете это был бы `src/lib.rs` с `pub mod stock;` и файл `src/stock.rs`. Такая структура даёт три преимущества: интеграционные тесты видят ту же библиотеку, что и `main`, логику можно переиспользовать во втором исполняемом файле, а `main.rs` остаётся коротким.

## Явные цели в Cargo.toml

Если раскладка нестандартная, цели описывают явно:

```toml
[lib]
name = "inventory_core"
path = "src/core.rs"

[[bin]]
name = "inv"
path = "src/cli/main.rs"
required-features = ["cli"]
```

`required-features` собирает исполняемый файл только при включённой возможности; это удобно, чтобы пользователи библиотеки не тянули зависимости CLI.

## Типичные ошибки

Писать всю программу в `main.rs`. Интеграционные тесты не могут импортировать функции из исполняемого крейта.

Объявлять `mod stock;` и в `lib.rs`, и в `main.rs`. Файл скомпилируется дважды, в два разных крейта, и типы из них будут несовместимы. В `main.rs` подключайте библиотеку: `use inventory::stock`.

Путать имя пакета с дефисом и имя крейта. Пакет `text-stats` даёт крейт `text_stats`: в путях Rust дефис заменяется подчёркиванием.

## Упражнения

1. Создайте пакет с `lib.rs` и двумя исполняемыми файлами в `src/bin/` и запустите каждый.
2. Перенесите функцию из `main.rs` в библиотеку и напишите для неё интеграционный тест в `tests/`.
3. Добавьте пример в `examples/` и выполните его через `cargo run --example`.

## Источники

- [The Rust Programming Language, 7.1. Packages and Crates](https://doc.rust-lang.org/book/ch07-01-packages-and-crates.html)
- [The Cargo Book: Package Layout](https://doc.rust-lang.org/cargo/guide/project-layout.html)
- [The Cargo Book: Cargo Targets](https://doc.rust-lang.org/cargo/reference/cargo-targets.html)
