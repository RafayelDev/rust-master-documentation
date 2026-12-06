---
id: type-driven-design
type: lesson
title: "Проектирование через типы: newtype и недопустимые состояния"
level: intermediate
status: review
prerequisites: [enums, methods-and-impl]
edition: 2024
---

# Проектирование через типы: newtype и недопустимые состояния

Функция `fn transfer(from: u64, to: u64, amount: u64)` компилируется, даже если перепутать порядок аргументов. Проверка «email содержит @» повторяется в десяти местах, и в одиннадцатом её забыли. Обе проблемы решаются одинаково: перенести правило из головы программиста в тип, и тогда компилятор проверит его во всех местах.

## Что вы узнаете

- Создавать типы-обёртки (newtype), чтобы различать значения с одинаковым представлением.
- Проверять данные один раз при создании значения («разбор, а не проверка»).
- Описывать состояния перечислением так, чтобы недопустимые комбинации нельзя было выразить.

## Newtype

```rust
#[derive(Debug, Clone, Copy, PartialEq)]
struct AccountId(u64);

#[derive(Debug, Clone, Copy, PartialEq, PartialOrd)]
struct Cents(u64);

fn transfer(from: AccountId, to: AccountId, amount: Cents) -> String {
    format!("{:?} -> {:?}: {} коп.", from, to, amount.0)
}

let alice = AccountId(17);
let bob = AccountId(42);
println!("{}", transfer(alice, bob, Cents(1500)));
```

```output
AccountId(17) -> AccountId(42): 1500 коп.
```

Теперь `transfer(alice, Cents(1500), bob)` не скомпилируется: типы не совпадают. В памяти `AccountId` занимает столько же, сколько `u64`, и никаких затрат во время выполнения обёртка не добавляет.

Newtype решает и другие задачи. Он позволяет реализовать чужой трейт для чужого типа (правило сироты, урок «Когерентность и правило сироты» главы 07), скрыть внутреннее представление и ограничить набор операций. Для `Cents` можно реализовать сложение, но не умножение двух сумм друг на друга.

## Разбор, а не проверка

Вместо функции `fn is_valid_email(s: &str) -> bool`, результат которой легко проигнорировать, сделайте тип, который можно создать только из корректной строки:

```rust
#[derive(Debug, Clone, PartialEq)]
pub struct Email(String);

impl Email {
    pub fn parse(s: &str) -> Result<Self, String> {
        let s = s.trim();
        match s.split_once('@') {
            Some((user, domain)) if !user.is_empty() && domain.contains('.') => {
                Ok(Email(s.to_lowercase()))
            }
            _ => Err(format!("некорректный адрес: {s}")),
        }
    }

    pub fn as_str(&self) -> &str {
        &self.0
    }
}

fn send_welcome(to: &Email) -> String {
    format!("письмо отправлено на {}", to.as_str())
}

match Email::parse(" Ann@Example.com ") {
    Ok(e) => println!("{}", send_welcome(&e)),
    Err(msg) => println!("{msg}"),
}
println!("{:?}", Email::parse("no-at-sign"));
```

```output
письмо отправлено на ann@example.com
Err("некорректный адрес: no-at-sign")
```

Поле `Email` приватное, поэтому снаружи модуля значение можно получить только через `parse`. Функция `send_welcome` принимает `&Email` и не проверяет адрес: проверка уже случилась при создании. Этот подход называют «parse, don't validate»: на границе программы данные разбираются в точные типы, а внутри работают уже с ними.

## Недопустимые состояния невыразимы

Структура с флагами допускает бессмысленные комбинации:

```rust
struct UploadFlags {
    started: bool,
    finished: bool,
    bytes_sent: u64,
    error: Option<String>,
}
let odd = UploadFlags { started: false, finished: true, bytes_sent: 10, error: Some("x".into()) };
println!("{} {} {} {:?}", odd.started, odd.finished, odd.bytes_sent, odd.error);
```

```output
false true 10 Some("x")
```

Загрузка не начата, но завершена с ошибкой и отправила 10 байт. Перечисление оставляет только реальные состояния:

```rust
enum Upload {
    Pending,
    InProgress { bytes_sent: u64 },
    Done { total: u64 },
    Failed { error: String, bytes_sent: u64 },
}

fn progress(u: &Upload) -> String {
    match u {
        Upload::Pending => "ожидает".into(),
        Upload::InProgress { bytes_sent } => format!("{bytes_sent} байт"),
        Upload::Done { total } => format!("готово, {total} байт"),
        Upload::Failed { error, bytes_sent } => format!("ошибка после {bytes_sent} байт: {error}"),
    }
}

println!("{}", progress(&Upload::InProgress { bytes_sent: 512 }));
println!("{}", progress(&Upload::Failed { error: "timeout".into(), bytes_sent: 900 }));
```

```output
512 байт
ошибка после 900 байт: timeout
```

Каждое поле существует только в том состоянии, где имеет смысл, и `match` заставляет обработать все состояния. Следующий шаг — сделать переходы между состояниями проверяемыми при компиляции; об этом урок [«PhantomData и состояния в типах»](../08-ADVANCED-FEATURES/10-phantom-and-typestate.md).

## Типичные ошибки

Оставлять поле newtype публичным: `pub struct Email(pub String)`. Тогда любой код создаст `Email("мусор".into())`, и гарантия пропадает. Делайте поле приватным и давайте конструктор.

Плодить обёртки там, где путаницы нет. Newtype для каждого `u32` в программе только усложняет код. Обёртка оправдана, когда у значений одинаковое представление, но разный смысл, или когда у значения есть правило корректности.

Возвращать `bool` из проверки и надеяться, что вызывающий код его проверит. Возвращайте `Result` с типом, который подтверждает проверку.

## Упражнения

1. Создайте тип `Percent`, который можно получить только из значения от 0 до 100, и реализуйте для него `Display`.
2. Опишите заказ в интернет-магазине перечислением состояний: создан, оплачен (с номером платежа), отправлен (с трек-номером), отменён (с причиной).
3. Найдите в своём коде функцию с двумя параметрами одного типа, которые легко перепутать, и замените их обёртками.

## Источники

- [The Rust Programming Language, 20.3. Using the Newtype Pattern](https://doc.rust-lang.org/book/ch20-03-advanced-types.html#using-the-newtype-pattern-for-type-safety-and-abstraction)
- [Rust API Guidelines: Type safety](https://rust-lang.github.io/api-guidelines/type-safety.html)
- [Rust Design Patterns: Newtype](https://rust-unofficial.github.io/patterns/patterns/behavioural/newtype.html)
