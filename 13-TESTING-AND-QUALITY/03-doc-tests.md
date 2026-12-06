---
id: doc-tests
type: lesson
title: "Тесты в документации"
level: beginner
status: review
prerequisites: [rustdoc, integration-tests]
edition: 2024
---

# Тесты в документации

Каждый блок кода в комментарии `///` или `//!` — тест. `cargo test` извлекает такие блоки, оборачивает их в `fn main` и компилирует как отдельную программу, подключившую ваш крейт. Пример в документации, который перестал компилироваться после изменения API, ломает сборку тестов, и устаревшая документация не попадает в выпуск.

## Что вы узнаете

- Писать примеры, которые одновременно служат тестами.
- Использовать атрибуты блоков: `should_panic`, `no_run`, `compile_fail`, `ignore`.
- Прятать подготовку данных и понимать, что видит пользователь.
- Отличать задачу doc-теста от задачи модульного теста.

## Пример

Тот же крейт `textstats`, что в уроке про интеграционные тесты, теперь с документацией:

```rust
//! Подсчёт простой статистики по тексту.

/// Статистика по тексту.
#[derive(Debug, PartialEq)]
pub struct Stats {
    pub lines: usize,
    pub words: usize,
    pub chars: usize,
}

/// Считает строки, слова и символы.
///
/// Символы считаются как `char`, а не байты.
///
/// ```
/// let s = textstats::count("привет мир\nещё строка");
/// assert_eq!(s.lines, 2);
/// assert_eq!(s.words, 4);
/// assert_eq!(s.chars, 21);
/// ```
pub fn count(text: &str) -> Stats {
    Stats {
        lines: text.lines().count(),
        words: text.split_whitespace().count(),
        chars: text.chars().count(),
    }
}

/// Возвращает `n` самых частых слов.
///
/// # Panics
///
/// Паника, если `n == 0`:
///
/// ```should_panic
/// textstats::top_words("a b", 0);
/// ```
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

Секция `Doc-tests` из вывода `cargo test`:

```text
   Doc-tests textstats

running 2 tests
test src\lib.rs - top_words (line 35) - should panic ... ok
test src\lib.rs - count (line 15) ... ok

test result: ok. 2 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.01s

all doctests ran in 0.78s; merged doctests compilation took 0.55s
```

Тест называется по файлу, элементу и строке, где начинается блок. Последняя строка появилась с редакцией 2024: rustdoc объединяет doc-тесты в один бинарник, чтобы не линковать каждый отдельно, и это заметно ускоряет большие наборы.

Пример работает с крейтом снаружи, поэтому пишет `textstats::count`, а не `count`. Приватные функции из doc-теста не видны.

## Атрибуты блока

| Атрибут | Поведение |
|---|---|
| без атрибута | Компилируется и запускается |
| `should_panic` | Должен вызвать панику |
| `no_run` | Только компилируется: сеть, файлы, бесконечный цикл |
| `compile_fail` | Должен не скомпилироваться |
| `ignore` | Не компилируется вообще; лучше избегать |
| `text` | Не Rust, не проверяется |

`compile_fail` удобен, чтобы зафиксировать гарантию типов: например, что значение нельзя использовать после передачи владения. Код ошибки можно уточнить только на nightly, поэтому на стабильном Rust тест пройдёт от любой ошибки компиляции, в том числе от опечатки. Держите такие примеры короткими.

## Скрытые строки и ?

Строки, начинающиеся с `# `, компилируются, но не показываются в HTML. Если пример использует `?`, его нужно обернуть в функцию, возвращающую `Result`:

```text
/// ```
/// # use std::error::Error;
/// # fn main() -> Result<(), Box<dyn Error>> {
/// let stats = textstats::count(&std::fs::read_to_string("notes.txt")?);
/// println!("{} слов", stats.words);
/// # Ok(())
/// # }
/// ```
```

Этот пример читает файл, которого нет при тестировании, поэтому на практике к нему добавляют `no_run`.

Для краткости rustdoc понимает и другой вариант: если последняя строка блока — `Ok::<(), Box<dyn Error>>(())`, обёртку `main` можно не писать.

## Doc-тесты и модульные тесты

Пример в документации показывает пользователю, как вызвать функцию, и проверяет, что этот вызов работает. Граничные случаи, таблицы входов и проверку ошибок держите в модульных тестах: двадцать `assert_eq!` в документации никто не читает.

```text
cargo test --doc              # только doc-тесты
cargo test --doc count        # doc-тесты, в имени которых есть «count»
```

Doc-тесты запускаются только для библиотечных крейтов. Примеры в `main.rs` бинарного крейта не проверяются.

## Типичные ошибки

Ставить `ignore` на пример, потому что он не компилируется. Обычно не хватает `use` или подготовки данных; добавьте их скрытыми строками.

Писать `unwrap()` в примерах для пользователей. Его копируют в рабочий код. Используйте `?` со скрытой обёрткой.

Ждать, что doc-тесты пройдут на бинарном крейте. Вынесите код в `lib.rs`.

## Упражнения

1. Добавьте к функции из своего проекта раздел `# Examples` и запустите `cargo test --doc`.
2. Напишите doc-тест с `compile_fail`, показывающий, что ваш тип нельзя клонировать.
3. Перепишите пример с `unwrap()` на `?` со скрытой обёрткой `main`.

## Источники

- [The rustdoc book: Documentation tests](https://doc.rust-lang.org/rustdoc/write-documentation/documentation-tests.html)
- [The Rust Programming Language, 14.2. Publishing a Crate: Documentation Comments as Tests](https://doc.rust-lang.org/book/ch14-02-publishing-to-crates-io.html#documentation-comments-as-tests)
- [Rust Edition Guide: Rustdoc combined tests](https://doc.rust-lang.org/edition-guide/rust-2024/rustdoc-doctests.html)
