---
id: rc-and-arc
type: lesson
title: "Rc и Arc: разделяемое владение"
level: intermediate
status: review
prerequisites: [smart-pointers-box]
edition: 2024
---

# Rc и Arc: разделяемое владение

У значения в Rust один владелец. Иногда это неудобно: узел графа нужен нескольким соседям, конфигурацию читают десять компонентов, и неясно, кто из них должен её уничтожить. `Rc<T>` решает это подсчётом ссылок: каждый клон увеличивает счётчик, каждое уничтожение уменьшает, а значение освобождается, когда счётчик доходит до нуля. `Arc<T>` делает то же самое между потоками.

## Что вы узнаете

- Разделять владение значением через `Rc::clone`.
- Отличать `Rc` от `Arc` и понимать, почему `Rc` нельзя передать в другой поток.
- Избегать утечек из-за циклических ссылок с помощью `Weak`.

## Rc

```rust
use std::rc::Rc;

#[derive(Debug)]
struct Config {
    db_url: String,
}

struct Repo {
    config: Rc<Config>,
}

struct Mailer {
    config: Rc<Config>,
}

let config = Rc::new(Config { db_url: "postgres://localhost/app".into() });
let repo = Repo { config: Rc::clone(&config) };
let mailer = Mailer { config: Rc::clone(&config) };
println!("{}", Rc::strong_count(&config));

drop(repo);
println!("{}", Rc::strong_count(&config));
println!("{}", mailer.config.db_url);
```

```output
3
2
postgres://localhost/app
```

`Rc::clone(&config)` не копирует `Config`, а увеличивает счётчик и возвращает ещё один указатель на те же данные. Запись `Rc::clone(&x)` вместо `x.clone()` принята в сообществе: она сразу показывает, что клонирование дешёвое.

Через `Rc<T>` можно только читать: он даёт `&T`, а не `&mut T`. Если разделяемые данные нужно менять, `Rc` сочетают с `RefCell` из урока [«Внутренняя изменяемость»](03-interior-mutability.md).

## Arc и потоки

```rust
use std::sync::Arc;
use std::thread;

let words = Arc::new(vec!["альфа", "бета", "гамма"]);
let mut handles = Vec::new();
for i in 0..3 {
    let words = Arc::clone(&words);
    handles.push(thread::spawn(move || words[i].chars().count()));
}
let total: usize = handles.into_iter().map(|h| h.join().unwrap()).sum();
println!("{total}");
```

```output
14
```

`Arc` (atomically reference counted) меняет счётчик атомарными операциями, поэтому безопасен между потоками. `Rc` использует обычные операции и не реализует `Send`: попытка передать его в `thread::spawn` закончится ошибкой E0277. Атомарные операции дороже, поэтому в однопоточном коде берут `Rc`.

## Циклы и Weak

Два `Rc`, указывающих друг на друга, никогда не освободятся: счётчик каждого не опустится ниже единицы. Для обратных ссылок (ребёнок → родитель, подписчик → источник) используют `Weak<T>`: он не удерживает значение, а получить доступ можно через `upgrade()`, который вернёт `None`, если значение уже уничтожено.

```rust
use std::cell::RefCell;
use std::rc::{Rc, Weak};

struct Node {
    name: String,
    parent: RefCell<Weak<Node>>,
    children: RefCell<Vec<Rc<Node>>>,
}

let root = Rc::new(Node { name: "root".into(), parent: RefCell::new(Weak::new()), children: RefCell::new(vec![]) });
let leaf = Rc::new(Node { name: "leaf".into(), parent: RefCell::new(Weak::new()), children: RefCell::new(vec![]) });

*leaf.parent.borrow_mut() = Rc::downgrade(&root);
root.children.borrow_mut().push(Rc::clone(&leaf));

let parent_name = leaf.parent.borrow().upgrade().map(|p| p.name.clone());
println!("{parent_name:?}");
println!("strong={} weak={}", Rc::strong_count(&root), Rc::weak_count(&root));

drop(root);
println!("{:?}", leaf.parent.borrow().upgrade().map(|p| p.name.clone()));
```

```output
Some("root")
strong=1 weak=1
None
```

После `drop(root)` сильных ссылок на корень не осталось, узел уничтожен, и `upgrade()` возвращает `None`. Если бы `parent` был `Rc`, корень и лист держали бы друг друга вечно.

## Типичные ошибки

Тянуться к `Rc` при первой ошибке заимствования. Часто достаточно изменить структуру данных: хранить индексы в `Vec` вместо указателей, передавать ссылку в функцию вместо хранения.

Использовать `Arc` в однопоточном коде «на всякий случай». Это лишние атомарные операции на каждом клоне.

Создавать цикл из `Rc` и не замечать утечки. Компилятор её не обнаружит, а `Drop` у элементов цикла не вызовется.

## Упражнения

1. Напишите граф из трёх узлов, где каждый хранит `Vec<Rc<Node>>` соседей, и выведите счётчики ссылок.
2. Сделайте цикл из двух `Rc<RefCell<...>>` и убедитесь через `Drop` с `println!`, что память не освобождается. Исправьте цикл с помощью `Weak`.
3. Перепишите пример с потоками так, чтобы каждый поток считал длину своего слова в байтах, и объясните, почему сумма отличается.

## Источники

- [The Rust Programming Language, 15.4. Rc<T>, the Reference Counted Smart Pointer](https://doc.rust-lang.org/book/ch15-04-rc.html)
- [The Rust Programming Language, 15.6. Reference Cycles Can Leak Memory](https://doc.rust-lang.org/book/ch15-06-reference-cycles.html)
- [`std::rc`](https://doc.rust-lang.org/std/rc/index.html)
- [`std::sync::Arc`](https://doc.rust-lang.org/std/sync/struct.Arc.html)
