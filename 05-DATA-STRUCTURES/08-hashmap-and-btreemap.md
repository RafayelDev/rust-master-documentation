---
id: hashmap-and-btreemap
type: lesson
title: "HashMap и BTreeMap"
level: beginner
status: review
prerequisites: [vec, option]
edition: 2024
---

# HashMap и BTreeMap

Словарь хранит пары «ключ — значение» и находит значение по ключу. В стандартной библиотеке два словаря: `HashMap` с поиском за постоянное в среднем время и `BTreeMap`, который хранит ключи упорядоченными. Интерфейс у них почти одинаковый, поэтому выбор сводится к одному вопросу: нужен ли порядок ключей.

## Что вы узнаете

- Добавлять, читать, изменять и удалять записи.
- Использовать Entry API для подсчётов и группировки за один поиск.
- Выбирать между `HashMap` и `BTreeMap`.
- Использовать свои типы как ключи.

## Основные операции

```rust
use std::collections::HashMap;

let mut stock: HashMap<String, u32> = HashMap::new();
stock.insert("apple".to_string(), 12);
stock.insert("pear".to_string(), 4);
let old = stock.insert("apple".to_string(), 15);

println!("{old:?}");
println!("{:?} {:?}", stock.get("apple"), stock.get("plum"));
println!("{}", stock.contains_key("pear"));

if let Some(n) = stock.get_mut("pear") {
    *n -= 1;
}
println!("{}", stock["pear"]);
println!("{:?} {}", stock.remove("pear"), stock.len());
```

```output
Some(12)
Some(15) None
true
3
Some(3) 1
```

`insert` возвращает предыдущее значение, если ключ уже был. `get` принимает `&str`, хотя ключи — `String`: словарь ищет по заимствованной форме ключа (трейт `Borrow`), и создавать `String` для поиска не нужно. `map[key]` паникует, если ключа нет; используйте его, только когда отсутствие ключа — ошибка программы.

## Entry API

Частая задача — изменить значение, если ключ есть, или вставить начальное, если нет. Наивное решение ищет ключ дважды. `entry` делает это за один поиск:

```rust
use std::collections::HashMap;

let text = "the cat and the dog and the bird";
let mut freq: HashMap<&str, usize> = HashMap::new();
for word in text.split_whitespace() {
    *freq.entry(word).or_insert(0) += 1;
}
let mut pairs: Vec<_> = freq.into_iter().collect();
pairs.sort_by(|a, b| b.1.cmp(&a.1).then(a.0.cmp(b.0)));
println!("{pairs:?}");

let mut by_len: HashMap<usize, Vec<&str>> = HashMap::new();
for w in ["ox", "cat", "dog", "bird"] {
    by_len.entry(w.len()).or_default().push(w);
}
println!("{:?}", by_len[&3]);
```

```output
[("the", 3), ("and", 2), ("bird", 1), ("cat", 1), ("dog", 1)]
["cat", "dog"]
```

`entry(k)` возвращает «место» в словаре. `or_insert(v)` вставляет `v`, если ключа нет, и возвращает изменяемую ссылку на значение. `or_default()` вставляет `Default::default()`, `or_insert_with(|| ...)` вычисляет значение только при необходимости, `and_modify(|v| ...)` изменяет существующее.

## Порядок обхода

`HashMap` обходит элементы в произвольном порядке, и этот порядок меняется от запуска к запуску: хеш-функция по умолчанию (SipHash) получает случайный ключ, чтобы противостоять атакам подбором коллизий. Поэтому в примере выше пары отсортированы перед печатью.

`BTreeMap` хранит ключи упорядоченными и умеет отдавать диапазоны:

```rust
use std::collections::BTreeMap;

let mut events: BTreeMap<u32, &str> = BTreeMap::new();
events.insert(1430, "встреча");
events.insert(900, "почта");
events.insert(1200, "обед");
events.insert(1800, "спорт");

for (time, what) in &events {
    print!("{time}:{what} ");
}
println!();
for (time, what) in events.range(1000..1500) {
    println!("днём {time} {what}");
}
println!("{:?}", events.first_key_value());
```

```output
900:почта 1200:обед 1430:встреча 1800:спорт 
днём 1200 обед
днём 1430 встреча
Some((900, "почта"))
```

Выбор простой. Нужен порядок ключей, диапазонные запросы или воспроизводимый вывод — `BTreeMap`. Нужен только поиск по ключу — `HashMap`; на больших словарях он обычно быстрее. Если важна скорость хеширования, а защита от атак не нужна, используйте `HashMap` с другой хеш-функцией из крейтов `ahash` или `rustc-hash`. Перед такой заменой измерьте результат.

## Свои типы как ключи

Ключ `HashMap` должен реализовать `Eq` и `Hash`, ключ `BTreeMap` — `Ord`. Для своих типов их выводят:

```rust
use std::collections::HashMap;

#[derive(Debug, PartialEq, Eq, Hash, Clone, Copy)]
struct Cell {
    row: i32,
    col: i32,
}

let mut board: HashMap<Cell, char> = HashMap::new();
board.insert(Cell { row: 0, col: 0 }, 'X');
board.insert(Cell { row: 1, col: 1 }, 'O');
println!("{:?}", board.get(&Cell { row: 1, col: 1 }));
```

```output
Some('O')
```

`f64` нельзя сделать ключом напрямую: он не реализует `Eq` и `Hash` из-за NaN. Храните вместо него целое число (например, цену в копейках) или битовое представление `f64::to_bits`.

## Типичные ошибки

Изменять ключ после вставки. Если ключ содержит `RefCell` или другой изменяемый внутри тип и его хеш меняется, запись становится ненаходимой. Ключи должны быть неизменяемыми.

Полагаться на порядок `HashMap` в тестах. Тест, который сравнивает вывод с фиксированной строкой, будет падать случайным образом. Сортируйте результат или используйте `BTreeMap`.

Писать `if !map.contains_key(&k) { map.insert(k, v); }`. Это два поиска. Пишите `map.entry(k).or_insert(v);`.

## Упражнения

1. Посчитайте, сколько раз каждая буква встречается в строке, и напечатайте результат по алфавиту.
2. Сгруппируйте список слов по первой букве в `BTreeMap<char, Vec<String>>`.
3. Реализуйте кэш `fn fib(n: u64, cache: &mut HashMap<u64, u64>) -> u64` и посчитайте `fib(90)`.

## Источники

- [The Rust Programming Language, 8.3. Storing Keys with Associated Values in Hash Maps](https://doc.rust-lang.org/book/ch08-03-hash-maps.html)
- [`std::collections::HashMap`](https://doc.rust-lang.org/std/collections/struct.HashMap.html)
- [`std::collections::BTreeMap`](https://doc.rust-lang.org/std/collections/struct.BTreeMap.html)
- [`std::collections`: When should you use which collection?](https://doc.rust-lang.org/std/collections/index.html#when-should-you-use-which-collection)
