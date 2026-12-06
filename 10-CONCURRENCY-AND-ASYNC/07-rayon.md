---
id: rayon
type: lesson
title: "Параллельная обработка данных с Rayon"
level: intermediate
status: review
prerequisites: [iterators, scoped-threads, send-and-sync]
edition: 2024
---

# Параллельная обработка данных с Rayon

Крейт Rayon превращает последовательный итератор в параллельный заменой `iter()` на `par_iter()`. Под капотом пул потоков по числу ядер и алгоритм перехвата работы (work stealing): свободный поток забирает часть задач у занятого. Код остаётся похожим на обычную цепочку `map`/`filter`/`sum`, а компилятор по-прежнему не допускает гонок данных.

## Что вы узнаете

- Распараллеливать обработку коллекций через `par_iter`, `par_iter_mut` и `into_par_iter`.
- Разбивать рекурсивную работу на две половины через `rayon::join`.
- Понимать, когда параллельность окупается, а когда только добавляет накладные расходы.

## Подключение

```toml
[dependencies]
rayon = "1"
```

## Параллельный итератор

<!-- editorial: ignore-reason пример использует внешний крейт rayon, проверка компилирует блоки без зависимостей -->
```rust,ignore
use rayon::prelude::*;

fn is_prime(n: u64) -> bool {
    n >= 2 && (2..).take_while(|d| d * d <= n).all(|d| n % d != 0)
}

fn main() {
    let count = (1..5_000_000u64).into_par_iter().filter(|&n| is_prime(n)).count();
    println!("{count}");

    let mut pixels = vec![10u8; 1920 * 1080];
    pixels.par_iter_mut().for_each(|p| *p = p.saturating_mul(2));

    let words = vec!["альфа", "бета", "гамма"];
    let lens: Vec<usize> = words.par_iter().map(|w| w.chars().count()).collect();
    println!("{lens:?}");
}
```

- `into_par_iter`, `par_iter`, `par_iter_mut` — параллельные аналоги `into_iter`, `iter`, `iter_mut`.
- `collect` в `Vec` сохраняет порядок элементов, хотя они обрабатываются в разных потоках.
- Замыкания должны быть `Send + Sync`: компилятор не даст захватить `Rc` или изменить внешнюю переменную без синхронизации. Для накопления используйте `sum`, `reduce`, `fold` или атомарные типы, а не общий `Vec`.

## join

`rayon::join(a, b)` выполняет два замыкания, возможно параллельно, и возвращает оба результата. Это основа для рекурсивных алгоритмов «разделяй и властвуй»:

<!-- editorial: ignore-reason пример использует внешний крейт rayon -->
```rust,ignore
fn parallel_sum(xs: &[i64]) -> i64 {
    if xs.len() < 10_000 {
        return xs.iter().sum();
    }
    let (left, right) = xs.split_at(xs.len() / 2);
    let (a, b) = rayon::join(|| parallel_sum(left), || parallel_sum(right));
    a + b
}
```

Порог в 10 000 элементов нужен, чтобы не создавать задачи для крошечных кусков: накладные расходы на планирование превысят выигрыш. Rayon решает, выполнять ли вторую половину в другом потоке, в зависимости от загрузки пула.

## Что то же самое без крейта

Для простых случаев хватает стандартной библиотеки и `thread::scope`:

```rust
use std::thread;

fn parallel_sum(xs: &[i64]) -> i64 {
    let n = thread::available_parallelism().map(|n| n.get()).unwrap_or(4);
    let chunk = xs.len().div_ceil(n).max(1);
    thread::scope(|s| {
        let handles: Vec<_> = xs.chunks(chunk).map(|c| s.spawn(move || c.iter().sum::<i64>())).collect();
        handles.into_iter().map(|h| h.join().unwrap()).sum()
    })
}

let data: Vec<i64> = (1..=1_000_000).collect();
println!("{}", parallel_sum(&data));
```

```output
500000500000
```

Rayon лучше там, где куски работы неравные (одни элементы обрабатываются в сто раз дольше других) или где параллельность вложенная: перехват работы выравнивает нагрузку автоматически.

## Когда параллельность не помогает

- Работа на элемент слишком мала: сложить миллион чисел быстрее в одном потоке, чем раздать их восьми.
- Узкое место — память или диск, а не процессор.
- Внутри замыкания блокировка, за которую соревнуются все потоки.

Проверяйте выигрыш измерением на релизной сборке. Подробнее — в главе [«Производительность»](../14-PERFORMANCE/01-measure-first.md).

## Типичные ошибки

Использовать `par_iter` для операций ввода-вывода, например сетевых запросов. Rayon рассчитан на вычисления; для ожидания сети нужен асинхронный код.

Собирать результаты через `Mutex<Vec<T>>` внутри `for_each`. `collect` делает это быстрее и сохраняет порядок.

Вызывать Rayon из асинхронной задачи напрямую. Тяжёлое вычисление заблокирует поток среды выполнения; передавайте его через `spawn_blocking` или канал.

## Упражнения

1. Посчитайте частоты слов в большом тексте через `par_lines()` и `fold` + `reduce` с `HashMap`.
2. Реализуйте параллельную сортировку слиянием через `rayon::join` и сравните со стандартным `par_sort`.
3. Измерьте, при каком размере вектора параллельная сумма начинает обгонять последовательную на вашей машине.

## Источники

- [Документация rayon](https://docs.rs/rayon)
- [Rayon: README и FAQ](https://github.com/rayon-rs/rayon)
- [`std::thread::available_parallelism`](https://doc.rust-lang.org/std/thread/fn.available_parallelism.html)
