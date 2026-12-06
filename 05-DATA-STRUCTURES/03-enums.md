---
id: enums
type: lesson
title: "Перечисления"
level: beginner
status: review
prerequisites: [structs]
edition: 2024
---

# Перечисления

Перечисление (enum) описывает значение, которое может быть ровно одним из нескольких вариантов. В отличие от `enum` в C или Java, варианты в Rust могут нести данные, причём у каждого варианта свои. Структура говорит «и то, и другое», перечисление — «одно из». Вместе они покрывают почти любую модель данных.

## Что вы узнаете

- Объявлять перечисления с вариантами без данных, с кортежными и именованными полями.
- Обрабатывать варианты через `match`.
- Добавлять перечислениям методы.
- Заменять набор флагов и необязательных полей перечислением.

## Варианты с данными

```rust
#[derive(Debug)]
enum Shape {
    Circle { radius: f64 },
    Rect { width: f64, height: f64 },
    Triangle(f64, f64, f64),
    Point,
}

impl Shape {
    fn area(&self) -> f64 {
        match self {
            Shape::Circle { radius } => std::f64::consts::PI * radius * radius,
            Shape::Rect { width, height } => width * height,
            Shape::Triangle(a, b, c) => {
                let s = (a + b + c) / 2.0;
                (s * (s - a) * (s - b) * (s - c)).sqrt()
            }
            Shape::Point => 0.0,
        }
    }
}

let shapes = [
    Shape::Circle { radius: 1.0 },
    Shape::Rect { width: 2.0, height: 3.0 },
    Shape::Triangle(3.0, 4.0, 5.0),
    Shape::Point,
];
for s in &shapes {
    println!("{:.2}", s.area());
}
```

```output
3.14
6.00
6.00
0.00
```

Каждый вариант — конструктор: `Shape::Circle { radius: 1.0 }`. `match` разбирает значение и связывает поля варианта с переменными. Компилятор проверяет, что разобраны все варианты: если добавить `Shape::Ellipse` и забыть про `area`, код не скомпилируется. Это главное отличие от иерархии классов, где новый подкласс может молча не реализовать нужный метод.

## Перечисление вместо флагов

Состояние часто моделируют набором полей: `connected: bool`, `error: Option<String>`, `retries: u32`. При этом легко получить бессмысленную комбинацию, например `connected = true` и непустую ошибку. Перечисление делает такие комбинации невыразимыми:

```rust
enum Connection {
    Disconnected,
    Connecting { attempt: u32 },
    Connected { session_id: u64 },
    Failed { reason: String },
}

fn describe(c: &Connection) -> String {
    match c {
        Connection::Disconnected => "нет соединения".to_string(),
        Connection::Connecting { attempt } => format!("попытка {attempt}"),
        Connection::Connected { session_id } => format!("сессия {session_id}"),
        Connection::Failed { reason } => format!("ошибка: {reason}"),
    }
}

let states = [
    Connection::Connecting { attempt: 2 },
    Connection::Connected { session_id: 9001 },
    Connection::Failed { reason: "timeout".into() },
];
for s in &states {
    println!("{}", describe(s));
}
```

```output
попытка 2
сессия 9001
ошибка: timeout
```

Номер сессии существует только у подключённого соединения, причина ошибки — только у неудачного. Код, который пытается прочитать `session_id` у `Disconnected`, просто не напишется.

## Перечисления без данных

Варианты без полей работают как обычные константы. Им можно задать числовые значения и привести к целому через `as`:

```rust
#[derive(Debug, Clone, Copy, PartialEq)]
enum Level {
    Debug = 10,
    Info = 20,
    Warn = 30,
}

let lvl = Level::Warn;
println!("{:?} = {}", lvl, lvl as i32);
println!("{}", Level::Info == Level::Info);
```

```output
Warn = 30
true
```

Обратное преобразование из числа в перечисление `as` не делает: не каждое число соответствует варианту. Для этого пишут `impl TryFrom<i32> for Level`.

## Размер перечисления

Перечисление занимает столько, сколько его самый большой вариант, плюс место для номера варианта (дискриминанта). Если один вариант намного больше остальных, например содержит массив на килобайт, все значения перечисления будут такого размера. В таких случаях большой вариант кладут в `Box`. Clippy предупреждает об этом линтом `large_enum_variant`.

## Типичные ошибки

Ставить в `match` ветку `_` ради краткости. Тогда при добавлении нового варианта компилятор промолчит, и новый случай попадёт в общую ветку. Перечисляйте варианты явно, если их немного.

Обращаться к полю варианта через точку: `shape.radius`. У перечисления нет полей, пока значение не разобрано. Используйте `match` или `if let`.

Делать вариант со строковым типом вместо отдельного варианта: `Status(String)` со значениями `"ok"` и `"error"`. Опечатку в строке компилятор не поймает. Объявите варианты `Ok` и `Error`.

## Упражнения

1. Добавьте в `Shape` вариант `Square(f64)` и посмотрите, какую ошибку выдаст компилятор в `area`.
2. Опишите перечислением команду текстового редактора: вставить текст в позицию, удалить диапазон, отменить. Напишите функцию, которая применяет команду к `String`.
3. Реализуйте `TryFrom<i32>` для `Level`.

## Источники

- [The Rust Programming Language, 6. Enums and Pattern Matching](https://doc.rust-lang.org/book/ch06-00-enums.html)
- [The Rust Reference: Enumerations](https://doc.rust-lang.org/reference/items/enumerations.html)
