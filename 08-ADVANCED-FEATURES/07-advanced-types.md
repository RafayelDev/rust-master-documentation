---
id: advanced-types
type: lesson
title: "Псевдонимы типов, тип !, типы без размера"
level: advanced
status: review
prerequisites: [generics, trait-objects]
edition: 2024
---

# Псевдонимы типов, тип !, типы без размера

Три темы этого урока объединяет то, что они чаще встречаются в сигнатурах стандартной библиотеки, чем в прикладном коде. `type` даёт длинному типу короткое имя. Тип `!` описывает выражения, которые никогда не возвращают значение. Типы без размера (`str`, `[T]`, `dyn Trait`) объясняют, почему у функций бывает ограничение `?Sized`.

## Что вы узнаете

- Объявлять псевдонимы типов и отличать их от новых типов.
- Понимать, почему `panic!`, `return` и `loop` без `break` подходят в любую ветку `match`.
- Знать, что такое типы без размера и когда писать `T: ?Sized`.

## Псевдонимы типов

```rust
use std::collections::HashMap;

type UserId = u64;
type Index = HashMap<String, Vec<UserId>>;
type Result<T> = std::result::Result<T, String>;

fn find<'a>(index: &'a Index, tag: &str) -> Result<&'a [UserId]> {
    index.get(tag).map(|v| v.as_slice()).ok_or(format!("нет тега {tag}"))
}

let mut index = Index::new();
index.insert("rust".into(), vec![7, 12]);
println!("{:?}", find(&index, "rust"));
println!("{:?}", find(&index, "go"));

let id: UserId = 5;
let raw: u64 = id;
println!("{}", raw + 1);
```

```output
Ok([7, 12])
Err("нет тега go")
6
```

Псевдоним — просто другое имя того же типа. `UserId` и `u64` взаимозаменяемы, поэтому компилятор не помешает перепутать `UserId` с количеством заказов. Если такая защита нужна, объявляйте новый тип (`struct UserId(u64)`), как в уроке [«Проектирование через типы»](../05-DATA-STRUCTURES/12-type-driven-design.md).

Приём `type Result<T> = std::result::Result<T, Error>` распространён в библиотеках: `std::io::Result<T>` устроен именно так.

## Тип !

Выражения `panic!()`, `return`, `break`, `continue`, `loop` без `break` и `std::process::exit()` никогда не завершаются значением. Их тип — `!`, и он приводится к любому другому типу:

```rust
fn parse_level(s: &str) -> u8 {
    match s {
        "low" => 1,
        "high" => 3,
        other => panic!("неизвестный уровень {other}"),
    }
}

let inputs = ["low", "7", "high"];
let mut total = 0;
for s in inputs {
    let n: u8 = match s.parse() {
        Ok(n) => n,
        Err(_) => continue,
    };
    total += n;
}
println!("{} {}", parse_level("high"), total);
```

```output
3 7
```

Ветки `match` должны иметь один тип. `panic!(...)` и `continue` имеют тип `!`, поэтому согласуются с `u8`. Функция, которая никогда не возвращается, объявляется как `fn fail() -> !`.

## Типы без размера

Размер большинства типов известен при компиляции: `i32` — 4 байта, `(u8, u64)` — 16. У `str`, `[T]` и `dyn Trait` размера нет: строка может быть любой длины. Такие типы называют динамически размерными (DST), и они существуют только за указателем: `&str`, `Box<[T]>`, `&dyn Trait`. Указатель на них хранит дополнительное поле: длину для срезов и строк, адрес таблицы методов для трейт-объектов.

```rust
println!("{} {}", size_of::<&u8>(), size_of::<&[u8]>());
println!("{} {}", size_of::<&str>(), size_of::<Box<str>>());
```

```output
8 16
16 16
```

Вывод получен на 64-битной платформе.

## ?Sized

Обобщённый параметр `T` по умолчанию требует `T: Sized`. Поэтому `fn show<T: Display>(x: &T)` не примет `&str` в виде `T = str`. Ограничение снимается записью `?Sized`:

```rust
use std::fmt::Display;

fn bracket<T: Display + ?Sized>(x: &T) -> String {
    format!("[{x}]")
}

println!("{}", bracket("строка"));
println!("{}", bracket(&42));
let s: &dyn Display = &3.5;
println!("{}", bracket(s));
```

```output
[строка]
[42]
[3.5]
```

`?Sized` означает «может иметь размер, а может и не иметь». Параметр `T` с ним можно использовать только за указателем: `&T`, `Box<T>`. Стандартная библиотека пишет `?Sized` там, где это не мешает: у `Box<T>`, `Rc<T>`, `AsRef<T>` и `Borrow<T>`.

## Типичные ошибки

Ждать от псевдонима типа защиты от путаницы. `type Meters = f64` и `type Feet = f64` складываются без ошибок.

Объявлять функцию `-> !`, которая на самом деле может вернуться. Компилятор проверит тело и выдаст E0308, если какой-то путь завершается.

Писать `fn f(s: str)`. Параметр без размера нельзя передать по значению (E0277); нужна ссылка `&str`.

## Упражнения

1. Объявите `type Callback = Box<dyn Fn(&str) -> bool>` и вектор таких обработчиков.
2. Напишите `fn fatal(msg: &str) -> !`, которая печатает сообщение и завершает процесс с кодом 1, и используйте её в ветке `match`.
3. Сделайте функцию `fn longest<T: AsRef<str> + ?Sized>(items: &[&T]) -> usize` и проверьте её на `&[&str]`.

## Источники

- [The Rust Programming Language, 20.3. Advanced Types](https://doc.rust-lang.org/book/ch20-03-advanced-types.html)
- [The Rust Reference: Never type](https://doc.rust-lang.org/reference/types/never.html)
- [The Rust Reference: Dynamically Sized Types](https://doc.rust-lang.org/reference/dynamically-sized-types.html)
- [`std::marker::Sized`](https://doc.rust-lang.org/std/marker/trait.Sized.html)
