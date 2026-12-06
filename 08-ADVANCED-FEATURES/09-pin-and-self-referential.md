---
id: pin-and-self-referential
type: lesson
title: "Pin и самоссылающиеся типы"
level: advanced
status: review
prerequisites: [smart-pointers-box, move-copy-clone]
edition: 2024
---

# Pin и самоссылающиеся типы

Перемещение в Rust копирует байты значения на новое место. Для почти всех типов это безопасно. Исключение — тип, который хранит указатель на собственное поле: после перемещения указатель смотрит на старый адрес. Такие типы генерирует компилятор для `async fn`, и `Pin` — это способ пообещать, что значение больше не будет перемещено.

## Что вы узнаете

- Почему самоссылающийся тип ломается при перемещении.
- Что гарантирует `Pin<P>` и чем `Unpin` отличается от `!Unpin`.
- Как закрепить значение через `Box::pin` и `pin!`.
- Где вы встретите `Pin` на практике.

## Проблема

```rust
struct SelfRef {
    data: [u8; 4],
    ptr: *const u8,
}

impl SelfRef {
    fn new() -> Self {
        SelfRef { data: [1, 2, 3, 4], ptr: std::ptr::null() }
    }
    fn init(&mut self) {
        self.ptr = self.data.as_ptr();
    }
    fn points_to_self(&self) -> bool {
        self.ptr == self.data.as_ptr()
    }
}

let mut a = SelfRef::new();
a.init();
println!("{}", a.points_to_self());

let b = a;
println!("{}", b.points_to_self());
```

```output
true
false
```

После `let b = a` поле `ptr` по-прежнему хранит адрес `a.data`, хотя данные теперь лежат в `b`. Чтение через такой указатель было бы ошибкой использования после освобождения. Пример безопасен только потому, что указатель сравнивается, а не разыменовывается.

С обычными ссылками такой тип не написать: компилятор не позволит структуре хранить ссылку на собственное поле. Но компилятор сам генерирует такие типы для `async fn`: если в асинхронной функции ссылка на локальную переменную живёт через `.await`, состояние этой функции хранит и переменную, и ссылку на неё.

## Pin

`Pin<P>` оборачивает указатель (`Box<T>`, `&mut T`) и запрещает получать из него `&mut T` безопасным кодом, если `T` не реализует `Unpin`. Без `&mut T` нельзя ни переместить значение через `mem::swap`, ни заменить его. Значит, адрес остаётся прежним до уничтожения.

```rust
use std::marker::PhantomPinned;
use std::pin::Pin;

struct Pinned {
    data: String,
    _pin: PhantomPinned,
}

let boxed: Pin<Box<Pinned>> = Box::pin(Pinned { data: "закреплено".into(), _pin: PhantomPinned });
println!("{}", boxed.data);
let addr_before = &boxed.data as *const String;
let moved = boxed;
let addr_after = &moved.data as *const String;
println!("{}", addr_before == addr_after);
```

```output
закреплено
true
```

Перемещается `Pin<Box<...>>` — указатель, — а данные в куче остаются на месте. `PhantomPinned` делает тип `!Unpin`, то есть отказывается от свободного перемещения.

## Unpin

Почти все типы реализуют `Unpin` автоматически: `i32`, `String`, `Vec<T>`, ваши структуры из таких полей. Для них `Pin` ничего не ограничивает: `Pin::new(&mut x)` создаётся безопасно, а `get_mut` возвращает `&mut T`. `Unpin` не реализуют только типы, которые явно отказались от него через `PhantomPinned`, и футуры, сгенерированные из `async fn` и `async` блоков.

## Где вы это встретите

Метод `Future::poll` принимает `self: Pin<&mut Self>`. Обычно этим занимается асинхронная среда выполнения, но иногда `Pin` появляется в вашем коде:

```rust
use std::future::Future;
use std::pin::{pin, Pin};

fn boxed_task(n: u32) -> Pin<Box<dyn Future<Output = u32>>> {
    Box::pin(async move { n * 2 })
}

let tasks = vec![boxed_task(1), boxed_task(2)];
println!("{}", tasks.len());

let fut = pin!(async { 7 });
let _: Pin<&mut _> = fut;
```

```output
2
```

- `Pin<Box<dyn Future>>` — способ хранить разнородные футуры в одной коллекции или вернуть футуру из трейта.
- `pin!` закрепляет значение на стеке без выделения памяти; это нужно, например, чтобы вызвать `poll` вручную или передать футуру в `select!`.

Механика запуска футур разобрана в уроке [«Future и исполнители»](../10-CONCURRENCY-AND-ASYNC/09-futures-and-executors.md).

## Типичные ошибки

Пытаться писать самоссылающиеся структуры вручную через `Pin` и сырые указатели. Это требует `unsafe` и аккуратной проекции полей; для таких задач есть крейты `ouroboros` и `self_cell`, а чаще хватает индексов вместо указателей.

Думать, что `Pin<&mut T>` запрещает менять `T`. Он запрещает перемещать `T`. Изменять поля через безопасные методы можно.

Писать `Box::pin(fut).await` по привычке. Ожидание через `.await` закрепляет футуру само; явный `Box::pin` нужен для хранения или стирания типа.

## Упражнения

1. Добавьте в `SelfRef` метод, который разыменовывает `ptr`, и объясните, почему после перемещения вызов был бы неопределённым поведением.
2. Сделайте `Vec<Pin<Box<dyn Future<Output = String>>>>` из трёх `async` блоков разной формы.
3. Проверьте, реализует ли `String` трейт `Unpin`, с помощью функции `fn assert_unpin<T: Unpin>() {}`.

## Источники

- [`std::pin`](https://doc.rust-lang.org/std/pin/index.html)
- [`std::pin::pin!`](https://doc.rust-lang.org/std/pin/macro.pin.html)
- [The Rust Programming Language, 17.5. Digging Into the Traits for Async](https://doc.rust-lang.org/book/ch17-05-traits-for-async.html)
