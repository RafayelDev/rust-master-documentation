---
id: modules-and-paths
type: lesson
title: "Модули, пути и видимость"
level: beginner
status: review
prerequisites: [functions]
edition: 2024
---

# Модули, пути и видимость

Когда `main.rs` разрастается до нескольких сотен строк, код делят на модули. Модуль группирует функции, типы и константы под одним именем и решает, что из этого видно снаружи. По умолчанию всё приватно: элемент модуля доступен только внутри этого модуля и его потомков.

## Что вы узнаете

- Объявлять модули в одном файле и в отдельных файлах.
- Обращаться к элементам по путям и сокращать пути через `use`.
- Управлять видимостью через `pub`, `pub(crate)` и `pub(super)`.

## Модуль в одном файле

```rust
mod geometry {
    pub struct Rect {
        pub width: f64,
        pub height: f64,
    }

    impl Rect {
        pub fn area(&self) -> f64 {
            self.width * self.height
        }
    }

    pub fn unit_square() -> Rect {
        Rect { width: side(), height: side() }
    }

    fn side() -> f64 {
        1.0
    }
}

fn main() {
    let r = geometry::Rect { width: 2.0, height: 3.5 };
    println!("{}", r.area());
    println!("{}", geometry::unit_square().area());
}
```

```output
7
1
```

`mod geometry { ... }` объявляет модуль. Снаружи к его элементам обращаются через `geometry::`. Функция `side` не помечена `pub`, поэтому вызвать `geometry::side()` из `main` нельзя, а `unit_square` внутри модуля пользуется ею свободно.

У структуры видимость задаётся отдельно для самого типа и для каждого поля. Если хотя бы одно поле приватное, создать структуру литералом снаружи модуля нельзя: нужен конструктор вроде `Rect::new`. Так модуль может гарантировать, что, например, ширина никогда не отрицательна.

## Модули в файлах

В реальном проекте модуль выносят в файл. Объявление остаётся в родителе, а содержимое переезжает:

```text
src/
├── main.rs          // mod config; mod net;
├── config.rs        // содержимое модуля config
└── net/
    ├── mod.rs       // или src/net.rs; содержит mod http;
    └── http.rs      // модуль net::http
```

<!-- editorial: ignore-reason пример из нескольких файлов, отдельный блок не компилируется -->
```rust,ignore
// src/main.rs
mod config;
mod net;

fn main() {
    let cfg = config::load();
    net::http::serve(&cfg);
}
```

Строка `mod config;` без тела говорит компилятору: содержимое модуля лежит в `config.rs` рядом с текущим файлом. Для вложенного модуля `net::http` есть два равноправных варианта расположения: `src/net.rs` вместе с каталогом `src/net/`, или `src/net/mod.rs`. Новые проекты обычно выбирают первый вариант, чтобы в редакторе не было десятка вкладок с именем `mod.rs`.

Файл, не упомянутый ни в одном `mod`, компилятор не видит, даже если он лежит в `src/`.

## Пути и use

Путь к элементу начинается одним из способов:

- `crate::` — от корня текущего крейта;
- `super::` — от родительского модуля;
- `self::` — от текущего модуля;
- имя внешнего крейта, например `std::`.

`use` создаёт короткое имя:

```rust
use std::collections::HashMap;
use std::fmt::{self, Display};

struct Celsius(f64);

impl Display for Celsius {
    fn fmt(&self, f: &mut fmt::Formatter) -> fmt::Result {
        write!(f, "{:.1}°C", self.0)
    }
}

let mut temps = HashMap::new();
temps.insert("Москва", Celsius(-4.0));
println!("{}", temps["Москва"]);
```

```output
-4.0°C
```

По соглашению функции импортируют до родительского модуля (`use std::mem;` и потом `mem::swap`), чтобы при чтении было видно, откуда функция. Типы, трейты и перечисления импортируют полным путём (`use std::collections::HashMap;`). При конфликте имён помогает `as`: `use std::fmt::Result as FmtResult;`.

`pub use` реэкспортирует элемент: он становится доступен по новому пути. Так библиотеки делают удобный публичный API, не раскрывая внутреннюю структуру модулей.

## Уровни видимости

| Запись | Где виден элемент |
|---|---|
| (ничего) | в текущем модуле и его потомках |
| `pub(super)` | ещё и в родительском модуле |
| `pub(crate)` | во всём текущем крейте |
| `pub` | везде, где виден родительский модуль, включая другие крейты |

`pub(crate)` — частый выбор для вспомогательных функций в приложении: они нужны в нескольких модулях, но не должны становиться частью публичного API библиотеки.

## Типичные ошибки

Создать файл `src/utils.rs` и пытаться вызвать `utils::f()` без `mod utils;` в `main.rs` или `lib.rs`. Компилятор не знает о файле и сообщает E0433 о неизвестном пути.

Забыть `pub`:

```rust,compile_fail,E0603
mod auth {
    fn check(token: &str) -> bool {
        token.len() == 32
    }
}

fn main() {
    println!("{}", auth::check("abc"));
}
```

Ошибка E0603 сообщает, что функция приватная. Добавьте `pub` к `check`, если она действительно нужна снаружи.

Писать `mod config;` в нескольких файлах. Каждый модуль объявляется ровно один раз; в остальных местах к нему обращаются через путь или `use`.

## Упражнения

1. Вынесите модуль `geometry` из примера в файл `src/geometry.rs` и убедитесь, что программа собирается.
2. Сделайте поля `Rect` приватными и добавьте конструктор `Rect::new`, который возвращает `None` для отрицательных сторон.
3. Создайте модуль `net` с вложенным `http` и функцию в `http`, которая вызывает приватную функцию из `net` через `super::`.

## Источники

- [The Rust Programming Language, 7. Managing Growing Projects with Packages, Crates, and Modules](https://doc.rust-lang.org/book/ch07-00-managing-growing-projects-with-packages-crates-and-modules.html)
- [The Rust Reference: Modules](https://doc.rust-lang.org/reference/items/modules.html)
- [The Rust Reference: Visibility and privacy](https://doc.rust-lang.org/reference/visibility-and-privacy.html)
- [The Rust Reference: Use declarations](https://doc.rust-lang.org/reference/items/use-declarations.html)
