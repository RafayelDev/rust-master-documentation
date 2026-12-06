---
id: phantom-and-typestate
type: lesson
title: "PhantomData и состояния в типах"
level: advanced
status: review
prerequisites: [generics, type-driven-design]
edition: 2024
---

# PhantomData и состояния в типах

Соединение, которое ещё не прошло аутентификацию, не должно отправлять запросы. Обычно это проверяют во время выполнения: флаг `authenticated` и ошибка, если он не выставлен. Можно иначе: сделать состояние параметром типа, и тогда `Connection<Anonymous>` просто не будет иметь метода `query`. Чтобы тип мог нести параметр, который не хранится ни в одном поле, нужен `PhantomData`.

## Что вы узнаете

- Зачем нужен `PhantomData<T>` и сколько он занимает.
- Кодировать состояния объекта в типах (typestate) так, чтобы недопустимые переходы не компилировались.
- Различать единицы измерения или идентификаторы разных сущностей с помощью фантомного параметра.

## PhantomData

Компилятор требует, чтобы каждый объявленный параметр типа где-то использовался. `struct Id<T> { raw: u64 }` не скомпилируется (E0392). `PhantomData<T>` — поле нулевого размера, которое «использует» `T`:

```rust
use std::marker::PhantomData;

struct User;
struct Order;

#[derive(Debug, Clone, Copy, PartialEq)]
struct Id<T> {
    raw: u64,
    _kind: PhantomData<T>,
}

impl<T> Id<T> {
    fn new(raw: u64) -> Self {
        Id { raw, _kind: PhantomData }
    }
}

fn load_user(id: Id<User>) -> String {
    format!("user #{}", id.raw)
}

let uid: Id<User> = Id::new(7);
let oid: Id<Order> = Id::new(7);
println!("{}", load_user(uid));
println!("{} {}", size_of::<Id<User>>(), oid.raw);
```

```output
user #7
8 7
```

`Id<User>` и `Id<Order>` — разные типы, хотя внутри одно и то же `u64`. Вызов `load_user(oid)` не скомпилируется (E0308). `PhantomData` ничего не занимает: размер `Id<T>` равен размеру `u64`.

## Состояния в типах

```rust
use std::marker::PhantomData;

struct Draft;
struct Review;
struct Published;

struct Post<State> {
    text: String,
    approvals: u8,
    _state: PhantomData<State>,
}

impl Post<Draft> {
    fn new(text: &str) -> Self {
        Post { text: text.into(), approvals: 0, _state: PhantomData }
    }
    fn edit(mut self, more: &str) -> Self {
        self.text.push_str(more);
        self
    }
    fn submit(self) -> Post<Review> {
        Post { text: self.text, approvals: 0, _state: PhantomData }
    }
}

impl Post<Review> {
    fn approve(mut self) -> Self {
        self.approvals += 1;
        self
    }
    fn publish(self) -> Result<Post<Published>, Post<Review>> {
        if self.approvals >= 2 {
            Ok(Post { text: self.text, approvals: self.approvals, _state: PhantomData })
        } else {
            Err(self)
        }
    }
}

impl Post<Published> {
    fn content(&self) -> &str {
        &self.text
    }
}

let review = Post::new("Привет").edit(", мир").submit().approve();
let review = match review.publish() {
    Ok(_) => unreachable!(),
    Err(r) => {
        println!("нужно ещё одобрение: {}", r.approvals);
        r
    }
};
let post = review.approve().publish().ok().unwrap();
println!("{}", post.content());
```

```output
нужно ещё одобрение: 1
Привет, мир
```

Методы объявлены в отдельных `impl` для каждого состояния. У `Post<Draft>` нет `content`, у `Post<Published>` нет `edit`. Переходы принимают `self` по значению: после `submit()` старый черновик перемещён, и отредактировать его уже нельзя. Ошибки, которые обычно ловят тестами, здесь ловит компилятор:

```rust,compile_fail,E0599
use std::marker::PhantomData;

struct Draft;
struct Post<State> {
    text: String,
    _state: PhantomData<State>,
}

let draft: Post<Draft> = Post { text: String::new(), _state: PhantomData };
println!("{}", draft.content());
```

## Когда это оправдано

Состояния в типах хороши, когда переходов немного и они известны при компиляции: построитель запроса (без URL нельзя вызвать `send`), протокол рукопожатия, драйвер устройства (нельзя писать в не настроенный вывод). Встраиваемые HAL-крейты активно используют этот приём для пинов микроконтроллеров.

Если состояние приходит из базы данных или сети и заранее неизвестно, перечисление с `match` проще: в типах нельзя выразить «то, что сейчас лежит в таблице».

## Типичные ошибки

Делать переходы через `&mut self`. Тогда старое значение остаётся доступным в прежнем состоянии, и гарантия теряется. Переход должен потреблять `self`.

Плодить состояния для каждого флага. Пять независимых флагов дают 32 комбинации типов; такую модель трудно сопровождать.

Забыть, что `PhantomData<T>` влияет на авто-трейты и проверку уничтожения: `PhantomData<*const T>` делает тип `!Send`. Для маркеров состояния без данных обычно пишут `PhantomData<State>` с типами без полей, и это безопасно.

## Упражнения

1. Добавьте состояние `Rejected` и переход `reject(self, reason: &str) -> Post<Rejected>`.
2. Сделайте построитель `RequestBuilder<NoUrl>` / `RequestBuilder<HasUrl>`, у которого `send` есть только после `url(...)`.
3. Объявите `Length<Unit>` с единицами `Meters` и `Feet` и реализуйте сложение только для одинаковых единиц.

## Источники

- [`std::marker::PhantomData`](https://doc.rust-lang.org/std/marker/struct.PhantomData.html)
- [The Rustonomicon: PhantomData](https://doc.rust-lang.org/nomicon/phantom-data.html)
- [The Rust Programming Language, 18.3. Implementing an Object-Oriented Design Pattern](https://doc.rust-lang.org/book/ch18-03-oo-design-patterns.html)
- [The Embedded Rust Book: Typestate Programming](https://docs.rust-embedded.org/book/static-guarantees/typestate-programming.html)
