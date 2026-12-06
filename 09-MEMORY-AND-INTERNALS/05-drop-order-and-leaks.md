---
id: drop-order-and-leaks
type: lesson
title: "Порядок Drop и утечки памяти"
level: advanced
status: review
prerequisites: [drop-and-raii, rc-and-arc]
edition: 2024
---

# Порядок Drop и утечки памяти

Урок [«Drop и RAII»](../04-OWNERSHIP-SYSTEM/09-drop-and-raii.md) показал, что значение уничтожается при выходе из области видимости. Здесь подробности: в каком порядке уничтожаются переменные, поля и временные значения, и почему утечка памяти в Rust считается безопасной.

## Что вы узнаете

- Порядок уничтожения локальных переменных, полей структуры и элементов коллекций.
- Когда уничтожаются временные значения и почему это важно для блокировок.
- Как утечка возникает в безопасном коде и когда она делается намеренно через `mem::forget` и `Box::leak`.

## Порядок

```rust
struct Noisy(&'static str);

impl Drop for Noisy {
    fn drop(&mut self) {
        println!("drop {}", self.0);
    }
}

struct Pair {
    first: Noisy,
    second: Noisy,
}

{
    let _a = Noisy("a");
    let _b = Noisy("b");
    let _pair = Pair { first: Noisy("pair.first"), second: Noisy("pair.second") };
    let _v = vec![Noisy("v[0]"), Noisy("v[1]")];
}
```

```output
drop v[0]
drop v[1]
drop pair.first
drop pair.second
drop b
drop a
```

Правила такие:

- локальные переменные уничтожаются в обратном порядке объявления: последняя объявленная — первой;
- поля структуры — в порядке объявления, сверху вниз;
- элементы `Vec`, массивов и кортежей — от первого к последнему.

Обратный порядок для переменных нужен потому, что поздняя переменная может ссылаться на раннюю. Порядок полей зафиксирован и может быть важен: если одно поле должно пережить другое, объявите его ниже.

## Временные значения

Временное значение в выражении живёт до конца инструкции, а не до конца блока. Это влияет на блокировки:

```rust
use std::sync::Mutex;

let data = Mutex::new(vec![1, 2, 3]);

let len = data.lock().unwrap().len();
data.lock().unwrap().push(4);
println!("{len} {}", data.lock().unwrap().len());

let guard = data.lock().unwrap();
println!("{}", guard[0]);
drop(guard);
data.lock().unwrap().push(5);
println!("{:?}", data.lock().unwrap());
```

```output
3 4
1
[1, 2, 3, 4, 5]
```

В первых строках защита блокировки — временное значение, и она отпускается в конце инструкции. Во втором случае `guard` живёт до явного `drop`. Без `drop(guard)` следующий `lock()` в том же потоке заблокировал бы программу навсегда.

Особый случай — `match` и `if let`: временные значения в проверяемом выражении живут до конца всей конструкции. В редакции 2024 для `if let` это изменено: временные значения уничтожаются до ветки `else`.

## Утечки в безопасном коде

Rust не гарантирует отсутствие утечек. Значение, на которое никто не ссылается, но которое не уничтожено, — это утечка, и её можно получить без `unsafe`:

```rust
use std::cell::RefCell;
use std::rc::Rc;

struct Node {
    next: RefCell<Option<Rc<Node>>>,
}

impl Drop for Node {
    fn drop(&mut self) {
        println!("drop node");
    }
}

let a = Rc::new(Node { next: RefCell::new(None) });
let b = Rc::new(Node { next: RefCell::new(Some(Rc::clone(&a))) });
*a.next.borrow_mut() = Some(Rc::clone(&b));
println!("{} {}", Rc::strong_count(&a), Rc::strong_count(&b));
```

```output
2 2
```

Строки «drop node» не появилось: `a` и `b` ссылаются друг на друга, счётчики не опускаются до нуля, и память не освобождается до конца процесса. Утечка безопасна в смысле Rust: она не приводит к чтению освобождённой памяти. Поэтому `std::mem::forget` — безопасная функция, и `unsafe`-код не может полагаться на то, что `Drop` обязательно будет вызван.

## Намеренная утечка

```rust
let config: &'static str = Box::leak(String::from("prod").into_boxed_str());
println!("{config}");

let v = vec![1, 2, 3];
std::mem::forget(v);
```

```output
prod
```

`Box::leak` превращает `Box<T>` в `&'static mut T`. Это полезно для данных, которые создаются один раз при старте и живут всю программу: конфигурация, разобранные аргументы. `mem::forget` отказывается от уничтожения значения; его применяют при передаче владения через FFI, когда освобождать будет другая сторона.

## Типичные ошибки

Держать защиту блокировки в переменной дольше нужного и вызывать в том же блоке функцию, которая берёт ту же блокировку. Результат — взаимная блокировка.

Писать `let _ = data.lock().unwrap();`, ожидая, что блокировка удержится до конца блока. `_` не связывает значение, и защита уничтожается сразу. Нужно имя: `let _guard = ...`.

Строить двусторонние связи на `Rc` без `Weak`.

## Упражнения

1. Добавьте в `Pair` третье поле и проверьте порядок вызовов `drop`.
2. Исправьте цикл из `Node` с помощью `Weak` и убедитесь, что оба `drop node` печатаются.
3. Сравните поведение `let _ = Noisy("x");` и `let _x = Noisy("x");` внутри блока.

## Источники

- [The Rust Reference: Destructors](https://doc.rust-lang.org/reference/destructors.html)
- [The Rust Reference: Temporary scopes](https://doc.rust-lang.org/reference/destructors.html#temporary-scopes)
- [The Rust Edition Guide: if let temporary scope](https://doc.rust-lang.org/edition-guide/rust-2024/temporary-if-let-scope.html)
- [`std::mem::forget`](https://doc.rust-lang.org/std/mem/fn.forget.html)
- [The Rustonomicon: Leaking](https://doc.rust-lang.org/nomicon/leaking.html)
