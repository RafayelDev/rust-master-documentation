---
id: coherence-and-orphan-rule
type: lesson
title: "Когерентность и правило сироты"
level: advanced
status: review
prerequisites: [traits, trait-bounds]
edition: 2024
---

# Когерентность и правило сироты

Для каждой пары «трейт и тип» в программе может быть не больше одной реализации. Это свойство называется когерентностью. Оно гарантирует, что `x.to_string()` вызывает одну и ту же функцию, в каком бы крейте ни стоял вызов. Цена — правило сироты: реализовать трейт для типа можно, только если хотя бы один из них ваш.

## Что вы узнаете

- Формулировку правила сироты и почему оно нужно.
- Обходить его с помощью типа-обёртки (newtype).
- Понимать, почему пересекающиеся обобщённые реализации запрещены.

## Правило сироты

`impl Trait for Type` разрешён в крейте, если в нём объявлен `Trait` или `Type`. Упрощённо: «хотя бы что-то должно быть локальным». Точное правило учитывает параметры типа: `impl From<MyType> for Vec<i32>` разрешён, потому что локальный тип стоит среди параметров трейта.

```rust,compile_fail,E0117
use std::fmt;

impl fmt::Display for Vec<i32> {
    fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        write!(f, "{} элементов", self.len())
    }
}
```

Без этого правила два независимых крейта могли бы реализовать `Display for Vec<i32>` по-разному. Программа, которая подключает оба, не смогла бы выбрать между ними, и добавление зависимости ломало бы сборку. Правило сироты делает так, что такая ситуация невозможна в принципе.

## Обёртка

Если нужна чужая реализация для чужого типа, оберните тип в свою структуру:

```rust
use std::fmt;
use std::ops::Deref;

struct Csv(Vec<i32>);

impl fmt::Display for Csv {
    fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        let parts: Vec<String> = self.0.iter().map(|x| x.to_string()).collect();
        write!(f, "{}", parts.join(","))
    }
}

impl Deref for Csv {
    type Target = Vec<i32>;
    fn deref(&self) -> &Vec<i32> {
        &self.0
    }
}

let row = Csv(vec![3, 1, 4]);
println!("{row}");
println!("{} {:?}", row.len(), row.first());
```

```output
3,1,4
3 Some(3)
```

`Csv` — новый локальный тип, и `Display` для него реализовать можно. Во время выполнения обёртка ничего не стоит: на практике у `Csv` то же представление в памяти, что и у `Vec<i32>`, а гарантирует это атрибут `#[repr(transparent)]`.

`Deref` даёт доступ к методам `Vec` через `row.len()`. Пользуйтесь этим осторожно: если обёртка вводится ради инварианта (например, «вектор всегда отсортирован»), `Deref` безопасен, а `DerefMut` позволит этот инвариант сломать.

## Пересекающиеся реализации

Когерентность запрещает и две реализации в одном крейте, если они могут совпасть для какого-то типа:

```rust,compile_fail,E0119
trait Describe {
    fn describe(&self) -> String;
}

impl<T: std::fmt::Debug> Describe for T {
    fn describe(&self) -> String {
        format!("{self:?}")
    }
}

impl Describe for i32 {
    fn describe(&self) -> String {
        format!("число {self}")
    }
}
```

`i32` реализует `Debug`, поэтому подпадает под обе реализации. Механизм, который позволил бы выбрать более конкретную (специализация), разрабатывается, но в стабильной версии его нет. Обходные пути — отказаться от обобщённой реализации или сузить её так, чтобы пересечение стало невозможным.

## Обобщённые реализации и совместимость

Обобщённая реализация `impl<T: Display> MyTrait for T` в публичном крейте занимает место сразу для всех типов с `Display`, включая типы пользователей. Допустим, пользователь уже написал `impl MyTrait for Ticket`, а `Ticket` реализует `Display`. Если такая обобщённая реализация появится в новой версии крейта, его сборка сломается с E0119. Поэтому RFC 1105 относит добавление обобщённых реализаций к изменениям, которые требуют новой мажорной версии.

## Типичные ошибки

Пытаться реализовать `serde::Serialize` для типа из другого крейта. Решение — обёртка или атрибут `#[serde(with = "...")]` на поле.

Писать обёртку без `#[repr(transparent)]` там, где важно, что представление совпадает с внутренним типом, например при передаче через FFI. Обычной обёртке атрибут не нужен.

Делать в библиотеке обобщённую реализацию «для всех T», а потом не иметь возможности добавить частную реализацию для конкретного типа.

## Упражнения

1. Напишите обёртку `SortedVec<T: Ord>`, которая сортирует данные в конструкторе, и реализуйте для неё `Deref<Target = [T]>`.
2. Объясните, почему `impl From<MyType> for String` разрешён, а `impl From<String> for Vec<u8>` — нет.
3. Переделайте пример с `Describe` так, чтобы `i32` получил особое описание без конфликта реализаций.

## Источники

- [The Rust Programming Language, 20.2. Using the Newtype Pattern to Implement External Traits](https://doc.rust-lang.org/book/ch20-02-advanced-traits.html#using-the-newtype-pattern-to-implement-external-traits)
- [The Rust Reference: Orphan rules](https://doc.rust-lang.org/reference/items/implementations.html#orphan-rules)
- [RFC 2451: Re-rebalancing coherence](https://rust-lang.github.io/rfcs/2451-re-rebalancing-coherence.html)
- [RFC 1105: API evolution](https://rust-lang.github.io/rfcs/1105-api-evolution.html)
