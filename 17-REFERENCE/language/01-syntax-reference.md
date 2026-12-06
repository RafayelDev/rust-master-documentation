---
id: syntax-reference
type: reference
title: "Синтаксис одной страницей"
status: review
---

# Синтаксис одной страницей

Сжатая шпаргалка по синтаксису Rust 2024. Она для поиска забытой формы записи, а не для первого знакомства: объяснения — в уроках, на которые ведут ссылки. Каждый блок кода компилируется.

## Переменные и типы

```rust
let x = 5;                    // неизменяемая, тип выведен: i32
let mut count: u64 = 0;       // изменяемая, тип указан
let (a, b) = (1, "два");      // деструктуризация кортежа
let x = x * 2;                // затенение: новая переменная с тем же именем
const MAX: usize = 1024;      // константа времени компиляции
static GREETING: &str = "привет"; // один адрес на всю программу
count += 1;
let _ = (a, b, x, MAX, GREETING, count);
```

| Тип | Литералы |
|---|---|
| `i8`–`i128`, `isize`, `u8`–`u128`, `usize` | `42`, `-7`, `1_000_000`, `0xff`, `0o17`, `0b1010`, `42u8` |
| `f32`, `f64` | `3.14`, `1e-9`, `2.0_f32` |
| `bool` | `true`, `false` |
| `char` (4 байта, Unicode) | `'a'`, `'я'`, `'\n'`, `'\u{1F980}'` |
| `&str`, `String` | `"текст"`, `r"C:\path"`, `r#"с "кавычками""#`, `b"bytes"`, `c"для C"` |
| Кортеж, массив, срез | `(1, 'a')`, `[0; 8]`, `[1, 2, 3]`, `&arr[1..]` |

Подробнее: [«Скалярные типы: числа, bool, char»](../../03-RUST-FUNDAMENTALS/02-scalar-types.md), [«Кортежи и массивы»](../../03-RUST-FUNDAMENTALS/03-compound-types.md).

## Функции и замыкания

```rust
fn add(a: i32, b: i32) -> i32 {
    a + b // последнее выражение без `;` — возвращаемое значение
}

fn largest<T: PartialOrd + Copy>(items: &[T]) -> Option<T> {
    let mut best = *items.first()?;
    for &item in items {
        if item > best {
            best = item;
        }
    }
    Some(best)
}

fn apply(f: impl Fn(i32) -> i32, x: i32) -> i32 {
    f(x)
}

let offset = 10;
let shift = |x| x + offset;           // замыкание заимствует offset
let owned = move |x: i32| x * offset; // замыкание забирает копию offset
println!("{} {:?} {} {}", add(1, 2), largest(&[3, 9, 4]), apply(shift, 1), owned(2));
```

## Управление потоком

```rust
let n = 7;
let kind = if n % 2 == 0 { "чётное" } else { "нечётное" }; // if — выражение

let mut i = 0;
let found = loop {
    i += 1;
    if i * i > 50 {
        break i; // loop возвращает значение через break
    }
};

'outer: for row in 0..3 {
    for col in 0..3 {
        if row * col == 2 {
            break 'outer; // выход из внешнего цикла по метке
        }
    }
}

while i > 0 {
    i -= 3;
}

for (idx, ch) in "абв".chars().enumerate() {
    let _ = (idx, ch);
}
let _ = (kind, found);
```

## Структуры, перечисления, impl

```rust
#[derive(Debug, Clone, PartialEq)]
struct Point {
    x: f64,
    y: f64,
}

struct Meters(f64); // кортежная структура
struct Marker;      // структура без полей

enum Shape {
    Circle { center: Point, radius: f64 },
    Rect(Point, Point),
    Empty,
}

impl Point {
    const ORIGIN: Point = Point { x: 0.0, y: 0.0 };

    fn new(x: f64, y: f64) -> Self {
        Self { x, y } // сокращённая запись полей
    }

    fn dist(&self, other: &Point) -> f64 {
        ((self.x - other.x).powi(2) + (self.y - other.y).powi(2)).sqrt()
    }
}

let p = Point::new(3.0, 4.0);
let q = Point { x: 1.0, ..p.clone() }; // остальные поля из p
let s = Shape::Circle { center: Point::ORIGIN, radius: 1.0 };
let _ = (p.dist(&q), Meters(1.0).0, Marker, s, Shape::Empty, Shape::Rect(p, q));
```

## Сопоставление с образцом

