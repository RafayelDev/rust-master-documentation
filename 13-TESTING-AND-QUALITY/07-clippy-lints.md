---
id: clippy-lints
type: lesson
title: "Линты Clippy и собственные правила проекта"
level: intermediate
status: review
prerequisites: [rustfmt-and-clippy, workspaces]
edition: 2024
---

# Линты Clippy и собственные правила проекта

В уроке про инструменты Clippy запускался с настройками по умолчанию. В реальном проекте этого мало: нужно решить, какие группы линтов включить, где хранить настройки, как разрешать исключения и как не дать предупреждениям копиться. Этот урок про то, как превратить линты в правила команды.

## Что вы узнаете

- Различать группы линтов Clippy и выбирать нужные.
- Настраивать линты в `Cargo.toml` для пакета и рабочего пространства.
- Оформлять исключения через `#[expect]` с причиной.
- Использовать линты компилятора вместе с Clippy.

## Группы линтов

| Группа | Уровень по умолчанию | Что содержит |
|---|---|---|
| `clippy::correctness` | deny | Почти наверняка ошибка |
| `clippy::suspicious` | warn | Скорее всего ошибка |
| `clippy::style` | warn | Неидиоматичный код |
| `clippy::complexity` | warn | Код можно упростить |
| `clippy::perf` | warn | Лишняя работа |
| `clippy::pedantic` | allow | Строгие правила, бывают ложные срабатывания |
| `clippy::restriction` | allow | Запреты для особых проектов; включать по одному |
| `clippy::nursery` | allow | Новые линты, ещё в доработке |
| `clippy::cargo` | allow | Метаданные `Cargo.toml` |

Группу `restriction` целиком не включают: в ней есть взаимоисключающие правила. Из неё берут отдельные линты, например `clippy::unwrap_used` для кода сервиса или `clippy::print_stdout` для библиотеки.

## Настройка в Cargo.toml

```toml
[workspace.lints.rust]
unsafe_code = "forbid"
missing_docs = "warn"
unused_must_use = "deny"

[workspace.lints.clippy]
pedantic = { level = "warn", priority = -1 }
module_name_repetitions = "allow"
must_use_candidate = "allow"
unwrap_used = "warn"
dbg_macro = "warn"
```

`priority = -1` применяет группу раньше отдельных линтов, поэтому `module_name_repetitions = "allow"` перекрывает `pedantic`. В каждом пакете рабочего пространства настройки подключаются строкой `lints.workspace = true`.

Пороговые значения задаются в `clippy.toml` в корне: например, `too-many-arguments-threshold = 8` или `msrv = "1.85"`, чтобы Clippy не советовал API новее минимальной версии.

## Исключения с причиной

```rust
#![deny(unused_must_use)]

#[must_use = "результат проверки нужно обработать"]
fn validate(port: u16) -> Result<u16, String> {
    if port < 1024 { Err(format!("порт {port} зарезервирован")) } else { Ok(port) }
}

#[expect(clippy::needless_range_loop, reason = "индекс нужен для сообщения об ошибке")]
fn first_negative(v: &[i32]) -> Option<usize> {
    for i in 0..v.len() {
        if v[i] < 0 {
            return Some(i);
        }
    }
    None
}

fn main() {
    let _ = validate(80);
    println!("{:?}", validate(8080));
    println!("{:?}", first_negative(&[3, 1, -4]));
}
```

```output
Ok(8080)
Some(2)
```

`#[expect(...)]` (стабилен с Rust 1.81) отличается от `#[allow(...)]` тем, что сообщает, когда линт перестал срабатывать: исключение не переживёт исправление кода. Параметр `reason` объясняет будущему читателю, зачем оно нужно. Линт `clippy::allow_attributes_without_reason` заставляет писать причину всегда.

Атрибуты линтов Clippy пишутся с префиксом `clippy::`. Компилятор без Clippy их пропускает, поэтому пример выше собирается обычным `rustc`.

## Линты компилятора

Clippy не заменяет предупреждения `rustc`, а дополняет их. Полезные линты компилятора, которые выключены по умолчанию или стоит ужесточить:

- `unused_must_use = "deny"` — проигнорированный `Result` становится ошибкой. Если в примере выше убрать `let _ =`, сборка остановится с сообщением ``unused `Result` that must be used``.
- `unsafe_code = "forbid"` — запрет `unsafe` во всём крейте; `forbid` нельзя снять атрибутом ниже по коду.
- `unreachable_pub` — `pub`, который на деле не виден снаружи крейта.
- `missing_debug_implementations` — публичный тип без `Debug`.

## Как не утонуть в предупреждениях

Включать `pedantic` в старом проекте сразу на всё — получить тысячу предупреждений, которые никто не исправит. Рабочий путь:

1. Включить линт на уровне `warn` и исправить существующие места, или подавить их точечно через `#[expect]`.
2. В CI запускать `cargo clippy --all-targets --all-features -- -D warnings`: новые предупреждения не проходят проверку.
3. Обновляя компилятор, сразу разбирать новые предупреждения, а не откладывать их.

`cargo clippy --fix` исправляет часть замечаний автоматически; после него посмотрите изменения и запустите тесты.

## Типичные ошибки

Писать `#![allow(clippy::all)]`, чтобы «убрать шум». Вместе с шумом пропадают линты `correctness`, которые находят настоящие ошибки.

Ставить `#![deny(warnings)]` в исходном коде библиотеки. Новая версия компилятора добавит предупреждение, и крейт перестанет собираться у пользователей. Ужесточайте предупреждения флагом в CI, а не в коде.

Подавлять линт без причины. Через год никто не вспомнит, почему здесь `allow`, и его побоятся убрать.

## Упражнения

1. Включите `pedantic` в своём проекте, запустите `cargo clippy` и выберите три линта, которые вы отключите, с обоснованием.
2. Замените все `#[allow(...)]` в проекте на `#[expect(..., reason = "...")]` и посмотрите, какие из них больше не нужны.
3. Добавьте `unwrap_used = "warn"` и перепишите найденные места на обработку ошибок или `expect` с понятным сообщением.

## Источники

- [Clippy Documentation](https://doc.rust-lang.org/clippy/)
- [Clippy Lints list](https://rust-lang.github.io/rust-clippy/master/index.html)
- [The Cargo Book: lints](https://doc.rust-lang.org/cargo/reference/manifest.html#the-lints-section)
- [The Rust Reference: Lint check attributes](https://doc.rust-lang.org/reference/attributes/diagnostics.html#lint-check-attributes)
- [The rustc book: Lints](https://doc.rust-lang.org/rustc/lints/index.html)
