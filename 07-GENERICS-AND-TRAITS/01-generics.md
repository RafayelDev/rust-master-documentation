---
id: generics
type: lesson
title: "Обобщённые типы"
level: beginner
status: review
prerequisites: [structs, enums, functions]
edition: 2024
---

# Обобщённые типы

Функция, которая ищет наибольший элемент в `&[i32]`, и функция, которая делает то же для `&[f64]`, отличаются только типом. Обобщённый параметр `T` позволяет написать её один раз. Вы уже пользовались обобщёнными типами: `Vec<T>`, `Option<T>`, `HashMap<K, V>`.

## Что вы узнаете

- Объявлять обобщённые функции, структуры, перечисления и методы.
- Понимать, почему обобщённой функции почти всегда нужно ограничение на `T`.
- Указывать тип явно через турбо-рыбу `::<>`, когда компилятор не может его вывести.

## Обобщённая функция

```rust
fn largest<T: PartialOrd>(items: &[T]) -> Option<&T> {
    let mut best = items.first()?;
    for item in items {
        if item > best {
            best = item;
        }
    }
    Some(best)
}

println!("{:?}", largest(&[3, 7, 2]));
println!("{:?}", largest(&[1.5, -0.5]));
println!("{:?}", largest(&["груша", "яблоко", "айва"]));
println!("{:?}", largest::<u8>(&[]));
```

```output
Some(7)
Some(1.5)
Some("яблоко")
None
```

`<T: PartialOrd>` объявляет параметр типа и требует, чтобы значения `T` можно было сравнивать. Без этого ограничения компилятор не позволит написать `item > best`: про произвольный `T` он не знает ничего, кроме того, что это какой-то тип. Ограничения подробно разбирает урок [«Ограничения трейтов и where»](03-trait-bounds.md).

В последнем вызове срез пуст, и вывести `T` из него нельзя. Запись `largest::<u8>` задаёт тип явно; синтаксис `::<>` называют турбо-рыбой (turbofish).

## Обобщённые структуры и перечисления

```rust
#[derive(Debug)]
struct Range<T> {
    start: T,
    end: T,
}

impl<T: PartialOrd + Copy> Range<T> {
    fn contains(&self, value: T) -> bool {
        self.start <= value && value < self.end
    }
}

impl Range<f64> {
    fn length(&self) -> f64 {
        self.end - self.start
    }
}

let hours = Range { start: 9, end: 18 };
let temp = Range { start: -5.0, end: 12.5 };
println!("{} {}", hours.contains(18), temp.contains(0.0));
println!("{}", temp.length());
```

```output
false true
17.5
```

`impl<T> Range<T>` объявляет методы для всех `T`, удовлетворяющих ограничениям. `impl Range<f64>` — только для конкретного типа: у `Range<i32>` метода `length` нет.

Оба поля `Range<T>` имеют один и тот же тип. `Range { start: 1, end: 2.0 }` не скомпилируется. Если нужны разные типы, объявите два параметра: `struct Pair<A, B> { a: A, b: B }`.

Перечисления обобщаются так же. `Option<T>` и `Result<T, E>` из стандартной библиотеки — обычные обобщённые перечисления:

```rust
enum Tree<T> {
    Leaf(T),
    Node(Box<Tree<T>>, Box<Tree<T>>),
}

fn sum(tree: &Tree<i32>) -> i32 {
    match tree {
        Tree::Leaf(v) => *v,
        Tree::Node(l, r) => sum(l) + sum(r),
    }
}

let t = Tree::Node(Box::new(Tree::Leaf(1)), Box::new(Tree::Node(Box::new(Tree::Leaf(2)), Box::new(Tree::Leaf(3)))));
println!("{}", sum(&t));
```

```output
6
```

## Сколько это стоит

Обобщённый код не медленнее написанного вручную. Компилятор создаёт отдельную копию функции для каждого набора типов, с которыми её вызвали; этот процесс называется мономорфизацией. Вызов `largest(&[3, 7, 2])` работает с `i32` напрямую, без проверок типа во время выполнения. Обратная сторона — время компиляции и размер двоичного файла растут вместе с числом копий. Подробнее — в уроке [«Мономорфизация и динамическая диспетчеризация»](../09-MEMORY-AND-INTERNALS/03-monomorphization-and-dispatch.md).

## Типичные ошибки

Писать обобщённую функцию без ограничений и удивляться E0369 (`binary operation > cannot be applied to type T`) или E0599 (нет метода). Компилятор подсказывает, какой трейт добавить к `T`.

Делать обобщённым то, что используется с одним типом. Параметр `T` стоит вводить, когда есть хотя бы два реальных типа-аргумента.

Путать `impl<T> Foo<T>` и `impl Foo<T>`. Во втором случае `T` должен быть конкретным типом с таким именем, и компилятор выдаст E0412.

## Упражнения

1. Напишите `fn min_max<T: PartialOrd + Copy>(items: &[T]) -> Option<(T, T)>`.
2. Объявите `struct Stack<T>` с методами `push`, `pop` и `peek` поверх `Vec<T>`.
3. Добавьте метод `fn sum(&self) -> i64`, доступный только у `Stack<i64>`.

## Источники

- [The Rust Programming Language, 10.1. Generic Data Types](https://doc.rust-lang.org/book/ch10-01-syntax.html)
- [Rust by Example: Generics](https://doc.rust-lang.org/rust-by-example/generics.html)
- [The Rust Reference: Generic parameters](https://doc.rust-lang.org/reference/items/generics.html)