```rust
let value: Option<i32> = Some(7);

match value {
    Some(0) => println!("ноль"),
    Some(n @ 1..=9) => println!("цифра {n}"),
    Some(n) if n < 0 => println!("отрицательное"),
    Some(_) => println!("большое"),
    None => println!("пусто"),
}

if let Some(n) = value {
    println!("есть {n}");
}

let Some(n) = value else {
    panic!("ожидалось значение");
};

let pair = (1, "a");
let (first, _) = pair;
let msg = match pair {
    (0, _) | (_, "z") => "особый случай",
    _ => "обычный",
};
println!("{n} {first} {msg}");
```

Подробнее: [«Сопоставление с образцом: match, if let, let else»](../../05-DATA-STRUCTURES/05-pattern-matching.md), [«Продвинутые образцы»](../../08-ADVANCED-FEATURES/06-advanced-patterns.md).

## Ссылки, владение, время жизни

```rust
fn first_word(s: &str) -> &str {
    s.split(' ').next().unwrap_or("")
}

fn longer<'a>(a: &'a str, b: &'a str) -> &'a str {
    if a.len() >= b.len() { a } else { b }
}

let mut text = String::from("hello world");
let r = &text;              // общая ссылка
let w = first_word(r);
println!("{w}");
let m = &mut text;          // изменяемая ссылка: пока жива, других нет
m.push('!');
let moved = text;           // перемещение: text больше недоступна
let copy = moved.clone();   // явное копирование
println!("{}", longer(&moved, &copy));
```

## Трейты и обобщения

```rust
use std::fmt;

trait Describe {
    fn name(&self) -> String;
    fn describe(&self) -> String {
        format!("это {}", self.name()) // реализация по умолчанию
    }
}

struct Cat;

impl Describe for Cat {
    fn name(&self) -> String {
        "кошка".into()
    }
}

impl fmt::Display for Cat {
    fn fmt(&self, f: &mut fmt::Formatter) -> fmt::Result {
        write!(f, "Cat")
    }
}

fn show<T>(item: &T) -> String
where
    T: Describe + fmt::Display,
{
    format!("{item}: {}", item.describe())
}

let animals: Vec<Box<dyn Describe>> = vec![Box::new(Cat)]; // динамическая диспетчеризация
println!("{} {}", show(&Cat), animals[0].name());
```

## Ошибки

```rust
use std::num::ParseIntError;

fn parse_sum(a: &str, b: &str) -> Result<i32, ParseIntError> {
    let x: i32 = a.trim().parse()?; // ? возвращает ошибку из функции
    let y: i32 = b.trim().parse()?;
    Ok(x + y)
}

match parse_sum("2", " 40") {
    Ok(v) => println!("{v}"),
    Err(e) => println!("ошибка: {e}"),
}
let fallback = parse_sum("x", "1").unwrap_or(0);
println!("{fallback}");
```

## Модули и видимость

```rust
mod shop {
    pub struct Item {
        pub name: String,
        price_cents: u32, // приватное поле
    }

    impl Item {
        pub fn new(name: &str, price_cents: u32) -> Self {
            Self { name: name.to_string(), price_cents }
        }
        pub fn price(&self) -> u32 {
            self.price_cents
        }
    }

    pub(crate) fn tax(cents: u32) -> u32 {
        cents / 5
    }
}

use shop::Item;

let item = Item::new("чай", 300);
println!("{} {} {}", item.name, item.price(), shop::tax(item.price()));
```

## Итераторы

```rust
let nums = vec![3, 1, 4, 1, 5, 9, 2, 6];
let evens: Vec<i32> = nums.iter().filter(|&&n| n % 2 == 0).copied().collect();
let total: i32 = nums.iter().sum();
let max = nums.iter().max();
let squares = nums.iter().map(|n| n * n).take(3).collect::<Vec<_>>();
let pos = nums.iter().position(|&n| n == 5);
println!("{evens:?} {total} {max:?} {squares:?} {pos:?}");
```

## Атрибуты, макросы, async, небезопасный код

```rust
#[derive(Debug, Default)]
#[allow(dead_code)]
struct Config {
    verbose: bool,
}

macro_rules! square {
    ($x:expr) => {
        $x * $x
    };
}

async fn fetch() -> u32 {
    42
}

#[cfg(test)]
mod tests {
    #[test]
    fn works() {
        assert_eq!(2 + 2, 4);
    }
}

let v = vec![1, 2, 3];
let ptr = v.as_ptr();
// SAFETY: ptr указывает на живой вектор длины 3.
let second = unsafe { *ptr.add(1) };
let _future = fetch(); // future ничего не делает, пока его не ожидают
println!("{:?} {} {}", Config::default(), square!(7), second);
```

## Источники

- [The Rust Reference](https://doc.rust-lang.org/reference/)
- [The Rust Programming Language](https://doc.rust-lang.org/book/)
- [Rust by Example](https://doc.rust-lang.org/rust-by-example/)
