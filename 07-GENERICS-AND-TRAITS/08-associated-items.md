---
id: associated-items
type: lesson
title: "Ассоциированные типы и константы"
level: intermediate
status: review
prerequisites: [traits, trait-bounds]
edition: 2024
---

# Ассоциированные типы и константы

`Iterator` объявляет `type Item`, и каждая реализация выбирает его один раз: у `Chars` это `char`, у `Lines` — `&str`. Это ассоциированный тип. Наряду с ним в трейте можно объявить ассоциированные константы и функции без `self`. Вместе их называют ассоциированными элементами.

## Что вы узнаете

- Объявить ассоциированный тип и отличить его от обобщённого параметра трейта.
- Ограничивать ассоциированный тип в сигнатурах: `I: Iterator<Item = u32>`.
- Объявить ассоциированную константу и использовать её в обобщённом коде.

## Ассоциированный тип

```rust
trait Parser {
    type Output;
    fn parse(&self, input: &str) -> Option<Self::Output>;
}

struct IntParser;
struct ListParser;

impl Parser for IntParser {
    type Output = i64;
    fn parse(&self, input: &str) -> Option<i64> {
        input.trim().parse().ok()
    }
}

impl Parser for ListParser {
    type Output = Vec<String>;
    fn parse(&self, input: &str) -> Option<Vec<String>> {
        Some(input.split(',').map(|s| s.trim().to_string()).collect())
    }
}

fn parse_all<P: Parser>(p: &P, lines: &[&str]) -> Vec<P::Output> {
    lines.iter().filter_map(|l| p.parse(l)).collect()
}

println!("{:?}", parse_all(&IntParser, &["1", "x", " 42 "]));
println!("{:?}", parse_all(&ListParser, &["a, b", "c"]));
```

```output
[1, 42]
[["a", "b"], ["c"]]
```

`P::Output` в сигнатуре `parse_all` означает «тот тип, который выбрала реализация для `P`». Вызывающему не нужно его указывать: он определяется типом парсера.

## Ассоциированный тип или параметр трейта

Сравните с `trait Parser<Output>`. Тогда один тип мог бы реализовать `Parser<i64>` и `Parser<String>` одновременно, и при каждом вызове пришлось бы уточнять, какой из них имеется в виду. Правило выбора:

- у каждого реализующего типа ровно один подходящий выходной тип → ассоциированный тип (`Iterator::Item`, `Deref::Target`);
- тип может реализовать трейт для нескольких аргументов → параметр (`From<T>`, `Add<Rhs>`).

`Add<Rhs>` сочетает оба: `Rhs` — параметр (складывать можно с разными типами), `Output` — ассоциированный тип (для каждого `Rhs` результат один).

## Ограничения на ассоциированный тип

```rust
fn total<I>(items: I) -> u64
where
    I: IntoIterator<Item = u32>,
{
    items.into_iter().map(u64::from).sum()
}

fn longest<I>(items: I) -> usize
where
    I: Iterator,
    I::Item: AsRef<str>,
{
    items.map(|s| s.as_ref().chars().count()).max().unwrap_or(0)
}

println!("{}", total(vec![u32::MAX, 1]));
println!("{}", longest(["кот", "собака"].into_iter()));
```

```output
4294967296
6
```

`Item = u32` требует точного типа. `I::Item: AsRef<str>` требует только, чтобы тип реализовал трейт: подойдут `&str`, `String` и другие.

## Ассоциированные константы

```rust
trait Unit {
    const SYMBOL: &'static str;
    const PER_BASE: f64;

    fn format(value_in_base: f64) -> String {
        format!("{:.2} {}", value_in_base / Self::PER_BASE, Self::SYMBOL)
    }
}

struct Km;
struct Mile;

impl Unit for Km {
    const SYMBOL: &'static str = "км";
    const PER_BASE: f64 = 1000.0;
}

impl Unit for Mile {
    const SYMBOL: &'static str = "mi";
    const PER_BASE: f64 = 1609.344;
}

let meters = 42_195.0;
println!("{}", Km::format(meters));
println!("{}", Mile::format(meters));
println!("{}", u8::MAX);
```

```output
42.20 км
26.22 mi
255
```

`Km` и `Mile` — типы без данных; вся информация в константах. `u8::MAX` — тоже ассоциированная константа, только объявленная прямо в `impl u8`, без трейта. Функция `format` не принимает `self`, поэтому вызывается через тип: `Km::format(...)`.

## Типичные ошибки

Делать трейт обобщённым там, где нужен ассоциированный тип. Признак — в каждом месте использования приходится писать `Parser<i64>`, хотя у типа одна реализация.

Писать `I::Item` без ограничения `I: Iterator`. Компилятор не знает, откуда взять `Item`, и выдаст E0220.

Пытаться использовать ассоциированную константу трейта как длину массива в обобщённом коде: `[u8; T::LEN]`. В стабильной версии это пока не работает; посмотрите урок [«Константные параметры»](10-const-generics.md).

## Упражнения

1. Добавьте `BoolParser` с `Output = bool`, который понимает `да` и `нет`.
2. Добавьте в `Parser` константу `NAME` и выведите её в `parse_all` при ошибке разбора.
3. Напишите `fn sum_lengths<I>(items: I) -> usize`, принимающую итератор по чему угодно, что реализует `AsRef<[u8]>`.

## Источники

- [The Rust Programming Language, 20.2. Associated Types](https://doc.rust-lang.org/book/ch20-02-advanced-traits.html#associated-types)
- [The Rust Reference: Associated items](https://doc.rust-lang.org/reference/items/associated-items.html)
- [Rust by Example: Associated types](https://doc.rust-lang.org/rust-by-example/generics/assoc_items/types.html)
