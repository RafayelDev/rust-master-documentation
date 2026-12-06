---
id: state-machines
type: lesson
title: "Конечные автоматы на типах"
level: advanced
status: review
prerequisites: [enums, pattern-matching, phantom-and-typestate]
edition: 2024
---

# Конечные автоматы на типах

Заказ создаётся, оплачивается, отправляется и доставляется; его можно отменить, но не после отправки. Такие правила — конечный автомат: набор состояний и разрешённых переходов между ними. Если хранить состояние полем `status: String` и флагами `is_paid`, `is_shipped`, правила расползаются по `if` в разных местах, и рано или поздно появляется отправленный неоплаченный заказ. В Rust автомат удобно выразить перечислением, а в некоторых случаях и самими типами.

## Что вы узнаете

- Описывать состояния перечислением, где у каждого состояния свои данные.
- Собирать все переходы в одну функцию с `match` по паре «состояние, событие».
- Выбирать между перечислением и typestate.
- Хранить и восстанавливать состояние автомата.

## Перечисление состояний

```rust
#[derive(Debug, Clone, PartialEq)]
enum Order {
    Created { items: Vec<String> },
    Paid { items: Vec<String>, payment_id: String },
    Shipped { tracking: String },
    Delivered,
    Cancelled { reason: String },
}

#[derive(Debug)]
enum Event {
    Pay { payment_id: String },
    Ship { tracking: String },
    Deliver,
    Cancel { reason: String },
}

#[derive(Debug)]
struct InvalidTransition {
    from: &'static str,
    event: &'static str,
}

impl Order {
    fn name(&self) -> &'static str {
        match self {
            Order::Created { .. } => "Created",
            Order::Paid { .. } => "Paid",
            Order::Shipped { .. } => "Shipped",
            Order::Delivered => "Delivered",
            Order::Cancelled { .. } => "Cancelled",
        }
    }

    fn apply(self, event: Event) -> Result<Order, InvalidTransition> {
        use Event::*;
        match (self, event) {
            (Order::Created { items }, Pay { payment_id }) => Ok(Order::Paid { items, payment_id }),
            (Order::Paid { .. }, Ship { tracking }) => Ok(Order::Shipped { tracking }),
            (Order::Shipped { .. }, Deliver) => Ok(Order::Delivered),
            (Order::Created { .. } | Order::Paid { .. }, Cancel { reason }) => {
                Ok(Order::Cancelled { reason })
            }
            (state, event) => Err(InvalidTransition {
                from: state.name(),
                event: match event {
                    Pay { .. } => "Pay",
                    Ship { .. } => "Ship",
                    Deliver => "Deliver",
                    Cancel { .. } => "Cancel",
                },
            }),
        }
    }
}

let order = Order::Created { items: vec!["книга".into()] };
let order = order.apply(Event::Pay { payment_id: "pay_42".into() }).unwrap();
println!("{order:?}");
let order = order.apply(Event::Ship { tracking: "RU123".into() }).unwrap();
println!("{}", order.name());
println!("{:?}", order.clone().apply(Event::Cancel { reason: "передумал".into() }));
println!("{:?}", order.apply(Event::Deliver).map(|o| o.name()));
```

```output
Paid { items: ["книга"], payment_id: "pay_42" }
Shipped
Err(InvalidTransition { from: "Shipped", event: "Cancel" })
Ok("Delivered")
```

Что даёт такая форма:

- Данные привязаны к состоянию. `payment_id` существует только у оплаченного заказа, `tracking` — только у отправленного. Невозможно получить номер отслеживания у неоплаченного заказа.
- Все правила в одном `match`. Чтобы понять, можно ли отменить отправленный заказ, достаточно прочитать одну функцию.
- `apply` забирает `self` по значению и возвращает новое состояние. Старое состояние после перехода использовать нельзя: компилятор это проверит.
- Последняя ветка `(state, event)` перехватывает все запрещённые переходы. Если добавить новое состояние, но забыть разрешённые для него переходы, оно попадёт в эту ветку; поэтому каждое новое состояние стоит сопровождать тестом.

## Typestate и когда он лучше

В уроке [PhantomData и состояния в типах](../08-ADVANCED-FEATURES/10-phantom-and-typestate.md) состояние было параметром типа: `Order<Paid>` имеет метод `ship`, а `Order<Created>` — нет. Ошибка перехода тогда обнаруживается при компиляции, а не во время выполнения.

| | Перечисление | Typestate |
|---|---|---|
| Когда видна ошибка перехода | Во время выполнения, `Result` | При компиляции |
| Состояние из базы данных или сети | Естественно: разбор в вариант | Неудобно: тип неизвестен заранее |
| Коллекция объектов в разных состояниях | `Vec<Order>` | Нужен `enum` поверх или `dyn` |
| Подходит для | Бизнес-сущностей, протоколов с внешними событиями | Построителей, протоколов внутри одного куска кода |

На практике бизнес-объекты, которые хранятся в базе и меняются от внешних событий, почти всегда описывают перечислением. Typestate хорош, когда последовательность шагов задаёт сам код: построитель запроса, рукопожатие протокола, работа с файлом «открыть — записать — закрыть».

## Хранение

Перечисление с `#[derive(Serialize, Deserialize)]` из `serde` сохраняется в JSON или базу данных целиком. Часто в базе хранят отдельно имя состояния (для индексов и запросов вида «все оплаченные») и данные. Тогда при чтении из базы нужно проверить, что данные соответствуют состоянию, и вернуть ошибку, если в базе оказался «Shipped» без номера отслеживания.

Для аудита удобно хранить не состояние, а последовательность событий: текущее состояние получается применением `apply` ко всем событиям по порядку. Это основа подхода event sourcing.

## Типичные ошибки

Хранить состояние в нескольких булевых полях. Из четырёх флагов получается шестнадцать комбинаций, из которых допустимы пять, и ничто не мешает появиться остальным.

Делать `apply(&mut self)` и менять поле `self.status` по месту. Легко оставить объект в промежуточном состоянии, если между изменениями полей произошла ошибка.

Писать в `match` ветку `_ => Ok(self)` для «неважных» событий. Событие, которое не должно было прийти, молча теряется; лучше вернуть ошибку и решить, что с ней делать, на уровне выше.

## Упражнения

1. Добавьте состояние `Refunded`, в которое можно перейти из `Delivered` по событию `Refund { amount }`, и тест для перехода.
2. Напишите функцию `replay(events: Vec<Event>) -> Result<Order, InvalidTransition>`, которая строит состояние из начального `Created` и списка событий.
3. Опишите автомат светофора с таймером через typestate и через перечисление. Какой вариант удобнее, если время переключения приходит из конфигурации?

## Источники

- [The Rust Programming Language, 6. Enums and Pattern Matching](https://doc.rust-lang.org/book/ch06-00-enums.html)
- [The Rust Programming Language, 18.3. Implementing an Object-Oriented Design Pattern](https://doc.rust-lang.org/book/ch18-03-oo-design-patterns.html)
- [The Rust Reference: Match expressions](https://doc.rust-lang.org/reference/expressions/match-expr.html)
