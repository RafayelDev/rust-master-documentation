---
id: solutions-fundamentals
type: solution
title: "Решения: основы языка"
status: review
edition: 2024
---

# Решения: основы языка

Решения к набору [«Упражнения: основы языка»](../exercises/01-exercises-fundamentals.md). Если ваше решение отличается, но печатает то же самое и выполняет условия задачи, оно тоже верное.

## Решения

### 1. Таблица температур

```rust
fn to_celsius(f: f64) -> f64 {
    (f - 32.0) * 5.0 / 9.0
}

for f in (0..=100).step_by(20) {
    println!("{f:>3} °F = {:>5.1} °C", to_celsius(f as f64));
}
```

```output
  0 °F = -17.8 °C
 20 °F =  -6.7 °C
 40 °F =   4.4 °C
 60 °F =  15.6 °C
 80 °F =  26.7 °C
100 °F =  37.8 °C
```

`{:>5.1}` задаёт ширину 5 с выравниванием вправо и один знак после точки. `f as f64` нужен потому, что диапазон целочисленный, а Rust не преобразует числа неявно. Литералы `32.0` и `5.0` записаны с точкой по той же причине: `f - 32` для `f64` не скомпилируется.

### 2. FizzBuzz через match

```rust
for n in 1..=15 {
    let word = match (n % 3, n % 5) {
        (0, 0) => "FizzBuzz".to_string(),
        (0, _) => "Fizz".to_string(),
        (_, 0) => "Buzz".to_string(),
        _ => n.to_string(),
    };
    print!("{word} ");
}
println!();
```

```output
1 2 Fizz 4 Buzz Fizz 7 8 Fizz Buzz 11 Fizz 13 14 FizzBuzz 
```

Ветки проверяются сверху вниз, поэтому `(0, 0)` стоит первой. Все ветки `match` должны иметь один тип, и числу нужен `to_string()`, чтобы стать `String`, как и остальные.

### 3. Факториал без переполнения

```rust
fn factorial(n: u64) -> Option<u64> {
    (1..=n).try_fold(1u64, |acc, k| acc.checked_mul(k))
}

fn main() {
    println!("{:?} {:?}", factorial(5), factorial(25));
    let mut n = 0;
    while factorial(n + 1).is_some() {
        n += 1;
    }
    println!("наибольшее n: {n}, {n}! = {}", factorial(n).unwrap());
}
```

```output
Some(120) None
наибольшее n: 20, 20! = 2432902008176640000
```

`checked_mul` возвращает `None` при переполнении, а `try_fold` останавливается на первом `None`. Обычное `acc * k` в отладочной сборке паникует при переполнении, а в `--release` тихо даёт неверное число: проверки переполнения в релизном профиле по умолчанию выключены. Тот же код циклом `for` с `?` внутри функции тоже верен.

### 4. Гласные в строке

```rust
fn count_vowels(text: &str) -> usize {
    text.chars()
        .filter(|c| "аеёиоуыэюяaeiou".contains(c.to_lowercase().next().unwrap()))
        .count()
}

let s = "Привет, Rust! Ёжик";
println!("{} гласных, {} символов, {} байтов", count_vowels(s), s.chars().count(), s.len());
```

```output
5 гласных, 18 символов, 28 байтов
```

`s.len()` — длина в байтах UTF-8: кириллическая буква занимает 2 байта, латинская — 1. `chars()` обходит символы Unicode. `to_lowercase()` возвращает итератор, потому что у некоторых символов строчная форма состоит из нескольких символов. Для букв из этой задачи хватает первого.

### 5. Первое большое число Фибоначчи

```rust
let (mut a, mut b, mut index) = (0u64, 1u64, 1);
let first_big = loop {
    if b > 1000 {
        break b;
    }
    (a, b) = (b, a + b);
    index += 1;
};
println!("F({index}) = {first_big}");
```

```output
F(17) = 1597
```

`break b` делает `b` значением всего выражения `loop`, и `first_big` не нужно объявлять изменяемой. Присваивание кортежу `(a, b) = (b, a + b)` обновляет обе переменные сразу, без временной переменной.

## Источники

- [The Rust Programming Language, глава 3](https://doc.rust-lang.org/book/ch03-00-common-programming-concepts.html)
- [Документация `Iterator::try_fold`](https://doc.rust-lang.org/std/iter/trait.Iterator.html#method.try_fold)
