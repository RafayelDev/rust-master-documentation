---
id: rustdoc
type: lesson
title: "Документация с rustdoc"
level: beginner
status: review
prerequisites: [comments-and-doc-comments, packages-and-crates]
edition: 2024
---

# Документация с rustdoc

`cargo doc --open` собирает HTML-документацию по комментариям `///` и `//!` в коде и открывает её в браузере. Это тот же формат, что на docs.rs: каждый опубликованный крейт получает там документацию автоматически. Примеры кода в комментариях к тому же компилируются и запускаются как тесты, поэтому документация не отстаёт от кода.

## Что вы узнаете

- Писать документацию к крейту, модулю и функции.
- Использовать стандартные разделы: Examples, Errors, Panics, Safety.
- Ставить ссылки на типы через intra-doc links.
- Скрывать служебные строки в примерах и проверять полноту документации.

## Комментарий к функции

```rust
/// Разбирает строку вида `"12:30"` в число минут от полуночи.
///
/// Часы от 0 до 23, минуты от 0 до 59. Для разбора длительностей
/// используйте [`parse_duration`].
///
/// # Errors
///
/// Возвращает [`TimeError::Format`], если строка не содержит `:`,
/// и [`TimeError::Range`], если часы или минуты вне диапазона.
///
/// # Examples
///
/// ```
/// # use timekit::{parse_hhmm, TimeError};
/// assert_eq!(parse_hhmm("12:30"), Ok(750));
/// assert_eq!(parse_hhmm("25:00"), Err(TimeError::Range));
/// ```
pub fn parse_hhmm(s: &str) -> Result<u32, TimeError> {
    let (h, m) = s.split_once(':').ok_or(TimeError::Format)?;
    let h: u32 = h.parse().map_err(|_| TimeError::Format)?;
    let m: u32 = m.parse().map_err(|_| TimeError::Format)?;
    if h > 23 || m > 59 {
        return Err(TimeError::Range);
    }
    Ok(h * 60 + m)
}

/// Разбирает длительность вида `"1h30m"`.
pub fn parse_duration(_s: &str) -> Option<u32> {
    None
}

/// Ошибка разбора времени.
#[derive(Debug, PartialEq)]
pub enum TimeError {
    /// Строка не в формате `ЧЧ:ММ`.
    Format,
    /// Значение вне допустимого диапазона.
    Range,
}

fn main() {
    println!("{:?}", parse_hhmm("12:30"));
}
```

```output
Ok(750)
```

Первая строка комментария попадает в списки и поиск, поэтому она должна быть законченной фразой. Дальше — подробности и разделы с заголовками `#`. Их названия устоялись в экосистеме и пишутся по-английски даже в документации на другом языке: так их находят инструменты и читатели.

| Раздел | Когда нужен |
|---|---|
| `# Examples` | Почти всегда |
| `# Errors` | Функция возвращает `Result` |
| `# Panics` | Функция может вызвать панику |
| `# Safety` | Функция `unsafe`: какие условия обязан выполнить вызывающий |

## Ссылки и скрытые строки

Ссылка в квадратных скобках с путём в обратных кавычках, как ``[`TimeError::Format`]``, — intra-doc link. rustdoc сам найдёт элемент и проверит, что он существует; битая ссылка даёт предупреждение `rustdoc::broken_intra_doc_links`.

Строки примера, начинающиеся с `# `, компилируются, но не показываются читателю. Обычно так прячут `use` и подготовку данных. Пример с `?` должен вернуть `Result`, и для этого служит скрытая обёртка:

```text
/// ```
/// # fn main() -> Result<(), Box<dyn std::error::Error>> {
/// let n: u32 = "42".parse()?;
/// # Ok(())
/// # }
/// ```
```

## Документация крейта и модуля

`//!` документирует элемент, внутри которого стоит: в начале `lib.rs` — весь крейт. Там пишут, зачем нужен крейт, короткий пример и обзор модулей. Удобно держать текст в README и подключать его: `#![doc = include_str!("../README.md")]`, тогда примеры из README тоже проверяются.

Полноту документации проверяет линт:

<!-- editorial: ignore-reason внутренний атрибут крейта имеет смысл только в начале lib.rs -->

```rust,ignore
#![warn(missing_docs)]
```

С ним каждый публичный элемент без комментария даёт предупреждение.

## Полезные флаги

```text
cargo doc --open                 # собрать и открыть
cargo doc --no-deps              # без документации зависимостей
cargo test --doc                 # только примеры из документации
cargo doc --document-private-items
```

Чтобы показать в документации элементы, зависящие от features, docs.rs читает `[package.metadata.docs.rs]` в `Cargo.toml`, например `all-features = true`.

## Типичные ошибки

Пересказывать сигнатуру: «Принимает `&str` и возвращает `Result`». Это читатель видит и так. Пишите то, чего не видно из типов: формат входа, граничные случаи, стоимость.

Ставить пример с `ignore` из-за неудобной подготовки данных. Спрячьте подготовку строками `# `, и пример останется проверяемым.

Оставлять ссылки вида `[TimeError]` на элементы, которые потом переименовали. Включите `#![deny(rustdoc::broken_intra_doc_links)]` и запускайте `cargo doc` в CI.

## Упражнения

1. Добавьте `#![warn(missing_docs)]` в свой крейт и закройте все предупреждения.
2. Напишите для функции, возвращающей `Result`, разделы `# Errors` и `# Examples` с примером, использующим `?`.
3. Подключите README к документации крейта через `include_str!` и выполните `cargo test --doc`.

## Источники

- [The rustdoc book](https://doc.rust-lang.org/rustdoc/)
- [The rustdoc book: Documentation tests](https://doc.rust-lang.org/rustdoc/write-documentation/documentation-tests.html)
- [The rustdoc book: Linking to items by name](https://doc.rust-lang.org/rustdoc/write-documentation/linking-to-items-by-name.html)
- [Rust API Guidelines: Documentation](https://rust-lang.github.io/api-guidelines/documentation.html)
