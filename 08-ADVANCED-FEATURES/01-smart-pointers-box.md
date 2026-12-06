---
id: smart-pointers-box
type: lesson
title: "Box<T> и рекурсивные типы"
level: intermediate
status: review
prerequisites: [stack-and-heap, enums]
edition: 2024
---

# `Box<T>` и рекурсивные типы

`Box<T>` кладёт значение в кучу и владеет им: когда `Box` выходит из области видимости, значение уничтожается и память освобождается. Сам `Box` — это один указатель. Его используют в трёх случаях: для рекурсивных типов, для трейт-объектов и чтобы не копировать большое значение при перемещении.

## Что вы узнаете

- Создавать значения в куче через `Box::new` и работать с ними как с обычными значениями.
- Объявлять рекурсивные типы: списки, деревья, выражения.
- Понимать, что делают трейты `Deref` и `Drop`, которые превращают `Box` в умный указатель.

## Рекурсивный тип

Перечисление, которое содержит само себя, имеет бесконечный размер, и компилятор его не примет:

```rust,compile_fail,E0072
enum Expr {
    Num(f64),
    Add(Expr, Expr),
}
```

`Box` разрывает рекурсию: вместо вложенного `Expr` хранится указатель фиксированного размера.

```rust
enum Expr {
    Num(f64),
    Add(Box<Expr>, Box<Expr>),
    Mul(Box<Expr>, Box<Expr>),
    Neg(Box<Expr>),
}

use Expr::*;

fn eval(e: &Expr) -> f64 {
    match e {
        Num(n) => *n,
        Add(a, b) => eval(a) + eval(b),
        Mul(a, b) => eval(a) * eval(b),
        Neg(a) => -eval(a),
    }
}

fn show(e: &Expr) -> String {
    match e {
        Num(n) => n.to_string(),
        Add(a, b) => format!("({} + {})", show(a), show(b)),
        Mul(a, b) => format!("{} * {}", show(a), show(b)),
        Neg(a) => format!("-{}", show(a)),
    }
}

// 2 * (3 + -1)
let e = Mul(Box::new(Num(2.0)), Box::new(Add(Box::new(Num(3.0)), Box::new(Neg(Box::new(Num(1.0)))))));
println!("{} = {}", show(&e), eval(&e));
println!("{}", size_of::<Expr>());
```

```output
2 * (3 + -1) = 4
24
```

Размер `Expr` — 24 байта на 64-битной платформе: самый крупный вариант хранит два указателя по 8 байт, и ещё 8 занимает дискриминант с выравниванием. Глубина дерева на размер не влияет.

`eval(a)` принимает `&Expr`, а `a` имеет тип `&Box<Expr>`. Компилятор сам превращает одно в другое через `Deref`; это называется приведением при разыменовании (deref coercion).

## Deref и Drop

`Box<T>` реализует `Deref<Target = T>`, поэтому `*b` даёт `T`, а методы `T` вызываются прямо на `Box`. `Drop` освобождает память. Свой тип-обёртка может сделать то же самое:

```rust
use std::ops::Deref;

struct Logged<T: std::fmt::Debug> {
    value: T,
}

impl<T: std::fmt::Debug> Deref for Logged<T> {
    type Target = T;
    fn deref(&self) -> &T {
        &self.value
    }
}

impl<T: std::fmt::Debug> Drop for Logged<T> {
    fn drop(&mut self) {
        println!("освобождаю {:?}", self.value);
    }
}

{
    let name = Logged { value: String::from("отчёт") };
    println!("длина {}", name.len());
    let b = Box::new(5);
    println!("{}", *b + 1);
}
println!("конец блока");
```

```output
длина 10
6
освобождаю "отчёт"
конец блока
```

`name.len()` нашёл метод `String::len` через `Deref`. Длина 10, потому что строка хранится в UTF-8 и каждая кириллическая буква занимает два байта.

## Большие значения и трейт-объекты

Перемещение копирует значение побайтно. Для массива в мегабайт это заметно, а для `Box<[u8; 1_000_000]>` перемещается только указатель. Второй частый случай — `Box<dyn Trait>`, разобранный в уроке [«Трейт-объекты и dyn»](../07-GENERICS-AND-TRAITS/07-trait-objects.md).

Учтите, что `Box::new([0u8; 1_000_000])` в отладочной сборке может сначала создать массив на стеке, а потом скопировать его в кучу. Для очень больших буферов надёжнее `vec![0u8; n].into_boxed_slice()`.

## Типичные ошибки

Оборачивать в `Box` всё подряд по привычке из языков, где объекты живут в куче. В Rust значения по умолчанию лежат на стеке, и `Box` нужен только по одной из причин выше.

Писать `Box<Vec<T>>`. `Vec` уже хранит данные в куче; лишний `Box` добавляет второе обращение по указателю.

Ожидать, что рекурсивное освобождение длинного списка всегда безопасно. `Drop` для списка из миллиона `Box`-узлов вызывается рекурсивно и может переполнить стек. В таких случаях пишут свой `Drop` с циклом.

## Упражнения

1. Добавьте в `Expr` вариант `Div` и сделайте `eval` возвращающим `Option<f64>`, чтобы деление на ноль давало `None`.
2. Объявите двоичное дерево поиска `enum Tree { Leaf, Node(Box<Tree>, i32, Box<Tree>) }` с методами `insert` и `contains`.
3. Реализуйте для односвязного списка `Drop` с циклом и проверьте его на списке из миллиона элементов.

## Источники

- [The Rust Programming Language, 15.1. Using Box<T> to Point to Data on the Heap](https://doc.rust-lang.org/book/ch15-01-box.html)
- [The Rust Programming Language, 15.2. Treating Smart Pointers Like Regular References with Deref](https://doc.rust-lang.org/book/ch15-02-deref.html)
- [`std::boxed::Box`](https://doc.rust-lang.org/std/boxed/struct.Box.html)
- [Learning Rust With Entirely Too Many Linked Lists](https://rust-unofficial.github.io/too-many-lists/)
