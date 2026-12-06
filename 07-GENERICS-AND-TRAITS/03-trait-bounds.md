---
id: trait-bounds
type: lesson
title: "Ограничения трейтов и where"
level: intermediate
status: review
prerequisites: [traits]
edition: 2024
---

# Ограничения трейтов и where

Ограничение `T: Trait` говорит компилятору, что умеет тип `T`, и только это можно делать с его значениями внутри функции. Когда ограничений становится несколько, сигнатура перестаёт помещаться в строку, и их переносят в блок `where`.

## Что вы узнаете

- Объединять ограничения через `+` и выносить их в `where`.
- Ограничивать не только параметры, но и связанные с ними типы.
- Добавлять методы только для тех `T`, которые удовлетворяют ограничению.

## Несколько ограничений

```rust
use std::collections::HashMap;
use std::fmt::Display;
use std::hash::Hash;

fn top<K, V>(counts: &HashMap<K, V>, n: usize) -> Vec<String>
where
    K: Display + Ord,
    V: Display + Ord,
{
    let mut items: Vec<(&K, &V)> = counts.iter().collect();
    items.sort_by(|a, b| b.1.cmp(a.1).then(a.0.cmp(b.0)));
    items.into_iter().take(n).map(|(k, v)| format!("{k}={v}")).collect()
}

fn count<T: Hash + Eq + Clone>(items: &[T]) -> HashMap<T, usize> {
    let mut map = HashMap::new();
    for item in items {
        *map.entry(item.clone()).or_insert(0) += 1;
    }
    map
}

let words = ["да", "нет", "да", "может", "нет", "да"];
println!("{:?}", top(&count(&words), 2));
```

```output
["да=3", "нет=2"]
```

`where` ничего не добавляет к смыслу, он только улучшает читаемость. Короткие ограничения (`T: Hash + Eq + Clone`) удобно писать прямо в угловых скобках, длинные — в `where`.

Каждое ограничение — это требование к вызывающему и разрешение для тела функции. `count` вызывает `clone`, поэтому требует `Clone`; кладёт элементы в `HashMap`, поэтому требует `Hash + Eq`. Лишние ограничения сужают круг типов, с которыми функцию можно вызвать, так что добавляйте только нужные.

## Ограничения на выражения с типами

В `where` слева от двоеточия может стоять не только параметр, но и любой тип, в который параметр входит:

```rust
use std::fmt::Debug;

fn show_all<I>(items: I) -> String
where
    I: IntoIterator,
    I::Item: Debug,
{
    items.into_iter().map(|x| format!("{x:?}")).collect::<Vec<_>>().join(" ")
}

println!("{}", show_all(vec![1, 2, 3]));
println!("{}", show_all(["a", "b"]));
println!("{}", show_all(Some(4.5)));
```

```output
1 2 3
"a" "b"
4.5
```

`I::Item: Debug` ограничивает связанный тип элементов, а не сам итератор. Так функция принимает вектор, массив, `Option` и всё, что превращается в итератор с отлаживаемыми элементами.

## Условные методы

Ограничение на блоке `impl` делает методы доступными только для части типов:

```rust
struct Pair<T> {
    a: T,
    b: T,
}

impl<T> Pair<T> {
    fn swap(self) -> Pair<T> {
        Pair { a: self.b, b: self.a }
    }
}

impl<T: PartialOrd + Copy> Pair<T> {
    fn max(&self) -> T {
        if self.a >= self.b { self.a } else { self.b }
    }
}

let p = Pair { a: 3, b: 8 }.swap();
println!("{} {} {}", p.a, p.b, p.max());

let names = Pair { a: String::from("x"), b: String::from("y") }.swap();
println!("{}", names.a);
```

```output
8 3 8
y
```

У `Pair<String>` есть `swap`, но нет `max`: `String` не реализует `Copy`. Попытка вызвать `names.max()` приведёт к E0599 с пояснением, какое ограничение не выполнено.

## Типичные ошибки

Ставить ограничение на определение структуры: `struct Cache<K: Hash + Eq, V>`. Тогда его придётся повторять в каждом `impl` и в каждой функции, которая упоминает `Cache<K, V>`. Обычно ограничения пишут только в `impl` и функциях, где они нужны.

Требовать `Clone`, когда хватит ссылки. `fn print_all<T: Display>(items: &[T])` не нуждается в `Clone`: элементы можно читать по ссылке.

Писать `T: Ord + PartialOrd + Eq + PartialEq`. `Ord` уже требует остальные три через супертрейты, так что достаточно `T: Ord`.

## Упражнения

1. Напишите `fn dedup_sorted<T: Ord + Clone>(items: &[T]) -> Vec<T>` и проверьте, можно ли обойтись без `Clone`, если вернуть `Vec<&T>`.
2. Перепишите `top` так, чтобы она принимала любой `IntoIterator<Item = (K, V)>`, а не только `HashMap`.
3. Добавьте в `Pair<T>` метод `fn describe(&self) -> String`, доступный только при `T: Display`.

## Источники

- [The Rust Programming Language, 10.2. Traits as Parameters](https://doc.rust-lang.org/book/ch10-02-traits.html#traits-as-parameters)
- [The Rust Reference: Trait and lifetime bounds](https://doc.rust-lang.org/reference/trait-bounds.html)
- [Rust by Example: Where clauses](https://doc.rust-lang.org/rust-by-example/generics/where.html)
