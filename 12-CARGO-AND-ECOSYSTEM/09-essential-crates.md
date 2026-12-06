---
id: essential-crates
type: lesson
title: "Обзор основных крейтов"
level: beginner
status: review
prerequisites: [dependencies-and-semver]
edition: 2024
---

# Обзор основных крейтов

Стандартная библиотека Rust намеренно небольшая: в ней нет JSON, HTTP, регулярных выражений и генератора случайных чисел. Эти задачи решают крейты, которые сообщество давно выбрало как стандарт де-факто. Таблица ниже — отправная точка, а не исчерпывающий каталог: перед добавлением зависимости проверьте её активность и лицензию.

## Что вы узнаете

- Знать крейты, которые встречаются почти в каждом проекте.
- Понимать, какой крейт выбрать для типовой задачи.
- Оценивать зависимость перед добавлением.

## Карта по задачам

| Задача | Крейт | Урок |
|---|---|---|
| Сериализация (JSON, TOML, YAML) | `serde`, `serde_json`, `toml` | [Serde](../16-SPECIALIZATIONS/backend/01-serde.md) |
| Ошибки в библиотеке | `thiserror` | [thiserror и anyhow](../06-ERROR-HANDLING/05-thiserror-and-anyhow.md) |
| Ошибки в приложении | `anyhow`, `eyre` | [thiserror и anyhow](../06-ERROR-HANDLING/05-thiserror-and-anyhow.md) |
| Аргументы командной строки | `clap` | [CLI с clap](../16-SPECIALIZATIONS/systems/01-cli-with-clap.md) |
| Асинхронный рантайм | `tokio` | [Tokio](../10-CONCURRENCY-AND-ASYNC/10-tokio.md) |
| HTTP-клиент | `reqwest` | — |
| HTTP-сервер | `axum` | [HTTP с axum](../16-SPECIALIZATIONS/backend/02-http-with-axum.md) |
| Логи и трассировка | `tracing`, `tracing-subscriber` | [tracing](../16-SPECIALIZATIONS/backend/04-observability-with-tracing.md) |
| Параллельные итераторы | `rayon` | [Rayon](../10-CONCURRENCY-AND-ASYNC/07-rayon.md) |
| Регулярные выражения | `regex` | — |
| Случайные числа | `rand` | — |
| Дата и время | `chrono`, `time`, `jiff` | — |
| Уникальные идентификаторы | `uuid` | — |
| Базы данных | `sqlx`, `diesel`, `rusqlite` | [sqlx](../16-SPECIALIZATIONS/backend/03-databases-with-sqlx.md) |
| Тестирование свойств | `proptest` | [proptest](../13-TESTING-AND-QUALITY/04-property-testing.md) |
| Бенчмарки | `criterion` | [criterion](../13-TESTING-AND-QUALITY/06-benchmarks.md) |
| Байтовые буферы | `bytes` | — |
| Ленивая инициализация | `std::sync::LazyLock` (std) | — |

Последняя строка — пример того, как крейты переходят в стандартную библиотеку. `lazy_static` и `once_cell` были обязательными зависимостями; с Rust 1.80 их заменяют `LazyLock` и `OnceLock` из `std`.

```rust
use std::collections::HashMap;
use std::sync::LazyLock;

static UNITS: LazyLock<HashMap<&'static str, u64>> = LazyLock::new(|| {
    println!("инициализация");
    HashMap::from([("KB", 1 << 10), ("MB", 1 << 20), ("GB", 1 << 30)])
});

println!("старт");
println!("{}", UNITS["MB"]);
println!("{}", UNITS["KB"]);
```

```output
старт
инициализация
1048576
1024
```

Таблица заполняется при первом обращении и ровно один раз, даже если обращаются несколько потоков.

## Как оценить зависимость

Перед `cargo add` полезно ответить на несколько вопросов:

- Когда был последний выпуск и как быстро отвечают на issues? Крейт без обновлений три года может быть законченным, а может быть заброшенным; это видно по открытым ошибкам.
- Сколько зависимостей он тянет? `cargo tree -p имя` после добавления покажет полное дерево.
- Есть ли `unsafe` и как он обоснован? Для крейтов, работающих с сетью или разбором данных, это важно.
- Какая лицензия? `cargo deny check licenses` проверяет все зависимости по списку разрешённых.

Найти крейты помогают [crates.io](https://crates.io), [lib.rs](https://lib.rs) с категориями и рейтингами, и [blessed.rs](https://blessed.rs) — список рекомендуемых крейтов от сообщества.

## Типичные ошибки

Добавлять крейт ради одной функции, которую можно написать в десять строк. Каждая зависимость — код, который вы не читали, и время компиляции.

Тащить устаревшие крейты по старым статьям: `lazy_static` вместо `LazyLock`, `failure` вместо `thiserror`, `structopt` вместо `clap` с derive.

Включать `features = ["full"]` по привычке. У Tokio это заметно увеличивает время сборки; включайте только нужное.

## Упражнения

1. Выполните `cargo tree --depth 1` в своём проекте и для каждой прямой зависимости найдите её назначение в таблице выше.
2. Замените `lazy_static` или `once_cell` в старом коде на `LazyLock`.
3. Выберите библиотеку для работы с датами из трёх в таблице и обоснуйте выбор по критериям из раздела про оценку.

## Источники

- [crates.io](https://crates.io)
- [std::sync::LazyLock](https://doc.rust-lang.org/std/sync/struct.LazyLock.html)
- [The Cargo Book: `cargo tree`](https://doc.rust-lang.org/cargo/commands/cargo-tree.html)
