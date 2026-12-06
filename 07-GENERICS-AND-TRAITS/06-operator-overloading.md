---
id: operator-overloading
type: lesson
title: "Перегрузка операторов"
level: intermediate
status: review
prerequisites: [traits, standard-traits]
edition: 2024
---

# Перегрузка операторов

`a + b` в Rust — вызов `Add::add(a, b)`. Реализовав трейт из `std::ops` для своего типа, вы получаете оператор: векторы складываются через `+`, матрицы индексируются через `m[(i, j)]`. Новых операторов создать нельзя, можно только наделить смыслом существующие.

## Что вы узнаете

- Реализовать арифметические операторы и их составные формы (`+=`).
- Реализовать оператор для ссылок, чтобы не перемещать операнды.
- Перегрузить индексирование и унарный минус.

## Add и AddAssign

```rust
use std::ops::{Add, AddAssign, Mul};

#[derive(Debug, Clone, Copy, PartialEq)]
struct Vec2 {
    x: f64,
    y: f64,
}

impl Add for Vec2 {
    type Output = Vec2;
    fn add(self, rhs: Vec2) -> Vec2 {
        Vec2 { x: self.x + rhs.x, y: self.y + rhs.y }
    }
}

impl AddAssign for Vec2 {
    fn add_assign(&mut self, rhs: Vec2) {
        self.x += rhs.x;
        self.y += rhs.y;
    }
}

impl Mul<f64> for Vec2 {
    type Output = Vec2;
    fn mul(self, k: f64) -> Vec2 {
        Vec2 { x: self.x * k, y: self.y * k }
    }
}

let mut pos = Vec2 { x: 0.0, y: 0.0 };
let vel = Vec2 { x: 1.5, y: -0.5 };
pos += vel * 2.0;
println!("{:?}", pos + vel);
```

```output
Vec2 { x: 4.5, y: -1.5 }
```

Связанный тип `Output` — тип результата. Он не обязан совпадать с типами операндов: `Mul<f64> for Vec2` умножает вектор на число. Обратный порядок, `2.0 * vel`, потребует отдельной реализации `Mul<Vec2> for f64`.

`Vec2` реализует `Copy`, поэтому `vel` можно использовать после сложения. Для типов без `Copy` всё иначе.

## Операторы для ссылок

`Add::add` принимает операнды по значению. Для типа с данными в куче `a + b` переместит оба операнда:

```rust
use std::ops::Add;

#[derive(Debug)]
struct Poly(Vec<i64>);

impl Add for &Poly {
    type Output = Poly;
    fn add(self, rhs: &Poly) -> Poly {
        let n = self.0.len().max(rhs.0.len());
        let get = |p: &Poly, i: usize| p.0.get(i).copied().unwrap_or(0);
        Poly((0..n).map(|i| get(self, i) + get(rhs, i)).collect())
    }
}

let p = Poly(vec![1, 2, 3]);
let q = Poly(vec![10, 20]);
let r = &p + &q;
println!("{r:?} {p:?}");
```

```output
Poly([11, 22, 3]) Poly([1, 2, 3])
```

Реализация для `&Poly` позволяет писать `&p + &q`, и `p` остаётся доступным. Стандартная библиотека делает так же: для `String` есть `Add<&str>`, а числовые типы реализуют операторы для всех четырёх сочетаний значений и ссылок.

## Index и Neg

```rust
use std::ops::{Index, IndexMut, Neg};

struct Grid {
    w: usize,
    cells: Vec<i32>,
}

impl Index<(usize, usize)> for Grid {
    type Output = i32;
    fn index(&self, (row, col): (usize, usize)) -> &i32 {
        &self.cells[row * self.w + col]
    }
}

impl IndexMut<(usize, usize)> for Grid {
    fn index_mut(&mut self, (row, col): (usize, usize)) -> &mut i32 {
        &mut self.cells[row * self.w + col]
    }
}

#[derive(Debug, Clone, Copy)]
struct Money(i64);

impl Neg for Money {
    type Output = Money;
    fn neg(self) -> Money {
        Money(-self.0)
    }
}

let mut g = Grid { w: 3, cells: vec![0; 6] };
g[(1, 2)] = 7;
println!("{} {}", g[(1, 2)], g.cells[5]);
println!("{:?}", -Money(150));
```

```output
7 7
Money(-150)
```

`Index` возвращает ссылку, а не значение: `g[(1, 2)]` разыменовывается автоматически. Выход за границы здесь вызовет панику из `Vec`, как и у стандартных коллекций.

## Что нельзя перегрузить

`&&`, `||`, `=` и `.` не перегружаются. Сравнения `==` и `<` идут через `PartialEq` и `PartialOrd` из урока [«Стандартные трейты»](04-standard-traits.md), а не через `std::ops`. Оператор `?` управляется трейтом `Try`, который пока нестабилен.

## Типичные ошибки

Давать оператору неочевидный смысл. `+` для конкатенации путей или `*` для декартова произведения удивят читателя; именованный метод понятнее.

Реализовать `Add` только для значений у типа без `Copy`. Тогда каждый `a + b` уничтожает `a` и `b`, и пользователю приходится расставлять `.clone()`.

Забыть `AddAssign`. Без него `a += b` не компилируется, даже если есть `Add`: Rust не выводит одно из другого.

## Упражнения

1. Реализуйте `Sub` и `Neg` для `Vec2`.
2. Добавьте `Mul<Vec2> for f64`, чтобы работало `2.0 * v`.
3. Реализуйте `Add<&Poly> for Poly`, переиспользуя память левого операнда.

## Источники

- [The Rust Programming Language, 20.2. Advanced Traits: Default Generic Type Parameters and Operator Overloading](https://doc.rust-lang.org/book/ch20-02-advanced-traits.html#default-generic-type-parameters-and-operator-overloading)
- [`std::ops`](https://doc.rust-lang.org/std/ops/index.html)
- [Rust by Example: Operator Overloading](https://doc.rust-lang.org/rust-by-example/trait/ops.html)
