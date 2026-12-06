---
id: advanced-lifetimes
type: lesson
title: "Продвинутые времена жизни: 'static, вариантность, HRTB"
level: advanced
status: review
prerequisites: [lifetime-elision]
edition: 2024
---

# Продвинутые времена жизни: 'static, вариантность, HRTB

Ограничение `T: 'static` в сигнатуре `thread::spawn` не означает, что значение должно жить вечно. Запись `for<'a> Fn(&'a str)` не опечатка. А `&mut Vec<&'static str>` нельзя передать туда, где ждут `&mut Vec<&'a str>`, хотя `&'static str` можно передать куда угодно. За всеми тремя фактами стоят понятия, которые встречаются в библиотечном коде и в сообщениях компилятора.

## Что вы узнаете

- Отличать ссылку `&'static T` от ограничения `T: 'static`.
- Объяснить, что такое вариантность (variance) и почему `&mut T` инвариантен по `T`.
- Читать и писать ограничения высшего ранга (HRTB) `for<'a>`.

## &'static T и T: 'static

`&'static T` — ссылка, действительная всё время работы программы: на строковый литерал, на `static`, на значение, намеренно «утёкшее» через `Box::leak`.

`T: 'static` — ограничение на тип: в `T` нет ссылок с временем жизни короче `'static`. Тип, который владеет всеми своими данными, удовлетворяет ему: `String`, `Vec<u8>`, `i32`, `Box<dyn Fn()>` без захваченных ссылок. Само значение при этом может быть уничтожено в любой момент.

```rust
use std::thread;

fn spawn_owned<T: Send + 'static>(value: T) -> thread::JoinHandle<T> {
    thread::spawn(move || value)
}

let name = String::from("worker");
let h = spawn_owned(name);
println!("{}", h.join().unwrap());
```

```output
worker
```

`String` удовлетворяет `'static`, хотя создана в `main` и уничтожится, когда закончится. А вот `&name` не прошла бы: ссылка на локальную переменную может пережить её, если поток работает дольше `main`. Отсюда частый совет при ошибке `borrowed value does not live long enough` в `spawn`: передайте значение по владению или используйте `thread::scope`.

## Вариантность

Время жизни `'static` длиннее любого другого, поэтому `&'static str` можно использовать там, где ожидают `&'a str`: компилятор «укорачивает» время жизни. Это называется ковариантностью: `&'a T` ковариантен по `'a` и по `T`.

С изменяемыми ссылками так нельзя:

```rust,compile_fail,E0597
fn push_short<'a>(v: &mut Vec<&'a str>, s: &'a str) {
    v.push(s);
}

let mut words: Vec<&'static str> = vec!["static"];
{
    let local = String::from("local");
    push_short(&mut words, &local);
}
println!("{words:?}");
```

Если бы `&mut Vec<&'static str>` приводился к `&mut Vec<&'a str>`, функция записала бы в вектор короткоживущую ссылку, а после блока `words` содержал бы висячую ссылку, хотя тип обещает `'static`. Поэтому `&mut T` инвариантен по `T`: типы должны совпадать точно. То же для `Cell<T>` и `RefCell<T>`.

Сводка для самых частых типов:

| Тип | По `'a` | По `T` |
|---|---|---|
| `&'a T` | ковариантен | ковариантен |
| `&'a mut T` | ковариантен | инвариантен |
| `Box<T>`, `Vec<T>` | — | ковариантен |
| `Cell<T>`, `RefCell<T>` | — | инвариантен |
| `fn(T) -> U` | — | контравариантен по `T`, ковариантен по `U` |

На практике вариантность всплывает в двух случаях: в сообщениях компилятора вида `lifetime may not live long enough` при работе с `&mut` и при написании своих типов с сырыми указателями и `PhantomData`. Второму посвящён урок «PhantomData и состояния в типах» главы 08.

## Ограничения высшего ранга

Функция принимает замыкание, которое вызывается со ссылкой на локальную переменную. Какое время жизни написать для параметра замыкания? Конкретное `'a` из сигнатуры не подходит: локальная переменная существует только внутри функции. Нужно сказать, что замыкание работает для ссылки с любым временем жизни:

```rust
fn apply_to_lines<F>(text: &str, f: F) -> Vec<usize>
where
    F: for<'a> Fn(&'a str) -> usize,
{
    let owned = text.to_uppercase();
    owned.lines().map(|line| f(line)).collect()
}

let lens = apply_to_lines("ab\ncde", |s| s.len());
println!("{lens:?}");
```

```output
[2, 3]
```

`for<'a>` читается «для любого `'a`». Это ограничение высшего ранга (higher-ranked trait bound, HRTB). Чаще всего его не пишут явно: `F: Fn(&str) -> usize` компилятор разворачивает в ту же запись по правилам вывода. Явный `for<'a>` нужен, когда время жизни упоминается дважды, например `for<'a> Fn(&'a str) -> &'a str`, или в ограничениях на трейты вне замыканий, например `for<'a> &'a T: IntoIterator`.

## Типичные ошибки

Читать `T: 'static` как «живёт вечно» и пытаться сделать все значения `static`. Передайте значение во владение, и ограничение выполнится.

Использовать `Box::leak`, чтобы получить `&'static` и избавиться от ошибки. Память никогда не освободится. Это оправдано для конфигурации, загружаемой один раз при старте, но не для данных, которые создаются в цикле.

Добавлять `'static` к ссылкам в параметрах функции, чтобы компилятор «отстал». Функция становится непригодной для любых данных, кроме литералов.

## Упражнения

1. Какие из типов удовлетворяют `'static`: `String`, `&'static str`, `&'a str`, `Vec<&'static str>`, `Box<dyn Fn() + 'a>`?
2. Перепишите пример с `push_short` так, чтобы он компилировался, изменив только тип вектора `words`.
3. Напишите функцию `fn find_by<F>(items: &[String], pred: F) -> Option<&String>`, где `pred` принимает `&str`. Нужен ли здесь явный `for<'a>`?

## Источники

- [The Rustonomicon: Subtyping and Variance](https://doc.rust-lang.org/nomicon/subtyping.html)
- [The Rustonomicon: Higher-Rank Trait Bounds](https://doc.rust-lang.org/nomicon/hrtb.html)
- [The Rust Reference: Subtyping and Variance](https://doc.rust-lang.org/reference/subtyping.html)
- [The Rust Reference: Trait and lifetime bounds](https://doc.rust-lang.org/reference/trait-bounds.html)
