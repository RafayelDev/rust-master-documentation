---
id: advanced-patterns
type: lesson
title: "Продвинутые образцы"
level: intermediate
status: review
prerequisites: [pattern-matching]
edition: 2024
---

# Продвинутые образцы

Урок [«Сопоставление с образцом»](../05-DATA-STRUCTURES/05-pattern-matching.md) показал `match` по вариантам перечисления. Образцы умеют больше: привязывать имя к значению и одновременно проверять его, разбирать срезы по началу и концу, работать с вложенными ссылками. Этот урок собирает такие возможности.

## Что вы узнаете

- Привязывать имя к значению, которое проверяется образцом, через `@`.
- Разбирать срезы образцами `[first, .., last]` и `[head, rest @ ..]`.
- Использовать `let ... else` и цепочки `if let`.
- Понимать режимы привязки: когда образец берёт значение, а когда ссылку.

## Привязка @

```rust
fn classify(age: u32) -> String {
    match age {
        0 => "новорождённый".into(),
        n @ 1..=17 => format!("несовершеннолетний ({n})"),
        n @ (18 | 21 | 65) => format!("особый возраст {n}"),
        n => format!("взрослый ({n})"),
    }
}

for a in [0, 15, 21, 40] {
    println!("{}", classify(a));
}
```

```output
новорождённый
несовершеннолетний (15)
особый возраст 21
взрослый (40)
```

`n @ 1..=17` проверяет, что значение в диапазоне, и одновременно сохраняет его в `n`. Без `@` пришлось бы писать `n if (1..=17).contains(&n)`.

## Образцы срезов

```rust
fn describe(words: &[&str]) -> String {
    match words {
        [] => "пусто".into(),
        [one] => format!("одно: {one}"),
        [first, second] => format!("пара: {first} и {second}"),
        [first, .., last] => format!("от {first} до {last}, всего {}", words.len()),
    }
}

fn sum(xs: &[i32]) -> i32 {
    match xs {
        [] => 0,
        [head, tail @ ..] => head + sum(tail),
    }
}

println!("{}", describe(&[]));
println!("{}", describe(&["a"]));
println!("{}", describe(&["a", "b", "c", "d"]));
println!("{}", sum(&[1, 2, 3, 4]));
```

```output
пусто
одно: a
от a до d, всего 4
10
```

`..` обозначает «любое число элементов», включая ноль. `tail @ ..` привязывает эту часть к имени как срез. Компилятор проверяет полноту: если убрать ветку `[]`, `match` по срезу не скомпилируется (E0004).

## let else

`let ... else` разбирает значение, а если образец не подошёл, выполняет ветку `else`, которая обязана выйти из функции, цикла или паниковать:

```rust
fn parse_kv(line: &str) -> Option<(&str, i64)> {
    let Some((key, value)) = line.split_once('=') else {
        return None;
    };
    let Ok(n) = value.trim().parse::<i64>() else {
        return None;
    };
    Some((key.trim(), n))
}

println!("{:?}", parse_kv("timeout = 30"));
println!("{:?}", parse_kv("timeout"));
println!("{:?}", parse_kv("timeout = x"));
```

```output
Some(("timeout", 30))
None
None
```

Код читается сверху вниз без вложенности: после каждого `let ... else` переменные доступны в остальной части функции.

## Цепочки if let

В редакции 2024 условия `if` можно соединять через `&&`, включая `let`:

```rust
let config: Option<&str> = Some("8080");

if let Some(raw) = config
    && let Ok(port) = raw.parse::<u16>()
    && port >= 1024
{
    println!("порт {port}");
}
```

```output
порт 8080
```

Раньше для этого требовались вложенные `if let` или `match` по кортежу.

## Режимы привязки

Когда образец сопоставляется со ссылкой, имена внутри него становятся ссылками автоматически:

```rust
let pairs = vec![(String::from("a"), 1), (String::from("b"), 2)];

for (name, n) in &pairs {
    let _: &String = name;
    let _: &i32 = n;
}

let mut scores = vec![(String::from("a"), 1)];
for (_, score) in &mut scores {
    *score += 10;
}
println!("{:?}", scores);

let (ref first, _) = pairs[0];
println!("{first} {}", pairs.len());
```

```output
[("a", 11)]
a 2
```

`for (name, n) in &pairs` перебирает `&(String, i32)`, и образец сам «проходит» через ссылку, давая `name: &String`. `ref` явно просит взять ссылку там, где иначе произошло бы перемещение: `let (first, _) = pairs[0]` не скомпилируется, потому что нельзя переместить `String` из вектора.

## Типичные ошибки

Писать `match` по срезу без ветки на пустой случай. Компилятор её потребует, и это правильно: пустой ввод — частая причина паники.

Путать `x @ Some(_)` с `Some(x)`. Первое привязывает всё значение `Option`, второе — содержимое.

Использовать `let ... else` с веткой `else`, которая не выходит из блока. Это ошибка компиляции E0308: тип ветки должен быть `!`.

## Упражнения

1. Напишите функцию, которая с помощью образцов срезов проверяет, является ли `&[char]` палиндромом.
2. Перепишите разбор строки «ключ=значение;ключ=значение» через `let ... else`.
3. Сопоставьте `Option<&(i32, &str)>` с образцом так, чтобы получить `&str` при первом элементе больше нуля.

## Источники

- [The Rust Programming Language, 19. Patterns and Matching](https://doc.rust-lang.org/book/ch19-00-patterns.html)
- [The Rust Reference: Patterns](https://doc.rust-lang.org/reference/patterns.html)
- [The Rust Reference: let-else](https://doc.rust-lang.org/reference/statements.html#let-else-statements)
- [The Rust Edition Guide: if let chains](https://doc.rust-lang.org/edition-guide/rust-2024/let-chains.html)
