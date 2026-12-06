---
id: rustfmt-and-clippy
type: lesson
title: "rustfmt и Clippy"
level: beginner
status: review
prerequisites: [first-project, toolchains-and-components]
edition: 2024
---

# rustfmt и Clippy

В проектах на Rust не спорят о расстановке скобок: код форматирует rustfmt, и его стиль принят почти везде. Clippy — набор из сотен дополнительных проверок (линтов), которые находят ошибки, лишний код и места, где есть более идиоматичная запись. Оба инструмента ставятся компонентами rustup: `rustup component add rustfmt clippy`.

## Что вы узнаете

- Отформатировать проект и проверить форматирование в CI.
- Запустить Clippy, прочитать его замечание и решить, исправлять или отключать.
- Настроить уровни линтов для всего проекта в `Cargo.toml`.

## rustfmt

`cargo fmt` форматирует все файлы пакета на месте. `cargo fmt --check` ничего не меняет, а печатает разницу и завершается с ошибкой, если код отформатирован не так. Эту команду ставят в CI.

Настройки хранятся в `rustfmt.toml` в корне проекта. Большинство проектов обходится без него или меняет одну-две опции:

```toml
max_width = 100
edition = "2024"
```

Если фрагмент нужно оставить как есть, например таблицу чисел, выровненную вручную, пометьте его атрибутом:

```rust
#[rustfmt::skip]
const KERNEL: [[i32; 3]; 3] = [
    [ 0, -1,  0],
    [-1,  4, -1],
    [ 0, -1,  0],
];
println!("{}", KERNEL[1][1]);
```

```output
4
```

## Clippy

`cargo clippy` компилирует проект и применяет к нему линты Clippy. Вот функция, к которой у Clippy два замечания:

```rust
fn describe(items: &Vec<String>) -> String {
    if items.len() == 0 {
        return String::from("пусто");
    }
    items.join(", ")
}

println!("{}", describe(&vec!["a".to_string(), "b".to_string()]));
```

```output
a, b
```

Код компилируется и работает. Clippy отмечает:

- `clippy::ptr_arg`: параметр `&Vec<String>` лучше заменить на `&[String]`. Срез принимает и вектор, и массив, и часть вектора.
- `clippy::len_zero`: вместо `items.len() == 0` пишут `items.is_empty()`.

У каждого замечания есть ссылка на описание линта в [списке линтов Clippy](https://rust-lang.github.io/rust-clippy/master/index.html) с объяснением, почему это плохо, и примером. Часть замечаний Clippy умеет исправлять сам: `cargo clippy --fix`.

Линты разбиты на группы. По умолчанию включены `correctness` (почти наверняка ошибка), `suspicious`, `style`, `complexity` и `perf`. Группы `pedantic`, `nursery` и `restriction` выключены: в них линты строже или спорнее, и включают их точечно.

## Уровни линтов в Cargo.toml

Уровни линтов для всего пакета задаются в таблице `[lints]`:

```toml
[lints.rust]
unsafe_code = "forbid"

[lints.clippy]
pedantic = { level = "warn", priority = -1 }
module_name_repetitions = "allow"
```

`priority = -1` у группы нужен, чтобы отдельный линт из этой группы можно было переопределить строкой ниже. В рабочем пространстве таблицу пишут один раз в `[workspace.lints]`, а в пакетах ставят `lints.workspace = true`.

Отключить линт в одном месте можно атрибутом. Обязательно объясните причину: через полгода никто не вспомнит, зачем он здесь.

```rust
#[allow(clippy::too_many_arguments, reason = "повторяет сигнатуру функции из C API")]
fn draw(x: i32, y: i32, w: i32, h: i32, r: u8, g: u8, b: u8, a: u8) -> i32 {
    x + y + w + h + i32::from(r) + i32::from(g) + i32::from(b) + i32::from(a)
}
println!("{}", draw(1, 1, 1, 1, 1, 1, 1, 1));
```

```output
8
```

Поле `reason` поддерживается в атрибутах `allow`, `warn`, `deny` и `expect` начиная с Rust 1.81. Атрибут `#[expect(...)]` из той же версии работает как `allow`, но сам выдаёт предупреждение, если линт перестал срабатывать, и устаревшие отключения не копятся.

## Типичные ошибки

Отключать линт атрибутом на весь крейт (`#![allow(clippy::...)]`), чтобы не разбираться с одним местом. Отключайте на уровне функции или выражения.

Включать группу `restriction` целиком. Её линты противоречат друг другу; например, одни требуют явный `return`, а другие запрещают его. Выбирайте отдельные линты.

Не запускать `cargo fmt --check` в CI. Тогда в репозиторий попадает неотформатированный код, и следующий коммит, прошедший через `cargo fmt`, смешивает форматирование с реальными изменениями.

## Упражнения

1. Испортите форматирование файла (лишние пробелы, всё в одну строку) и выполните `cargo fmt --check`, а затем `cargo fmt`.
2. Исправьте функцию `describe` по обоим замечаниям Clippy. Убедитесь, что `cargo clippy` больше ничего не сообщает.
3. Включите в `Cargo.toml` группу `pedantic` и запустите Clippy на своём проекте. Какие замечания вы бы исправили, а какие отключили бы?

## Источники

- [rustfmt: Configuring Rustfmt](https://rust-lang.github.io/rustfmt/)
- [Clippy documentation](https://doc.rust-lang.org/clippy/)
- [Clippy lints list](https://rust-lang.github.io/rust-clippy/master/index.html)
- [The Cargo Book: lints](https://doc.rust-lang.org/cargo/reference/manifest.html#the-lints-section)
