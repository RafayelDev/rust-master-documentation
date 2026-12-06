---
id: methods-and-impl
type: lesson
title: "Методы и блоки impl"
level: beginner
status: review
prerequisites: [structs]
edition: 2024
---

# Методы и блоки impl

Функции, которые работают с типом, объявляют в блоке `impl` этого типа. Те, что принимают `self`, становятся методами и вызываются через точку: `rect.area()`. Остальные — ассоциированные функции, их вызывают через `::`, как `Rect::new(...)`. Так код группируется вокруг данных, а автодополнение в редакторе показывает, что можно сделать с значением.

## Что вы узнаете

- Объявлять методы с `&self`, `&mut self` и `self` и выбирать нужный вариант.
- Писать конструкторы и другие ассоциированные функции.
- Понимать, как работает автоматическое взятие ссылки при вызове метода.

## Три вида self

```rust
#[derive(Debug)]
struct Account {
    owner: String,
    balance: i64,
}

impl Account {
    fn new(owner: &str) -> Self {
        Self { owner: owner.to_string(), balance: 0 }
    }

    fn balance(&self) -> i64 {
        self.balance
    }

    fn deposit(&mut self, amount: i64) {
        self.balance += amount;
    }

    fn close(self) -> String {
        format!("счёт {} закрыт, остаток {}", self.owner, self.balance)
    }
}

let mut acc = Account::new("Ann");
acc.deposit(500);
acc.deposit(250);
println!("{}", acc.balance());
println!("{}", acc.close());
```

```output
750
счёт Ann закрыт, остаток 750
```

- `&self` — метод читает значение. Это самый частый вариант.
- `&mut self` — метод изменяет значение. Вызвать его можно только у переменной, объявленной с `mut`.
- `self` — метод забирает значение во владение. После `acc.close()` переменную `acc` использовать нельзя. Так выражают операции, после которых значение не имеет смысла: закрыть, преобразовать, собрать результат.

`Self` внутри `impl` — псевдоним типа, для которого написан блок. В `fn new` его используют вместо повторения `Account`.

## Ассоциированные функции и конструкторы

У функции `new` нет `self`, поэтому это ассоциированная функция. В Rust нет особых конструкторов: `new` — обычное имя по соглашению. Если создание может не удаться, конструктор возвращает `Option` или `Result`:

```rust
struct Percent(u8);

impl Percent {
    fn new(value: u8) -> Option<Self> {
        if value <= 100 { Some(Self(value)) } else { None }
    }

    fn value(&self) -> u8 {
        self.0
    }
}

println!("{:?}", Percent::new(42).map(|p| p.value()));
println!("{:?}", Percent::new(142).map(|p| p.value()));
```

```output
Some(42)
None
```

Другие распространённые имена: `with_capacity`, `from_str`, `default`. Блоков `impl` у типа может быть несколько; обычно их разделяют по смыслу.

## Вызов метода и автоматическая ссылка

Метод с `&self` вызывают как `acc.balance()`, а не `(&acc).balance()`. Компилятор сам добавляет `&`, `&mut` или `*`, чтобы тип получателя совпал с сигнатурой метода. Поэтому один и тот же вызов работает для значения, ссылки и `Box`:

```rust
struct Counter {
    n: u32,
}

impl Counter {
    fn get(&self) -> u32 {
        self.n
    }
}

let c = Counter { n: 7 };
let r = &c;
let b = Box::new(Counter { n: 9 });
println!("{} {} {}", c.get(), r.get(), b.get());
```

```output
7 7 9
```

## Методы и заимствование

Метод с `&mut self` заимствует всю структуру. Пока результат метода с `&self`, содержащий ссылку внутрь, используется, вызвать метод с `&mut self` нельзя. Это обычные правила заимствования, только скрытые за точкой. Как с этим работать, объясняет урок [«Как работать с анализатором заимствований»](../04-OWNERSHIP-SYSTEM/08-borrow-checker-patterns.md).

## Типичные ошибки

Писать `&mut self` у метода, который только читает. Тогда его нельзя вызвать через обычную ссылку, и вызывающий код без нужды объявляет переменные с `mut`.

Писать `self` вместо `&self` по привычке из других языков. Метод заберёт значение, и после первого вызова переменная станет недоступной (E0382).

Вызывать метод с `&mut self` у неизменяемой переменной. Компилятор сообщит E0596 `cannot borrow as mutable` и предложит добавить `mut` к объявлению.

## Упражнения

1. Добавьте к `Account` метод `withdraw(&mut self, amount: i64) -> Result<(), String>`, который не даёт балансу уйти в минус.
2. Напишите для `Rectangle` методы `area`, `can_hold(&self, other: &Rectangle)` и ассоциированную функцию `square(size)`.
3. Добавьте метод `fn into_owner(self) -> String`. Почему у него `self`, а не `&self`?

## Источники

- [The Rust Programming Language, 5.3. Method Syntax](https://doc.rust-lang.org/book/ch05-03-method-syntax.html)
- [The Rust Reference: Implementations](https://doc.rust-lang.org/reference/items/implementations.html)
- [The Rust Reference: Method call expressions](https://doc.rust-lang.org/reference/expressions/method-call-expr.html)
