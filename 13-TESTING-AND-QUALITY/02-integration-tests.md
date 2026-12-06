---
id: integration-tests
type: lesson
title: "Интеграционные тесты"
level: beginner
status: review
prerequisites: [unit-tests, packages-and-crates]
edition: 2024
---

# Интеграционные тесты

Файлы в папке `tests/` рядом с `src/` — интеграционные тесты. Каждый такой файл Cargo компилирует как отдельный крейт, который подключает вашу библиотеку так же, как внешний пользователь: видно только публичное API. Если модульный тест проверяет функцию изнутри, интеграционный проверяет, что из публичных частей собирается работающий сценарий.

## Что вы узнаете

- Создавать интеграционные тесты в `tests/`.
- Делить общий код между тестовыми файлами.
- Использовать тестовые данные из файлов.
- Тестировать исполняемые файлы, а не только библиотеку.

## Пример пакета

Библиотека `textstats` считает строки, слова и самые частые слова:

```text
textstats/
├── Cargo.toml
├── src/
│   └── lib.rs
└── tests/
    ├── api.rs            # отдельный тестовый крейт
    ├── common/
    │   └── mod.rs        # общий код, не тестовый крейт
    └── data/
        └── sample.txt
```

`src/lib.rs` (без документации, она разобрана в следующем уроке):

```rust
#[derive(Debug, PartialEq)]
pub struct Stats {
    pub lines: usize,
    pub words: usize,
    pub chars: usize,
}

pub fn count(text: &str) -> Stats {
    Stats {
        lines: text.lines().count(),
        words: text.split_whitespace().count(),
        chars: text.chars().count(),
    }
}

pub fn top_words(text: &str, n: usize) -> Vec<(String, usize)> {
    assert!(n > 0, "n должно быть больше нуля");
    let mut map = std::collections::HashMap::new();
    for w in text.split_whitespace() {
        *map.entry(w.to_lowercase()).or_insert(0) += 1;
    }
    let mut v: Vec<_> = map.into_iter().collect();
    v.sort_by(|a, b| b.1.cmp(&a.1).then(a.0.cmp(&b.0)));
    v.truncate(n);
    v
}
```

`tests/common/mod.rs`:

<!-- editorial: ignore-reason переменная CARGO_MANIFEST_DIR задаётся только при сборке через Cargo -->

```rust,ignore
use std::path::PathBuf;

/// Путь к файлу из tests/data.
pub fn fixture(name: &str) -> PathBuf {
    PathBuf::from(env!("CARGO_MANIFEST_DIR")).join("tests/data").join(name)
}
```

`tests/api.rs`:

<!-- editorial: ignore-reason тестовый крейт подключает библиотеку textstats, которой нет при проверке отдельного блока -->

```rust,ignore
mod common;

use textstats::{count, top_words, Stats};

#[test]
fn counts_fixture_file() {
    let text = std::fs::read_to_string(common::fixture("sample.txt")).unwrap();
    assert_eq!(count(&text), Stats { lines: 3, words: 6, chars: 25 });
}

#[test]
fn top_words_are_sorted_by_frequency() {
    let text = std::fs::read_to_string(common::fixture("sample.txt")).unwrap();
    let top = top_words(&text, 2);
    assert_eq!(top, vec![("три".to_string(), 3), ("два".to_string(), 2)]);
}
```

Содержимое `tests/data/sample.txt` — три строки: «один два три», «два три», «три».

Вывод `cargo test` (пути к бинарникам сокращены):

```text
     Running unittests src\lib.rs (target\debug\...\textstats-4472f325edc6024e.exe)

running 0 tests

test result: ok. 0 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.00s

     Running tests\api.rs (target\debug\...\api-184bad6754436d15.exe)

running 2 tests
test counts_fixture_file ... ok
test top_words_are_sorted_by_frequency ... ok

test result: ok. 2 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.00s
```

Cargo запускает по очереди модульные тесты библиотеки, каждый файл из `tests/` и тесты из документации. Каждая группа — отдельный бинарник.

## Почему common/mod.rs, а не common.rs

Каждый `.rs` файл прямо в `tests/` становится тестовым крейтом. Файл `tests/common.rs` появился бы в выводе как отдельная группа с нулём тестов. Файлы в подпапках крейтами не считаются, поэтому общий код кладут в `tests/common/mod.rs` и подключают через `mod common;` в каждом тестовом файле, где он нужен.

## Пути и данные

`env!("CARGO_MANIFEST_DIR")` — папка с `Cargo.toml` пакета на момент компиляции. Пути от неё работают при любом текущем каталоге, тогда как относительный путь `"tests/data/sample.txt"` зависит от того, откуда запущен `cargo test`.

Если тест создаёт файлы, пишите их во временный каталог: крейт `tempfile` создаёт уникальную папку и удаляет её, когда объект выходит из области видимости. Так параллельные тесты не мешают друг другу.

## Тестирование исполняемого файла

Для пакета с `src/main.rs` Cargo задаёт в интеграционных тестах переменную `CARGO_BIN_EXE_<имя>` с путём к собранному бинарнику:

<!-- editorial: ignore-reason переменная CARGO_BIN_EXE_textstats существует только в интеграционных тестах пакета с исполняемым файлом -->

```rust,ignore
use std::process::Command;

#[test]
fn prints_usage_without_args() {
    let out = Command::new(env!("CARGO_BIN_EXE_textstats")).output().unwrap();
    assert!(!out.status.success());
    assert!(String::from_utf8_lossy(&out.stderr).contains("usage"));
}
```

Для более удобных проверок вывода есть крейты `assert_cmd` и `snapbox`.

## Типичные ошибки

Пытаться писать интеграционные тесты для пакета только с `main.rs`. Тестовый крейт не может импортировать функции из исполняемого крейта; вынесите логику в `lib.rs`.

Класть общий код в `tests/common.rs`. В выводе появится лишняя группа «running 0 tests», а неиспользуемые функции дадут предупреждения в каждом тестовом крейте.

Делать много мелких файлов в `tests/`. Каждый файл линкуется отдельно, и на большом проекте это заметно замедляет `cargo test`. Часто удобнее один `tests/integration/main.rs` с модулями.

## Упражнения

1. Создайте пакет как в примере, добавьте третий тест для пустого файла и запустите `cargo test --test api`.
2. Перенесите `fixture` в `tests/common.rs` и посмотрите, как изменился вывод.
3. Добавьте `src/main.rs`, который печатает статистику файла из аргументов, и тест с `CARGO_BIN_EXE_textstats`.

## Источники

- [The Rust Programming Language, 11.3. Test Organization](https://doc.rust-lang.org/book/ch11-03-test-organization.html)
- [The Cargo Book: Cargo Targets, Integration tests](https://doc.rust-lang.org/cargo/reference/cargo-targets.html#integration-tests)
- [The Cargo Book: Environment variables Cargo sets for crates](https://doc.rust-lang.org/cargo/reference/environment-variables.html#environment-variables-cargo-sets-for-crates)
