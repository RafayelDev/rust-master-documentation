---
id: other-collections
type: lesson
title: "VecDeque, HashSet, BinaryHeap и другие коллекции"
level: intermediate
status: review
prerequisites: [vec, hashmap-and-btreemap]
edition: 2024
---

# VecDeque, HashSet, BinaryHeap и другие коллекции

Вектор и словарь покрывают большинство задач. Остальные коллекции стандартной библиотеки нужны, когда у задачи особая форма: очередь, в которую добавляют с одного конца и забирают с другого; множество без повторов; очередь с приоритетом. Каждая из них делает свою операцию быстро там, где вектор делал бы её за линейное время.

## Что вы узнаете

- Использовать `VecDeque` как очередь и двустороннюю очередь.
- Хранить уникальные значения в `HashSet` и `BTreeSet` и выполнять операции над множествами.
- Извлекать элементы по приоритету из `BinaryHeap`.
- Понимать, почему `LinkedList` почти никогда не нужен.

## VecDeque

```rust
use std::collections::VecDeque;

let mut queue: VecDeque<&str> = VecDeque::new();
queue.push_back("job1");
queue.push_back("job2");
queue.push_front("urgent");
while let Some(job) = queue.pop_front() {
    print!("{job} ");
}
println!();

let mut last3: VecDeque<i32> = VecDeque::with_capacity(3);
for x in 1..=6 {
    if last3.len() == 3 {
        last3.pop_front();
    }
    last3.push_back(x);
}
println!("{last3:?}");
```

```output
urgent job1 job2 
[4, 5, 6]
```

`VecDeque` — кольцевой буфер: добавление и удаление с обоих концов за постоянное время. У вектора `remove(0)` сдвигает все элементы. Классические применения: очередь задач, обход графа в ширину, скользящее окно последних N значений.

## HashSet и BTreeSet

Множество хранит каждое значение один раз:

```rust
use std::collections::{BTreeSet, HashSet};

let visited: HashSet<&str> = ["home", "docs", "home", "blog"].into_iter().collect();
println!("{} {}", visited.len(), visited.contains("docs"));

let a: BTreeSet<i32> = [1, 2, 3, 4].into();
let b: BTreeSet<i32> = [3, 4, 5].into();
println!("{:?}", a.intersection(&b).collect::<Vec<_>>());
println!("{:?}", a.union(&b).collect::<Vec<_>>());
println!("{:?}", a.difference(&b).collect::<Vec<_>>());

let mut seen = HashSet::new();
let dups: Vec<_> = [3, 1, 3, 2, 1].into_iter().filter(|x| !seen.insert(*x)).collect();
println!("{dups:?}");
```

```output
3 true
[3, 4]
[1, 2, 3, 4, 5]
[1, 2]
[3, 1]
```

`insert` возвращает `false`, если значение уже было; на этом построен поиск дубликатов. `HashSet` — словарь без значений, `BTreeSet` — то же, но упорядоченное. Выбор между ними тот же, что между `HashMap` и `BTreeMap`.

## BinaryHeap

`BinaryHeap` — очередь с приоритетом: `pop` всегда возвращает наибольший элемент.

```rust
use std::cmp::Reverse;
use std::collections::BinaryHeap;

let mut heap = BinaryHeap::new();
for p in [3, 9, 1, 7] {
    heap.push(p);
}
println!("{:?} {:?}", heap.pop(), heap.peek());

let mut tasks = BinaryHeap::new();
tasks.push(Reverse((30, "отчёт")));
tasks.push(Reverse((5, "звонок")));
tasks.push(Reverse((15, "письмо")));
while let Some(Reverse((minutes, name))) = tasks.pop() {
    print!("{name}({minutes}) ");
}
println!();
```

```output
Some(9) Some(7)
звонок(5) письмо(15) отчёт(30) 
```

Добавление и извлечение работают за логарифмическое время. Чтобы получить наименьший элемент, оберните значения в `std::cmp::Reverse`. Кортежи сравниваются по первому полю, затем по второму, поэтому приоритет ставят первым. Куча нужна в алгоритме Дейкстры, в планировщиках задач, при поиске k наибольших элементов.

## LinkedList

В стандартной библиотеке есть двусвязный список `LinkedList`, но использовать его почти никогда не стоит. Каждый узел — отдельное выделение памяти, элементы разбросаны по куче, и обход медленнее, чем у вектора, из-за промахов кэша. Документация стандартной библиотеки прямо рекомендует `Vec` или `VecDeque`. Список оправдан, только если вам нужно часто разделять и склеивать списки за постоянное время.

## Сводка

| Задача | Коллекция |
|---|---|
| Последовательность, доступ по индексу | `Vec` |
| Очередь, добавление и удаление с двух концов | `VecDeque` |
| Поиск по ключу | `HashMap` |
| Ключи по порядку, диапазоны | `BTreeMap` |
| Уникальные значения | `HashSet`, `BTreeSet` |
| Всегда нужен наибольший или наименьший | `BinaryHeap` |

## Типичные ошибки

Делать очередь из `Vec` через `remove(0)`. На каждой операции сдвигаются все элементы. Используйте `VecDeque`.

Ожидать, что `BinaryHeap` отсортирован. Порядок при обходе через `iter()` произвольный; упорядоченно элементы выходят только через `pop` или `into_sorted_vec`.

Класть в `BinaryHeap` числа `f64`. Они не реализуют `Ord`. Храните целые или оберните значение в тип, который реализует `Ord` через `total_cmp`.

## Упражнения

1. Реализуйте обход графа в ширину на `VecDeque` для графа, заданного списками смежности `Vec<Vec<usize>>`.
2. Найдите слова, которые есть в одном тексте и отсутствуют в другом, с помощью `HashSet::difference`.
3. Найдите три наибольших числа в векторе из миллиона значений, храня в `BinaryHeap<Reverse<i32>>` не больше трёх элементов.

## Источники

- [`std::collections`](https://doc.rust-lang.org/std/collections/index.html)
- [`std::collections::VecDeque`](https://doc.rust-lang.org/std/collections/struct.VecDeque.html)
- [`std::collections::BinaryHeap`](https://doc.rust-lang.org/std/collections/struct.BinaryHeap.html)
- [`std::collections::HashSet`](https://doc.rust-lang.org/std/collections/struct.HashSet.html)
