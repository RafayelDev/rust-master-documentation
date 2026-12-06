---
id: interior-mutability
type: lesson
title: "Внутренняя изменяемость: Cell и RefCell"
level: intermediate
status: review
prerequisites: [rc-and-arc, references-and-borrowing]
edition: 2024
---

# Внутренняя изменяемость: Cell и RefCell

Правило заимствования запрещает менять значение через `&T`. Иногда это мешает: счётчик обращений внутри кеша, ленивое вычисление поля, общий список подписчиков за `Rc`. Типы с внутренней изменяемостью разрешают изменение через общую ссылку и при этом сохраняют безопасность: `Cell` — тем, что никогда не выдаёт ссылку на содержимое, `RefCell` — проверкой правил заимствования во время выполнения.

## Что вы узнаете

- Менять `Copy`-значения через `&self` с помощью `Cell`.
- Брать изменяемое заимствование через `RefCell::borrow_mut` и понимать, когда оно паникует.
- Сочетать `Rc<RefCell<T>>` для разделяемых изменяемых данных.
- Выбирать между `Cell`, `RefCell`, `OnceCell` и их потокобезопасными аналогами.

## Cell

```rust
use std::cell::Cell;

struct Cache {
    value: u64,
    hits: Cell<u32>,
}

impl Cache {
    fn get(&self) -> u64 {
        self.hits.set(self.hits.get() + 1);
        self.value
    }
}

let c = Cache { value: 42, hits: Cell::new(0) };
c.get();
c.get();
println!("{} {}", c.get(), c.hits.get());
```

```output
42 3
```

`get` принимает `&self`, но меняет счётчик. `Cell<T>` не выдаёт ссылок на содержимое: значение можно только скопировать (`get`, для `T: Copy`), заменить (`set`, `replace`) или забрать (`take`). Раз ссылок нет, нечему и устареть, поэтому `Cell` не нуждается в проверках и ничего не стоит во время выполнения.

## RefCell

Для значений, которые нельзя дёшево копировать, нужен доступ по ссылке. `RefCell<T>` выдаёт `Ref<T>` (`borrow`) и `RefMut<T>` (`borrow_mut`) и считает активные заимствования:

```rust
use std::cell::RefCell;
use std::rc::Rc;

struct EventBus {
    log: Rc<RefCell<Vec<String>>>,
}

impl EventBus {
    fn publish(&self, event: &str) {
        self.log.borrow_mut().push(event.to_string());
    }
}

let log = Rc::new(RefCell::new(Vec::new()));
let a = EventBus { log: Rc::clone(&log) };
let b = EventBus { log: Rc::clone(&log) };
a.publish("вход");
b.publish("покупка");
a.publish("выход");
println!("{:?}", log.borrow());
println!("{}", log.borrow().len());
```

```output
["вход", "покупка", "выход"]
3
```

Два `EventBus` пишут в один журнал, хотя у каждого лишь общий указатель. Это типичное сочетание: `Rc` даёт разделяемое владение, `RefCell` — изменяемость.

## Паника при нарушении правил

Правила те же, что у обычных ссылок: много `borrow` одновременно или один `borrow_mut`. Разница в том, что нарушение обнаруживается не компилятором, а во время выполнения, и `RefCell` паникует:

```rust,should_panic
use std::cell::RefCell;

let data = RefCell::new(vec![1, 2, 3]);
let first = data.borrow();
data.borrow_mut().push(4);
println!("{}", first[0]);
```

Сообщение паники: `already borrowed: BorrowMutError`. Если конфликт возможен по логике программы, используйте `try_borrow_mut`, который возвращает `Result` вместо паники. Но чаще конфликт означает ошибку: заимствование `first` живёт дольше, чем нужно. Ограничивайте его блоком или вызывайте `borrow()` прямо в выражении.

## Какой тип выбрать

| Тип | Что хранит | Стоимость | Между потоками |
|---|---|---|---|
| `Cell<T>` | `Copy`-значения или замена целиком | Нет проверок | Нет, аналог — атомарные типы |
| `RefCell<T>` | Любые значения, доступ по ссылке | Счётчик заимствований | Нет, аналог — `Mutex`, `RwLock` |
| `OnceCell<T>` | Значение, которое задаётся один раз | Проверка «уже задано» | Нет, аналог — `OnceLock` |

`OnceCell` подходит для ленивой инициализации: `cell.get_or_init(|| дорогое_вычисление())` выполнит замыкание при первом обращении и вернёт сохранённое значение при следующих. Потокобезопасные варианты разобраны в уроке [«Mutex, RwLock и Arc»](../10-CONCURRENCY-AND-ASYNC/04-shared-state.md).

## Типичные ошибки

Делать каждое поле структуры `RefCell` вместо того, чтобы принимать `&mut self`. Внутренняя изменяемость оправдана, когда изменение — деталь реализации (кеш, счётчик) или когда без разделяемого владения не обойтись.

Держать `Ref` или `RefMut` в переменной дольше нужного, а потом вызывать метод, который снова заимствует то же значение. Получается паника, которую трудно заметить в тестах.

Ожидать, что `Rc<RefCell<T>>` можно передать в другой поток. Ни `Rc`, ни `RefCell` не реализуют `Sync`; нужен `Arc<Mutex<T>>`.

## Упражнения

1. Добавьте в `Cache` поле `last: RefCell<Option<String>>`, которое `get` обновляет при каждом вызове.
2. Перепишите пример с паникой так, чтобы он работал, не меняя порядок операций по смыслу.
3. Реализуйте ленивое поле `fn checksum(&self) -> u64` через `OnceCell`, которое вычисляется только при первом вызове.

## Источники

- [The Rust Programming Language, 15.5. RefCell<T> and the Interior Mutability Pattern](https://doc.rust-lang.org/book/ch15-05-interior-mutability.html)
- [`std::cell`](https://doc.rust-lang.org/std/cell/index.html)
- [`std::cell::OnceCell`](https://doc.rust-lang.org/std/cell/struct.OnceCell.html)
