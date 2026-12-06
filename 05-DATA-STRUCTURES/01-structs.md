---
id: structs
type: lesson
title: "Структуры"
level: beginner
status: review
prerequisites: [compound-types, ownership-rules]
edition: 2024
---

# Структуры

Структура (struct) объединяет связанные значения под одним именем и даёт каждому полю имя. Если кортеж `(String, u32, bool)` заставляет помнить, что означает каждая позиция, то структура `User { name, age, active }` говорит это сама. Структуры — основной способ описать данные предметной области в Rust.

## Что вы узнаете

- Объявлять структуры с именованными полями, кортежные структуры и структуры без полей.
- Создавать экземпляры, в том числе через сокращённую запись и синтаксис обновления.
- Решать, хранить в поле `String` или `&str`.
- Выводить для структуры трейты `Debug`, `Clone` и `PartialEq`.

## Объявление и создание

```rust
#[derive(Debug)]
struct User {
    name: String,
    email: String,
    age: u32,
    active: bool,
}

fn new_user(name: String, email: String) -> User {
    User { name, email, age: 0, active: true }
}

let mut u = new_user("Ann".to_string(), "ann@example.com".to_string());
u.age = 31;
println!("{} <{}>, {} лет, активна: {}", u.name, u.email, u.age, u.active);
println!("{u:?}");
```

```output
Ann <ann@example.com>, 31 лет, активна: true
User { name: "Ann", email: "ann@example.com", age: 31, active: true }
```

При создании нужно указать все поля. Если имя переменной совпадает с именем поля, пишут коротко: `User { name, email, ... }` вместо `name: name`. Изменяемость задаётся для всей переменной: нельзя объявить изменяемым только одно поле.

## Синтаксис обновления

Чтобы создать структуру на основе другой, перечислите изменённые поля и добавьте `..` с исходным значением:

```rust
#[derive(Debug, Clone)]
struct Config {
    host: String,
    port: u16,
    verbose: bool,
}

let base = Config { host: "localhost".into(), port: 8080, verbose: false };
let debug = Config { verbose: true, ..base.clone() };
let prod = Config { host: "example.com".into(), ..base };
println!("{debug:?}");
println!("{prod:?}");
```

```output
Config { host: "localhost", port: 8080, verbose: true }
Config { host: "example.com", port: 8080, verbose: false }
```

`..base` перемещает оставшиеся поля. Если среди них есть `String`, `base` после этого целиком использовать нельзя. Поэтому в первом случае берётся `base.clone()`, а во втором `host` задан заново, и перемещаются только `Copy`-поля.

## Кортежные и пустые структуры

```rust
struct Meters(f64);
struct Rgb(u8, u8, u8);
struct Marker;

let distance = Meters(42.5);
let red = Rgb(255, 0, 0);
let _m = Marker;
println!("{} {}", distance.0, red.0);
```

```output
42.5 255
```

Кортежная структура даёт имя типу, но не полям. Её главное применение — тип-обёртка (newtype): `Meters(f64)` нельзя случайно передать туда, где ждут `Seconds(f64)`, хотя внутри оба — `f64`. Об этом урок [«Проектирование через типы»](12-type-driven-design.md).

Структура без полей (`struct Marker;`) не занимает памяти. Её используют как метку типа и для реализации трейтов без данных.

## String или &str в поле

Поле `&str` требует указать время жизни и привязывает структуру к источнику строки. Для данных, которые структура хранит сама, берите `String`:

```rust,compile_fail,E0106
struct Article {
    title: &str,
    words: u32,
}
```

Компилятор просит параметр времени жизни. Его можно добавить (`struct Article<'a> { title: &'a str, ... }`), но тогда `Article` не переживёт строку, на которую ссылается. Структуры со ссылками уместны для короткоживущих представлений данных; об этом урок [«Времена жизни: основы»](../04-OWNERSHIP-SYSTEM/06-lifetimes-basics.md).

## Вывод трейтов

`#[derive(...)]` генерирует реализацию трейтов по полям:

- `Debug` — печать через `{:?}` и `{:#?}`;
- `Clone` — копия через `.clone()`, `Copy` — неявное копирование для структур из `Copy`-полей;
- `PartialEq` и `Eq` — сравнение через `==`, поле за полем;
- `PartialOrd` и `Ord` — сравнение по порядку полей (лексикографически);
- `Hash` — для использования в качестве ключа `HashMap`;
- `Default` — значение по умолчанию для всех полей.

Подробнее о стандартных трейтах — в уроке «Стандартные трейты» главы [«Обобщённые типы и трейты»](../07-GENERICS-AND-TRAITS/README.md).

## Типичные ошибки

Печатать структуру через `{:?}` без `#[derive(Debug)]`. Компилятор сообщит, что `User` не реализует `Debug` (E0277), и подскажет добавить атрибут.

Использовать исходную структуру после `..base`, когда среди перенесённых полей есть `String`. Ошибка E0382 укажет на частичное перемещение. Клонируйте или задайте такие поля явно.

Делать все поля `pub` в библиотеке. Тогда любой код может создать структуру в недопустимом состоянии. Делайте поля приватными и добавляйте конструктор, который проверяет данные.

## Упражнения

1. Объявите структуру `Rectangle` с полями `width` и `height` и напечатайте её через `{:#?}`.
2. Создайте из `Config` три варианта для разных окружений через синтаксис обновления, не вызывая `clone()` больше одного раза.
3. Объявите `struct Celsius(f64)` и `struct Fahrenheit(f64)` и функцию перевода. Попробуйте передать `Celsius` туда, где ожидается `Fahrenheit`.

## Источники

- [The Rust Programming Language, 5. Using Structs to Structure Related Data](https://doc.rust-lang.org/book/ch05-00-structs.html)
- [The Rust Reference: Structs](https://doc.rust-lang.org/reference/items/structs.html)
- [The Rust Reference: Struct expressions](https://doc.rust-lang.org/reference/expressions/struct-expr.html)
