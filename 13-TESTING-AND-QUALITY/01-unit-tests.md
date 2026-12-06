---
id: unit-tests
type: lesson
title: "Модульные тесты"
level: beginner
status: review
prerequisites: [functions, modules-and-paths, panic]
edition: 2024
---

# Модульные тесты

Тест в Rust — функция с атрибутом `#[test]`. `cargo test` собирает отдельный тестовый бинарник, в котором вместо `main` запускаются все такие функции, каждая в своём потоке. Тест считается упавшим, если вызвал панику. Модульные тесты пишут в том же файле, что и код, поэтому они видят приватные функции.

## Что вы узнаете

- Писать тесты в модуле `#[cfg(test)]`.
- Проверять результат макросами `assert!`, `assert_eq!`, `assert_ne!`.
- Тестировать панику и возвращать `Result` из теста.
- Запускать отдельные тесты, пропускать долгие и видеть вывод.

## Модуль с тестами

```rust
/// Превращает заголовок в часть URL: "Hello, World!" -> "hello-world".
pub fn slugify(title: &str) -> String {
    let mut out = String::new();
    let mut dash = false;
    for c in title.chars() {
        if c.is_alphanumeric() {
            out.extend(c.to_lowercase());
            dash = false;
        } else if !dash && !out.is_empty() {
            out.push('-');
            dash = true;
        }
    }
    if out.ends_with('-') {
        out.pop();
    }
    out
}

fn main() {
    println!("{}", slugify("Hello, World!"));
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn lowercases_and_joins_words() {
        assert_eq!(slugify("Hello, World!"), "hello-world");
    }

    #[test]
    fn collapses_separators() {
        assert_eq!(slugify("a  --  b"), "a-b");
    }

    #[test]
    fn keeps_cyrillic() {
        assert_eq!(slugify("Привет, Rust"), "привет-rust");
    }

    #[test]
    fn empty_input_gives_empty_slug() {
        assert!(slugify("!!!").is_empty());
    }

    #[test]
    #[should_panic(expected = "index out of bounds")]
    fn indexing_past_end_panics() {
        let v: Vec<u8> = Vec::new();
        let _ = v[0];
    }

    #[test]
    #[ignore = "долгий тест, запускайте с --ignored"]
    fn huge_input() {
        let s = "ab ".repeat(10_000_000);
        assert!(slugify(&s).len() > 0);
    }
}
```

```output
hello-world
```

`#[cfg(test)]` компилирует модуль только при `cargo test`: в обычной сборке тестов нет, и их зависимости не попадают в бинарник. `use super::*` открывает модулю тестов всё из родительского, включая приватные элементы.

Вывод тестового бинарника для этого файла:

```text
running 6 tests
test tests::huge_input ... ignored, долгий тест, запускайте с --ignored
test tests::collapses_separators ... ok
test tests::empty_input_gives_empty_slug ... ok
test tests::keeps_cyrillic ... ok
test tests::lowercases_and_joins_words ... ok
test tests::indexing_past_end_panics - should panic ... ok

test result: ok. 5 passed; 0 failed; 1 ignored; 0 measured; 0 filtered out; finished in 0.00s
```

Порядок строк меняется от запуска к запуску: тесты идут параллельно.

## Сообщение о провале

Если в `collapses_separators` ожидать `"a--b"`, тест упадёт так:

```text
---- tests::collapses_separators stdout ----

thread 'tests::collapses_separators' (18992) panicked at slug_fail.rs:35:9:
assertion `left == right` failed
  left: "a-b"
 right: "a--b"
```

`assert_eq!` печатает оба значения через `Debug`, поэтому сравниваемые типы должны реализовывать `Debug` и `PartialEq`. Третий аргумент добавляет пояснение: `assert_eq!(got, want, "вход: {input:?}")`. Оно особенно полезно, когда проверки идут в цикле по таблице случаев.

## Тест, возвращающий Result

Внутри теста можно использовать `?`, если тест возвращает `Result`:

```rust
fn parse_port(s: &str) -> Result<u16, std::num::ParseIntError> {
    s.trim().parse()
}

#[test]
fn parses_port_with_spaces() -> Result<(), std::num::ParseIntError> {
    assert_eq!(parse_port(" 8080 ")?, 8080);
    Ok(())
}

fn main() {
    println!("{:?}", parse_port("8080"));
}
```

```output
Ok(8080)
```

Ошибка `Err` из такого теста засчитывается как провал. С `#[should_panic]` такой тест сочетать нельзя.

## Управление запуском

```text
cargo test                         # все тесты
cargo test slugify                 # тесты, в имени которых есть «slugify»
cargo test -- --ignored            # только помеченные #[ignore]
cargo test -- --nocapture          # показывать println! из тестов
cargo test -- --test-threads=1     # последовательно
cargo test --lib                   # только модульные тесты библиотеки
```

Аргументы после `--` получает тестовый бинарник, а не Cargo. По умолчанию вывод `println!` из прошедших тестов скрывается; из упавших — показывается.

## Типичные ошибки

Тесты, зависящие друг от друга через общий файл или глобальное состояние. Они проходят по одному и падают вместе, потому что запускаются параллельно. Используйте временные каталоги с уникальными именами или отдельное состояние на тест.

`#[should_panic]` без `expected`. Тест пройдёт от любой паники, в том числе от совсем другой ошибки. Указывайте часть сообщения.

Тестировать приватные детали, которые меняются при каждом рефакторинге. Модульный тест удобен для сложной внутренней функции, но основное поведение проверяйте через публичный API.

## Упражнения

1. Напишите функцию `is_palindrome(&str) -> bool`, игнорирующую регистр и пробелы, и пять тестов к ней, включая пустую строку и кириллицу.
2. Сделайте один тест упавшим и разберите сообщение `assert_eq!`. Добавьте третий аргумент с пояснением.
3. Перепишите тест с `unwrap()` на тест, возвращающий `Result`.

## Источники

- [The Rust Programming Language, 11.1. How to Write Tests](https://doc.rust-lang.org/book/ch11-01-writing-tests.html)
- [The Rust Programming Language, 11.2. Controlling How Tests Are Run](https://doc.rust-lang.org/book/ch11-02-running-tests.html)
- [The Rust Reference: Testing attributes](https://doc.rust-lang.org/reference/attributes/testing.html)
