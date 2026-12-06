---
id: traits
type: lesson
title: "Трейты"
level: beginner
status: review
prerequisites: [generics, methods-and-impl]
edition: 2024
---

# Трейты

Трейт описывает набор методов, которые тип обещает предоставить. `Display` обещает, что значение можно отформатировать для человека, `Iterator` — что из значения можно доставать элементы по одному. Функция, которая принимает «любой тип с `Display`», работает и с числами, и с вашими структурами.

## Что вы узнаете

- Объявить трейт и реализовать его для своих типов.
- Дать методу реализацию по умолчанию.
- Принимать в функции любой тип, реализующий трейт: `impl Trait` и обобщённый параметр.
- Возвращать `impl Trait`.

## Объявление и реализация

```rust
trait Shape {
    fn area(&self) -> f64;
    fn name(&self) -> String {
        String::from("фигура")
    }
}

struct Circle {
    r: f64,
}

struct Rect {
    w: f64,
    h: f64,
}

impl Shape for Circle {
    fn area(&self) -> f64 {
        std::f64::consts::PI * self.r * self.r
    }
    fn name(&self) -> String {
        format!("круг r={}", self.r)
    }
}

impl Shape for Rect {
    fn area(&self) -> f64 {
        self.w * self.h
    }
}

fn describe(s: &impl Shape) -> String {
    format!("{}: {:.2}", s.name(), s.area())
}

println!("{}", describe(&Circle { r: 1.0 }));
println!("{}", describe(&Rect { w: 2.0, h: 3.5 }));
```

```output
круг r=1: 3.14
фигура: 7.00
```

`Rect` не реализует `name`, поэтому использует версию по умолчанию. Метод по умолчанию может вызывать другие методы трейта, даже те, у которых нет реализации: к моменту вызова тип обязан их предоставить.

## Трейт как параметр

`&impl Shape` — короткая запись для обобщённого параметра с ограничением. Эти две сигнатуры эквивалентны:

```rust
trait Shape {
    fn area(&self) -> f64;
}

fn total_a(a: &impl Shape, b: &impl Shape) -> f64 {
    a.area() + b.area()
}

fn total_b<T: Shape, U: Shape>(a: &T, b: &U) -> f64 {
    a.area() + b.area()
}
```

Полная форма нужна, когда два параметра должны иметь один и тот же тип (`fn same<T: Shape>(a: &T, b: &T)`) или когда тип нужно указать при вызове через `::<>`.

## Возврат impl Trait

```rust
fn evens(limit: u32) -> impl Iterator<Item = u32> {
    (0..limit).filter(|n| n % 2 == 0)
}

let v: Vec<u32> = evens(10).collect();
println!("{v:?}");
```

```output
[0, 2, 4, 6, 8]
```

Настоящий тип возвращаемого значения — `Filter<Range<u32>, {замыкание}>`, и написать его по имени нельзя: у замыкания нет имени. `impl Iterator<Item = u32>` говорит вызывающему «это какой-то итератор по `u32`» и скрывает остальное. Функция всё равно возвращает один конкретный тип: вернуть из разных веток разные итераторы не получится (ошибка E0308). Для этого нужны трейт-объекты, о них урок [«Трейт-объекты и dyn»](07-trait-objects.md).

## Реализация чужих трейтов

Чаще всего вы реализуете не свои трейты, а стандартные:

```rust
use std::fmt;

struct Celsius(f64);

impl fmt::Display for Celsius {
    fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        write!(f, "{:.1} °C", self.0)
    }
}

let t = Celsius(21.456);
println!("{t}");
let s = t.to_string();
println!("{}", s.len());
```

```output
21.5 °C
8
```

Реализовав `Display`, тип получает `to_string()` бесплатно: в стандартной библиотеке есть обобщённая реализация `ToString` для всех типов с `Display`. Обобщённые реализации разбирает урок [«GAT, супертрейты и обобщённые реализации»](12-advanced-traits.md).

Строка `"21.5 °C"` занимает 8 байт, а не 7: знак градуса в UTF-8 кодируется двумя байтами.

## Ограничение: правило сироты

Реализовать трейт для типа можно, только если трейт или тип объявлен в вашем крейте. `impl Display for Vec<i32>` не скомпилируется (E0117): ни `Display`, ни `Vec` не ваши. Обходной путь — обернуть чужой тип в свою структуру. Подробности — в уроке [«Когерентность и правило сироты»](11-coherence-and-orphan-rule.md).

## Типичные ошибки

Вызывать метод трейта, не импортировав трейт. Если трейт объявлен в другом модуле, нужен `use module::Shape`, иначе компилятор выдаст E0599 и подскажет, что импортировать.

Делать трейт для одного типа «на будущее». Трейт оправдан, когда реализаций хотя бы две, включая тестовую.

Класть в трейт слишком много методов. Маленькие трейты проще реализовывать и комбинировать: `Read` и `Write` в стандартной библиотеке разделены.

## Упражнения

1. Добавьте в `Shape` метод `perimeter` и реализуйте его для `Circle` и `Rect`.
2. Напишите функцию `fn largest_area(shapes: &[Rect]) -> Option<&Rect>`, а затем сделайте её обобщённой по любому `Shape`.
3. Реализуйте `Display` для `Rect` в формате `2×3.5`.

## Источники

- [The Rust Programming Language, 10.2. Traits](https://doc.rust-lang.org/book/ch10-02-traits.html)
- [Rust by Example: Traits](https://doc.rust-lang.org/rust-by-example/trait.html)
- [The Rust Reference: Traits](https://doc.rust-lang.org/reference/items/traits.html)
