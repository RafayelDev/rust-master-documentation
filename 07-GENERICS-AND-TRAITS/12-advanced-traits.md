---
id: advanced-traits
type: lesson
title: "GAT, супертрейты и обобщённые реализации"
level: advanced
status: review
prerequisites: [associated-items, trait-objects, coherence-and-orphan-rule]
edition: 2024
---

# GAT, супертрейты и обобщённые реализации

Три механизма из этого урока встречаются в коде библиотек чаще, чем в прикладном. Супертрейт требует, чтобы реализующий тип реализовал ещё и другой трейт. Обобщённая реализация даёт трейт сразу всем типам, которые удовлетворяют условию. Обобщённый ассоциированный тип (GAT) позволяет ассоциированному типу зависеть от времени жизни или типа, например от заимствования `&self`.

## Что вы узнаете

- Объявлять супертрейты и вызывать их методы из методов по умолчанию.
- Писать обобщённые реализации вида `impl<T: A> B for T`.
- Различать одноимённые методы разных трейтов с помощью полного синтаксиса.
- Понимать, какую задачу решают GAT, на примере «одалживающего итератора».

## Супертрейты

```rust
use std::fmt::{self, Display};

trait Entity: Display {
    fn id(&self) -> u64;

    fn log_line(&self) -> String {
        format!("[{}] {}", self.id(), self)
    }
}

struct Order {
    id: u64,
    total: u32,
}

impl Display for Order {
    fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        write!(f, "заказ на {} ₽", self.total)
    }
}

impl Entity for Order {
    fn id(&self) -> u64 {
        self.id
    }
}

println!("{}", Order { id: 17, total: 2400 }.log_line());
```

```output
[17] заказ на 2400 ₽
```

`trait Entity: Display` означает «чтобы реализовать `Entity`, тип обязан реализовать `Display`». Поэтому `log_line` может форматировать `self` через `{}`. Это не наследование: `Order` реализует два независимых трейта, просто один требует другой.

## Обобщённые реализации

```rust
trait Shout {
    fn shout(&self) -> String;
}

impl<T: AsRef<str>> Shout for T {
    fn shout(&self) -> String {
        format!("{}!", self.as_ref().to_uppercase())
    }
}

println!("{}", "привет".shout());
println!("{}", String::from("стоп").shout());
```

```output
ПРИВЕТ!
СТОП!
```

`impl<T: AsRef<str>> Shout for T` реализует `Shout` для каждого типа с `AsRef<str>`, включая те, что появятся позже. Стандартная библиотека полна таких реализаций: `ToString` для всех `T: Display`, `Into<U>` для всех `T`, где `U: From<T>`. Ограничение — когерентность: после такой реализации нельзя добавить отдельную реализацию `Shout` для типа, который подходит под условие.

## Одноимённые методы

Если тип реализует два трейта с методом одного имени, вызов `x.name()` неоднозначен. Помогает полный синтаксис:

```rust
trait Pilot {
    fn name() -> &'static str;
    fn greet(&self) -> String {
        format!("говорит капитан {}", Self::name())
    }
}

trait Wizard {
    fn name() -> &'static str;
}

struct Person;

impl Pilot for Person {
    fn name() -> &'static str {
        "Орлов"
    }
}

impl Wizard for Person {
    fn name() -> &'static str {
        "Мерлин"
    }
}

println!("{}", <Person as Pilot>::name());
println!("{}", <Person as Wizard>::name());
println!("{}", Person.greet());
```

```output
Орлов
Мерлин
говорит капитан Орлов
```

Для методов с `self` хватает `Pilot::greet(&p)`. Для функций без `self` компилятор не знает, какой тип имеется в виду, и нужна форма `<Type as Trait>::function()`.

## Обобщённые ассоциированные типы

Обычный `Iterator` не может вернуть элемент, который заимствует сам итератор: `type Item` не знает о времени жизни вызова `next(&mut self)`. GAT добавляет ассоциированному типу параметр:

```rust
trait LendingIterator {
    type Item<'a>
    where
        Self: 'a;

    fn next(&mut self) -> Option<Self::Item<'_>>;
}

struct Windows {
    data: Vec<i32>,
    pos: usize,
    size: usize,
}

impl LendingIterator for Windows {
    type Item<'a> = &'a mut [i32];

    fn next(&mut self) -> Option<&mut [i32]> {
        let start = self.pos;
        let end = start + self.size;
        if end > self.data.len() {
            return None;
        }
        self.pos += 1;
        Some(&mut self.data[start..end])
    }
}

let mut w = Windows { data: vec![1, 2, 3, 4], pos: 0, size: 2 };
while let Some(win) = w.next() {
    win[1] += win[0];
}
println!("{:?}", w.data);
```

```output
[1, 3, 6, 10]
```

Каждое окно — изменяемое заимствование `data`, которое живёт до следующего вызова `next`. Окна перекрываются, поэтому стандартный `Iterator` такого дать не может: он позволяет держать несколько элементов одновременно. `type Item<'a> where Self: 'a` связывает время жизни элемента с заимствованием итератора. Цена — `LendingIterator` не работает с `for` и адаптерами стандартной библиотеки; цикл пишется через `while let`.

## Типичные ошибки

Строить иерархии супертрейтов по образцу наследования классов. Если трейту нужен метод другого трейта только в одной функции, достаточно ограничения на этой функции.

Добавлять обобщённую реализацию в библиотеку, не подумав о пользователях: они больше не смогут реализовать трейт для своих типов, которые подходят под условие.

Тянуться к GAT, когда хватает обычного ассоциированного типа. GAT нужен, только если тип результата зависит от времени жизни или параметра конкретного вызова.

## Упражнения

1. Добавьте супертрейт `Debug` к `Entity` и метод по умолчанию `fn dump(&self) -> String`.
2. Напишите обобщённую реализацию трейта `Describe` для всех `T: Display`, а затем попробуйте добавить отдельную реализацию для `i32` и прочитайте ошибку.
3. Реализуйте `LendingIterator` для разбиения строки на строки с изменяемым доступом к каждой (`&mut str`).

## Источники

- [The Rust Programming Language, 20.2. Advanced Traits](https://doc.rust-lang.org/book/ch20-02-advanced-traits.html)
- [The Rust Reference: Supertraits](https://doc.rust-lang.org/reference/items/traits.html#supertraits)
- [Rust Blog: Generic associated types to be stable in Rust 1.65](https://blog.rust-lang.org/2022/10/28/gats-stabilization.html)
- [`std::string::ToString`](https://doc.rust-lang.org/std/string/trait.ToString.html)
