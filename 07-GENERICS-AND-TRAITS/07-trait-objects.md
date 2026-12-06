---
id: trait-objects
type: lesson
title: "Трейт-объекты и dyn"
level: intermediate
status: review
prerequisites: [traits, smart-pointers-box]
edition: 2024
---

# Трейт-объекты и dyn

Обобщённая функция работает с одним типом за вызов. Но `Vec<T>` не может хранить вперемешку `Circle` и `Rect`, а функция не может вернуть одну из двух реализаций в зависимости от условия. Для этого есть трейт-объекты: `Box<dyn Shape>` или `&dyn Shape` хранит значение любого типа, реализующего `Shape`, и вызывает его методы через таблицу виртуальных функций.

## Что вы узнаете

- Хранить значения разных типов в одной коллекции через `Box<dyn Trait>`.
- Понимать, что лежит внутри трейт-объекта и сколько стоит вызов.
- Знать, какие трейты можно использовать как `dyn` (совместимость с dyn).
- Выбирать между обобщёнными параметрами и трейт-объектами.

## Разнородная коллекция

```rust
trait Shape {
    fn area(&self) -> f64;
    fn name(&self) -> &'static str;
}

struct Circle(f64);
struct Square(f64);

impl Shape for Circle {
    fn area(&self) -> f64 {
        3.14159 * self.0 * self.0
    }
    fn name(&self) -> &'static str {
        "круг"
    }
}

impl Shape for Square {
    fn area(&self) -> f64 {
        self.0 * self.0
    }
    fn name(&self) -> &'static str {
        "квадрат"
    }
}

fn parse(kind: &str, size: f64) -> Option<Box<dyn Shape>> {
    match kind {
        "circle" => Some(Box::new(Circle(size))),
        "square" => Some(Box::new(Square(size))),
        _ => None,
    }
}

let shapes: Vec<Box<dyn Shape>> = [("circle", 1.0), ("square", 2.0), ("hex", 1.0)]
    .iter()
    .filter_map(|(k, s)| parse(k, *s))
    .collect();

for s in &shapes {
    println!("{}: {:.2}", s.name(), s.area());
}
let total: f64 = shapes.iter().map(|s| s.area()).sum();
println!("всего {total:.2}");
```

```output
круг: 3.14
квадрат: 4.00
всего 7.14
```

`parse` возвращает разные типы в зависимости от строки, и это возможно только потому, что тип возвращаемого значения стёрт до `dyn Shape`. С `impl Shape` такая функция не скомпилируется (E0308).

## Как это устроено

`dyn Shape` — тип без известного размера: под ним может быть `Circle` в 8 байт или структура в килобайт. Поэтому он всегда живёт за указателем: `&dyn Shape`, `Box<dyn Shape>`, `Rc<dyn Shape>`. Такой указатель «толстый»: он хранит адрес данных и адрес таблицы методов (vtable) конкретного типа.

```rust
trait Shape {
    fn area(&self) -> f64;
}
struct Circle(f64);
impl Shape for Circle {
    fn area(&self) -> f64 {
        self.0
    }
}

println!("{}", size_of::<&Circle>());
println!("{}", size_of::<&dyn Shape>());
println!("{}", size_of::<Box<dyn Shape>>());
```

```output
8
16
16
```

Вывод получен на 64-битной платформе. Вызов метода через `dyn` — это чтение адреса из таблицы и косвенный переход. Компилятор не может встроить такой вызов в место использования, поэтому в горячих циклах обобщённая версия обычно быстрее. Измерять разницу стоит на своём коде; подробности — в уроке [«Мономорфизация и динамическая диспетчеризация»](../09-MEMORY-AND-INTERNALS/03-monomorphization-and-dispatch.md).

## Совместимость с dyn

Не каждый трейт можно превратить в `dyn`. Трейт совместим, если вызов любого его метода возможен без знания конкретного типа. Основные препятствия:

- метод возвращает `Self` или принимает `Self` по значению (`fn clone(&self) -> Self`);
- метод имеет собственные обобщённые параметры (`fn visit<V: Visitor>(&self, v: V)`);
- трейт требует `Sized`.

```rust,compile_fail,E0038
trait Duplicate {
    fn duplicate(&self) -> Self;
}

fn store(_items: Vec<Box<dyn Duplicate>>) {}
```

Метод, который мешает совместимости, можно исключить из таблицы условием `where Self: Sized`. Тогда трейт станет совместимым, а метод будет доступен только у конкретных типов, не через `dyn`.

## Обобщения или dyn

| | Обобщённый параметр `T: Trait` | `dyn Trait` |
|---|---|---|
| Типы в одной коллекции | Один | Любые |
| Вызов метода | Прямой, может встраиваться | Через таблицу |
| Размер двоичного файла | Копия кода на каждый тип | Одна копия |
| Выбор реализации | При компиляции | Во время выполнения |

Начинайте с обобщений. Переходите на `dyn`, когда набор типов определяется во время выполнения (плагины, конфигурация, разнородные коллекции) или когда копии кода заметно раздувают двоичный файл.

## Типичные ошибки

Писать `Vec<impl Shape>` и ожидать разные типы внутри. `impl Trait` — это один конкретный тип, просто без имени.

Забыть, что `Box<dyn Trait>` по умолчанию означает `Box<dyn Trait + 'static>`. Если реализация хранит ссылки, понадобится явное время жизни: `Box<dyn Trait + 'a>`.

Пытаться клонировать `Box<dyn Trait>`. `Clone` несовместим с `dyn`, поэтому нужен свой метод `fn box_clone(&self) -> Box<dyn Trait>` в трейте.

## Упражнения

1. Добавьте третью фигуру и функцию, которая возвращает фигуру с наибольшей площадью из `&[Box<dyn Shape>]`.
2. Сделайте трейт `Duplicate` совместимым с `dyn`, оставив метод `duplicate` через `where Self: Sized`.
3. Перепишите `parse` так, чтобы она возвращала `Result<Box<dyn Shape>, String>` с сообщением о неизвестном виде.

## Источники

- [The Rust Programming Language, 18.2. Using Trait Objects to Abstract over Shared Behavior](https://doc.rust-lang.org/book/ch18-02-trait-objects.html)
- [The Rust Reference: Trait objects](https://doc.rust-lang.org/reference/types/trait-object.html)
- [The Rust Reference: Dyn compatibility](https://doc.rust-lang.org/reference/items/traits.html#dyn-compatibility)
- [Error code E0038](https://doc.rust-lang.org/error_codes/E0038.html)
