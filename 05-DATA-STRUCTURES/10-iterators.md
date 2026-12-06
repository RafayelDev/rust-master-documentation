---
id: iterators
type: lesson
title: "Итераторы"
level: beginner
status: review
prerequisites: [vec, option]
edition: 2024
---

# Итераторы

Итератор (iterator) — значение, которое выдаёт элементы по одному через метод `next`. Цепочка вроде `orders.iter().filter(...).map(...).sum()` читается как описание задачи, а компилируется в такой же цикл, какой вы написали бы вручную. В идиоматичном Rust итераторы встречаются чаще, чем циклы с индексами.

## Что вы узнаете

- Различать `iter`, `iter_mut` и `into_iter`.
- Строить цепочки из адаптеров (`map`, `filter`, `enumerate`, `zip`, `take`) и потребителей (`sum`, `collect`, `fold`, `find`, `any`).
- Понимать ленивость итераторов.
- Собирать результат в нужную коллекцию через `collect`.

## Трейт Iterator

Итератор — любой тип, реализующий трейт `Iterator` с одним обязательным методом:

```rust
let v = vec![10, 20];
let mut it = v.iter();
println!("{:?}", it.next());
println!("{:?}", it.next());
println!("{:?}", it.next());
```

```output
Some(10)
Some(20)
None
```

`next` возвращает `Some(элемент)`, пока элементы есть, и `None`, когда они кончились. Цикл `for` вызывает `next` за вас. Остальные десятки методов трейта (`map`, `filter`, `sum`) реализованы поверх `next`.

## Три способа получить итератор

| Вызов | Тип элементов | Что происходит с коллекцией |
|---|---|---|
| `v.iter()` | `&T` | остаётся у владельца, только чтение |
| `v.iter_mut()` | `&mut T` | можно изменять элементы на месте |
| `v.into_iter()` | `T` | коллекция перемещается и разбирается |

`for x in &v` равносильно `for x in v.iter()`, `for x in &mut v` — `v.iter_mut()`, `for x in v` — `v.into_iter()`.

## Адаптеры и потребители

```rust
struct Order {
    customer: &'static str,
    amount: u32,
    paid: bool,
}

let orders = vec![
    Order { customer: "ann", amount: 120, paid: true },
    Order { customer: "bob", amount: 80, paid: false },
    Order { customer: "ann", amount: 45, paid: true },
    Order { customer: "cid", amount: 300, paid: true },
];

let revenue: u32 = orders.iter().filter(|o| o.paid).map(|o| o.amount).sum();
let big: Vec<&str> = orders.iter().filter(|o| o.amount > 100).map(|o| o.customer).collect();
let has_unpaid = orders.iter().any(|o| !o.paid);
let first_cid = orders.iter().position(|o| o.customer == "cid");
let max = orders.iter().max_by_key(|o| o.amount).map(|o| o.customer);

println!("{revenue} {big:?} {has_unpaid} {first_cid:?} {max:?}");
```

```output
465 ["ann", "cid"] true Some(3) Some("cid")
```

Адаптеры (`filter`, `map`, `enumerate`, `skip`, `take`, `zip`, `chain`, `rev`, `flat_map`) превращают итератор в другой итератор. Потребители (`sum`, `count`, `collect`, `fold`, `min`, `max`, `find`, `any`, `all`, `position`) проходят итератор и выдают результат.

## Ленивость

Адаптеры ничего не делают, пока результат не потребуют:

```rust
let v = vec![1, 2, 3, 4, 5, 6];
let lazy = v.iter().map(|x| {
    println!("обрабатываю {x}");
    x * 10
});
println!("цепочка создана");
let firsts: Vec<i32> = lazy.take(2).collect();
println!("{firsts:?}");
```

```output
цепочка создана
обрабатываю 1
обрабатываю 2
[10, 20]
```

Создание цепочки не вызывает замыкание. Элементы обрабатываются по одному, и `take(2)` останавливает обработку после второго. Поэтому итераторы работают и с бесконечными последовательностями: `(1..).map(|n| n * n).take_while(|&q| q < 50)`. Если цепочку забыть потребить, компилятор предупредит `unused_must_use`: `iterators are lazy and do nothing unless consumed`.

## collect

`collect` собирает элементы в любую коллекцию, тип которой нужно указать:

```rust
use std::collections::{HashMap, HashSet};

let words = ["apple", "avocado", "banana", "blueberry", "cherry"];
let lens: Vec<usize> = words.iter().map(|w| w.len()).collect();
let initials: HashSet<char> = words.iter().filter_map(|w| w.chars().next()).collect();
let index: HashMap<&str, usize> = words.iter().enumerate().map(|(i, w)| (*w, i)).collect();
let joined: String = words.iter().map(|w| &w[..1]).collect();

let mut sorted_initials: Vec<_> = initials.into_iter().collect();
sorted_initials.sort();
println!("{lens:?} {sorted_initials:?} {} {joined}", index["banana"]);

let parsed: Result<Vec<i32>, _> = ["1", "2", "x"].iter().map(|s| s.parse::<i32>()).collect();
println!("{}", parsed.is_err());
```

```output
[5, 7, 6, 9, 6] ['a', 'b', 'c'] 2 aabbc
true
```

Последний пример важен: итератор из `Result` собирается в `Result<Vec<_>, _>`, который содержит либо все значения, либо первую ошибку. То же работает для `Option`.

## Производительность

Цепочка итераторов после оптимизации обычно компилируется в тот же машинный код, что и ручной цикл, а иногда в лучший: у итератора по срезу нет проверки границ на каждом шаге. Это и есть абстракция с нулевой стоимостью, о которой рассказывает урок [«Абстракции с нулевой стоимостью на практике»](../09-MEMORY-AND-INTERNALS/02-zero-cost-abstractions.md).

## Типичные ошибки

Вызывать `collect` без указания типа: компилятор не знает, во что собирать, и выдаёт E0283 `type annotations needed`. Укажите тип переменной или используйте турбофиш: `collect::<Vec<_>>()`.

Собирать промежуточный вектор, который сразу же снова обходится: `v.iter().map(f).collect::<Vec<_>>().iter().sum()`. Уберите `collect` из середины.

Путать `iter` и `into_iter` для вектора, которым нужно пользоваться дальше. После `into_iter()` вектор перемещён.

## Упражнения

1. Посчитайте сумму квадратов нечётных чисел от 1 до 100 одной цепочкой.
2. С помощью `zip` посчитайте скалярное произведение двух векторов одинаковой длины.
3. Разберите строку `"3,8,x,15"` в `Vec<i32>`, пропуская некорректные элементы через `filter_map`, а затем — в `Result<Vec<i32>, _>`, останавливаясь на первой ошибке.

## Источники

- [The Rust Programming Language, 13.2. Processing a Series of Items with Iterators](https://doc.rust-lang.org/book/ch13-02-iterators.html)
- [`std::iter::Iterator`](https://doc.rust-lang.org/std/iter/trait.Iterator.html)
- [`std::iter`](https://doc.rust-lang.org/std/iter/index.html)
