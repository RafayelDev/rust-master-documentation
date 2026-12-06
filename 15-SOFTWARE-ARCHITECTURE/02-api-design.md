---
id: api-design
type: lesson
title: "Проектирование API"
level: intermediate
status: review
prerequisites: [traits, conversion-traits, type-driven-design, dependencies-and-semver]
edition: 2024
---

# Проектирование API

API — всё, что видит пользователь вашего кода: имена, типы аргументов, возвращаемые значения, ошибки, трейты, которые реализуют ваши типы. Хорошее API трудно использовать неправильно и легко развивать без несовместимых изменений. Сообщество Rust собрало соглашения в Rust API Guidelines; этот урок разбирает те, что встречаются чаще всего.

## Что вы узнаете

- Следовать соглашениям об именах.
- Принимать аргументы гибко, а возвращать конкретные типы.
- Использовать построитель (builder) для типов с множеством параметров.
- Оставлять место для развития: `#[non_exhaustive]`, приватные поля, запечатанные трейты.

## Имена

| Шаблон | Значение | Пример из std |
|---|---|---|
| `as_*` | Дешёвое заимствование другого вида | `str::as_bytes` |
| `to_*` | Дорогое преобразование, обычно с копированием | `str::to_lowercase` |
| `into_*` | Преобразование с передачей владения | `String::into_bytes` |
| `try_*` | Вариант, возвращающий `Result` вместо паники | `Vec::try_reserve` |
| `*_mut` | Версия, возвращающая изменяемую ссылку | `Vec::get_mut` |
| `iter`, `iter_mut`, `into_iter` | Итераторы по `&T`, `&mut T`, `T` | `Vec` |
| `with_*` | Конструктор с параметром | `Vec::with_capacity` |

Геттер называется по полю без `get_`: `len()`, `name()`. Префикс `get` оставлен для доступа по ключу или индексу, как `HashMap::get`.

## Гибкие входы, конкретные выходы

```rust
use std::time::Duration;

#[derive(Debug)]
#[non_exhaustive]
pub enum Protocol {
    Http,
    Https,
}

#[derive(Debug)]
pub struct Client {
    base_url: String,
    timeout: Duration,
    retries: u32,
    protocol: Protocol,
}

#[derive(Debug, Default)]
pub struct ClientBuilder {
    timeout: Option<Duration>,
    retries: Option<u32>,
}

impl Client {
    pub fn builder() -> ClientBuilder {
        ClientBuilder::default()
    }

    pub fn base_url(&self) -> &str {
        &self.base_url
    }
}

impl ClientBuilder {
    pub fn timeout(mut self, t: Duration) -> Self {
        self.timeout = Some(t);
        self
    }

    pub fn retries(mut self, n: u32) -> Self {
        self.retries = Some(n);
        self
    }

    pub fn build(self, base_url: impl Into<String>) -> Result<Client, String> {
        let base_url = base_url.into();
        let protocol = match base_url.split_once("://") {
            Some(("https", _)) => Protocol::Https,
            Some(("http", _)) => Protocol::Http,
            _ => return Err(format!("неизвестная схема в {base_url:?}")),
        };
        Ok(Client {
            base_url,
            timeout: self.timeout.unwrap_or(Duration::from_secs(30)),
            retries: self.retries.unwrap_or(3),
            protocol,
        })
    }
}

let client = Client::builder().timeout(Duration::from_secs(5)).build("https://api.example.com");
println!("{client:?}");
println!("{:?}", Client::builder().build(String::from("ftp://old")));
```

```output
Ok(Client { base_url: "https://api.example.com", timeout: 5s, retries: 3, protocol: Https })
Err("неизвестная схема в \"ftp://old\"")
```

Что здесь сделано намеренно:

- `build` принимает `impl Into<String>`: подходит и `&str`, и `String`, а владеющую строку не придётся копировать.
- `base_url()` возвращает `&str`, а не `&String`: вызывающему не важно, как строка хранится внутри.
- Поля `Client` приватные. Можно добавить новое поле, и код пользователей не сломается; с публичными полями это было бы несовместимое изменение.
- Построитель хранит необязательные параметры как `Option` и подставляет значения по умолчанию в `build`. Новый параметр добавляется методом, не меняя существующие вызовы.
- `#[non_exhaustive]` на `Protocol` заставляет код вне крейта писать в `match` ветку `_`. Добавление варианта `Ws` в следующей версии будет совместимым.

## Стандартные трейты

Пользователь ожидает, что публичный тип реализует то, что для него имеет смысл: `Debug` почти всегда, `Clone`, `PartialEq`, `Eq`, `Hash`, `Default`, `Display` для типов, которые показывают людям, `Send` и `Sync`, если нет причин против. Добавить трейт позже совместимо, а убрать — нет, поэтому не реализуйте `Copy` для типа, который может обзавестись полем `String`.

## Запечатанные трейты

Если трейт публичный, пользователи могут реализовать его для своих типов, и добавление нового метода без реализации по умолчанию сломает их код. Чтобы этого избежать, трейт «запечатывают»: он требует приватный супертрейт, который нельзя реализовать вне крейта.

```rust
mod shape {
    mod private {
        pub trait Sealed {}
    }

    pub trait Shape: private::Sealed {
        fn area(&self) -> f64;
    }

    pub struct Square(pub f64);
    impl private::Sealed for Square {}
    impl Shape for Square {
        fn area(&self) -> f64 {
            self.0 * self.0
        }
    }
}

use shape::Shape;
println!("{}", shape::Square(3.0).area());
```

```output
9
```

## Типичные ошибки

Принимать `&String` или `&Vec<T>` вместо `&str` и `&[T]`. Первые ограничивают вызывающего без всякой пользы.

Возвращать `impl Trait` или `Box<dyn Trait>` там, где можно вернуть конкретный тип. Пользователь теряет доступ к методам типа и к трейтам, которые вы не перечислили.

Делать поля публичными ради удобства. Это фиксирует внутреннее устройство типа в публичном API навсегда.

## Упражнения

1. Пройдите по публичным функциям своей библиотеки и замените `&String`, `&Vec<T>` и `String` в аргументах на `&str`, `&[T]` и `impl Into<String>` там, где это уместно.
2. Добавьте `#[non_exhaustive]` к публичной структуре с публичными полями и посмотрите, как изменилось её создание снаружи крейта.
3. Проверьте свою библиотеку по чек-листу Rust API Guidelines и выпишите три пункта, которые она нарушает.

## Источники

- [Rust API Guidelines](https://rust-lang.github.io/api-guidelines/)
- [Rust API Guidelines: Checklist](https://rust-lang.github.io/api-guidelines/checklist.html)
- [The Rust Reference: The non_exhaustive attribute](https://doc.rust-lang.org/reference/attributes/type_system.html#the-non_exhaustive-attribute)
- [The Cargo Book: SemVer Compatibility](https://doc.rust-lang.org/cargo/reference/semver.html)
