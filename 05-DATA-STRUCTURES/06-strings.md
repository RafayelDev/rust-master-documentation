---
id: strings
type: lesson
title: "Строки: String, &str и UTF-8"
level: beginner
status: review
prerequisites: [slices]
edition: 2024
---

# Строки: String, &str и UTF-8

`"привет".len()` возвращает 12, а не 6, и `s[0]` не компилируется. Обе особенности следуют из одного решения: строка в Rust — последовательность байтов в UTF-8, а не массив символов. Это экономит память и избавляет от перекодирования при чтении файлов и сетевых данных, но требует понимать, где байты, а где символы.

## Что вы узнаете

- Выбирать между `String` и `&str` в полях, параметрах и результатах.
- Создавать, изменять и соединять строки.
- Обходить строку по символам и по байтам и понимать, почему индексирования по номеру нет.
- Форматировать значения через `format!`.

## String и &str

`String` владеет буфером в куче и может расти. `&str` — срез: ссылка на чужие байты. Литерал `"text"` имеет тип `&'static str`.

```rust
let literal: &str = "Rust";
let mut owned: String = String::from(literal);
owned.push_str(" 2024");
owned.push('!');
let view: &str = &owned;
let part: &str = &owned[..4];
println!("{owned} | {view} | {part}");
```

```output
Rust 2024! | Rust 2024! | Rust
```

Правило для сигнатур: принимайте `&str`, если строку нужно только прочитать; принимайте `String`, если функция её сохранит; возвращайте `String`, если строка создаётся внутри. `&String` автоматически приводится к `&str`, поэтому функция с параметром `&str` принимает оба типа.

## Создание и соединение

```rust
let a = String::from("hello");
let b = "world".to_string();
let c: String = "!".into();
let joined = a + " " + &b + &c;
println!("{joined}");

let parts = ["2026", "12", "05"];
println!("{}", parts.join("-"));
println!("{}", format!("{}:{:02}", 9, 5));
let mut log = String::with_capacity(64);
for i in 1..=3 {
    log.push_str(&i.to_string());
}
println!("{log}");
```

```output
hello world!
2026-12-05
9:05
123
```

Оператор `+` забирает левую строку во владение и дописывает к ней правую, поэтому слева `String`, справа `&str`. Для сборки строки из нескольких частей понятнее `format!` или `push_str`. Если итоговый размер известен заранее, `String::with_capacity` избавит от лишних перевыделений памяти.

## Байты и символы

```rust
let s = "привет 🦀";
println!("байт: {}", s.len());
println!("символов: {}", s.chars().count());
println!("первый символ: {:?}", s.chars().next());
println!("байты первого: {:?}", &s.as_bytes()[..2]);
for (i, ch) in s.char_indices().filter(|(_, c)| !c.is_alphabetic()) {
    println!("{i}: {ch:?}");
}
```

```output
байт: 17
символов: 8
первый символ: Some('п')
байты первого: [208, 191]
12: ' '
13: '🦀'
```

Кириллическая буква занимает в UTF-8 два байта, эмодзи — четыре. `len()` возвращает число байтов, `chars().count()` — число символов, и для его подсчёта нужно пройти всю строку. Поэтому `s[i]` нет: получить i-й символ за постоянное время невозможно, а i-й байт обычно не то, что нужно.

Срез по байтовым индексам `&s[a..b]` работает, но паникует, если граница попадает внутрь символа. Индексы для срезов берите из `find`, `char_indices` и `split_once`: они всегда возвращают границы символов.

То, что пользователь видит как одну букву, иногда состоит из нескольких `char`: «й» может быть записана как «и» плюс комбинирующий знак. Для работы с такими графемами нужен крейт `unicode-segmentation`.

## Полезные методы

```rust
let line = "  Name: Ann; Age: 31  ";
let trimmed = line.trim();
let fields: Vec<&str> = trimmed.split("; ").collect();
println!("{fields:?}");
println!("{}", trimmed.starts_with("Name"));
println!("{}", trimmed.replace("Ann", "Bob"));
println!("{}", trimmed.to_lowercase());
if let Some((k, v)) = fields[1].split_once(": ") {
    println!("{k} = {}", v.parse::<u32>().unwrap() + 1);
}
```

```output
["Name: Ann", "Age: 31"]
true
Name: Bob; Age: 31
name: ann; age: 31
Age = 32
```

Методы, которые возвращают части строки (`trim`, `split`, `split_once`, `lines`), отдают срезы `&str` без копирования. Методы, которые строят новый текст (`replace`, `to_lowercase`, `repeat`), возвращают `String`.

## Типичные ошибки

Индексировать строку числом:

```rust,compile_fail,E0277
let s = String::from("hello");
let first = s[0];
```

`String` не реализует индексирование по `usize`. Используйте `s.chars().next()`, `s.as_bytes()[0]` для байта или `&s[..1]` для среза, если уверены, что первый символ однобайтовый.

Использовать `len()` как длину для пользователя: ограничение «не длиннее 20 символов» через `len()` отрежет русское имя вдвое раньше. Считайте `chars().count()`.

Создавать `String` там, где хватит `&str`: `fn greet(name: String)` заставляет вызывающий код выделять память под каждую строку. Принимайте `&str`.

## Упражнения

1. Напишите функцию, которая переворачивает строку по символам, и проверьте её на «привет».
2. Напишите `fn truncate(s: &str, max_chars: usize) -> &str`, которая не паникует на многобайтовых символах. Подсказка: `char_indices().nth(max_chars)`.
3. Посчитайте частоту слов в тексте без учёта регистра и знаков препинания.

## Источники

- [The Rust Programming Language, 8.2. Storing UTF-8 Encoded Text with Strings](https://doc.rust-lang.org/book/ch08-02-strings.html)
- [`std::string::String`](https://doc.rust-lang.org/std/string/struct.String.html)
- [Primitive type `str`](https://doc.rust-lang.org/std/primitive.str.html)
- [`std::fmt`](https://doc.rust-lang.org/std/fmt/index.html)
