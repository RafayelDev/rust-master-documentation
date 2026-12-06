---
id: vec
type: lesson
title: "Вектор Vec<T>"
level: beginner
status: review
prerequisites: [slices]
edition: 2024
---

# Вектор `Vec<T>`

`Vec<T>` — растущий массив в куче и самая используемая коллекция в Rust. Элементы лежат подряд, поэтому доступ по индексу быстрый, а обход хорошо использует кэш процессора. Если вы не уверены, какую коллекцию выбрать, начните с вектора.

## Что вы узнаете

- Создавать вектор, добавлять, читать и удалять элементы.
- Понимать разницу между длиной и ёмкостью и когда происходит выделение памяти.
- Выбирать подходящий метод: `get` или индекс, `remove` или `swap_remove`, `retain`, `sort_by_key`, `dedup`.

## Создание и доступ

```rust
let mut temps: Vec<f64> = Vec::new();
temps.push(21.5);
temps.push(19.0);
temps.extend([23.1, 18.4]);

let fixed = vec![0u8; 4];
let words = vec!["a", "b", "c"];

println!("{temps:?} {fixed:?} {words:?}");
println!("{} {:?} {:?}", temps[0], temps.get(1), temps.get(10));
println!("{:?} {:?}", temps.first(), temps.last());
```

```output
[21.5, 19.0, 23.1, 18.4] [0, 0, 0, 0] ["a", "b", "c"]
21.5 Some(19.0) None
Some(21.5) Some(18.4)
```

`v[i]` паникует при выходе за границы, `v.get(i)` возвращает `Option`. Индекс используйте, когда выход за границы означает ошибку в программе; `get` — когда индекс пришёл извне.

## Длина и ёмкость

```rust
let mut v = Vec::with_capacity(4);
println!("len {} cap {}", v.len(), v.capacity());
for i in 0..5 {
    v.push(i);
}
println!("len {} cap {}", v.len(), v.capacity() >= 5);
v.truncate(2);
v.shrink_to_fit();
println!("{v:?} len {} cap {}", v.len(), v.capacity());
```

```output
len 0 cap 4
len 5 cap true
[0, 1] len 2 cap 2
```

Длина — сколько элементов в векторе, ёмкость — на сколько хватит уже выделенной памяти. Когда ёмкость кончается, `push` выделяет больший буфер (обычно вдвое), переносит туда элементы и освобождает старый. Отсюда два следствия: в среднем `push` дешёвый, а ссылки на элементы после `push` становятся недействительными. Поэтому компилятор и запрещает держать ссылку на элемент во время `push`.

Если число элементов известно заранее, создайте вектор через `Vec::with_capacity(n)`: перевыделений не будет.

## Удаление и изменение

```rust
let mut tasks = vec!["write", "test", "review", "deploy", "test"];
let removed = tasks.remove(1);
println!("{removed} {tasks:?}");

let last = tasks.swap_remove(0);
println!("{last} {tasks:?}");

tasks.retain(|t| *t != "test");
println!("{tasks:?}");

let mut nums = vec![5, 3, 3, 9, 1, 9];
nums.sort();
nums.dedup();
println!("{nums:?} {}", nums.contains(&9));
println!("{:?}", nums.binary_search(&5));
```

```output
test ["write", "review", "deploy", "test"]
write ["test", "review", "deploy"]
["review", "deploy"]
[1, 3, 5, 9] true
Ok(2)
```

- `remove(i)` сдвигает все следующие элементы: стоимость пропорциональна длине.
- `swap_remove(i)` ставит на место удалённого последний элемент: быстро, но порядок меняется.
- `retain(f)` удаляет все элементы, для которых `f` ложно, за один проход.
- `dedup` удаляет соседние дубликаты, поэтому его вызывают после `sort`.
- `binary_search` работает только на отсортированном векторе.

## Сортировка

```rust
#[derive(Debug)]
struct Player {
    name: &'static str,
    score: u32,
}

let mut players = vec![
    Player { name: "Ann", score: 30 },
    Player { name: "Bob", score: 50 },
    Player { name: "Cid", score: 30 },
];
players.sort_by_key(|p| std::cmp::Reverse(p.score));
let names: Vec<_> = players.iter().map(|p| p.name).collect();
println!("{names:?}");
```

```output
["Bob", "Ann", "Cid"]
```

`sort` и `sort_by_key` устойчивые: элементы с равными ключами сохраняют исходный порядок (Ann осталась перед Cid). `sort_unstable` быстрее и не выделяет память, но порядок равных не гарантирует. Для `f64` используйте `sort_by(|a, b| a.total_cmp(b))`.

## Типичные ошибки

Удалять элементы в цикле по индексу: после `remove(i)` индексы сдвигаются, и следующий элемент пропускается. Используйте `retain`.

Держать ссылку на элемент и вызывать `push` — ошибка E0502, разобранная в уроке [«Ссылки и заимствование»](../04-OWNERSHIP-SYSTEM/04-references-and-borrowing.md).

Искать элемент через `contains` в большом векторе в цикле. Каждый вызов проходит весь вектор. Если поиск частый, отсортируйте и используйте `binary_search` или храните данные в `HashSet`.

## Упражнения

1. Удалите из вектора чисел все отрицательные значения и умножьте оставшиеся на два, используя `retain` и `iter_mut`.
2. Отсортируйте вектор строк по длине, а при равной длине — по алфавиту.
3. Измерьте, сколько раз меняется `capacity` при добавлении 1000 элементов в `Vec::new()`.

## Источники

- [The Rust Programming Language, 8.1. Storing Lists of Values with Vectors](https://doc.rust-lang.org/book/ch08-01-vectors.html)
- [`std::vec::Vec`](https://doc.rust-lang.org/std/vec/struct.Vec.html)
- [Primitive type `slice`: sorting](https://doc.rust-lang.org/std/primitive.slice.html#method.sort)
