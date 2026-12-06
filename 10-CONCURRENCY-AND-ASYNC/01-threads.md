---
id: threads
type: lesson
title: "Потоки"
level: intermediate
status: review
prerequisites: [closures, ownership-rules]
edition: 2024
---

# Потоки

`std::thread::spawn` запускает функцию в новом потоке операционной системы. Потоки выполняются параллельно на разных ядрах, и порядок их работы не определён. Rust не позволяет потокам одновременно менять одни данные без синхронизации: такая программа не скомпилируется.

## Что вы узнаете

- Запускать потоки и получать результат через `JoinHandle::join`.
- Передавать данные в поток с помощью `move`.
- Понимать, что происходит при панике в потоке.
- Настраивать имя и размер стека через `thread::Builder`.

## spawn и join

```rust
use std::thread;

let handles: Vec<thread::JoinHandle<u64>> = (0..4)
    .map(|i| {
        thread::spawn(move || {
            let start = i * 250_000 + 1;
            (start..start + 250_000).sum::<u64>()
        })
    })
    .collect();

let parts: Vec<u64> = handles.into_iter().map(|h| h.join().unwrap()).collect();
println!("{parts:?}");
println!("{}", parts.iter().sum::<u64>());
```

```output
[31250125000, 93750125000, 156250125000, 218750125000]
500000500000
```

`spawn` возвращает `JoinHandle<T>`, где `T` — тип результата замыкания. `join()` ждёт завершения потока и возвращает `Result<T, _>`. Порядок вывода детерминирован, потому что результаты собираются в порядке создания потоков, а не завершения.

Если не вызвать `join`, поток продолжит работу в фоне, но завершится вместе с процессом, когда `main` вернёт управление. Незаконченная работа при этом теряется.

## move и владение

Замыкание, переданное в `spawn`, должно быть `'static`: поток может пережить функцию, которая его создала. Поэтому захватывать ссылки на локальные переменные нельзя:

```rust,compile_fail,E0373
use std::thread;

let names = vec!["a", "b"];
let h = thread::spawn(|| {
    println!("{}", names.len());
});
h.join().unwrap();
```

Решение — `move`, который передаёт владение в поток. Если данные нужны и после этого, их клонируют или разделяют через `Arc` (урок [«Mutex, RwLock и Arc»](04-shared-state.md)). Если поток гарантированно завершится до выхода из функции, удобнее [`thread::scope`](02-scoped-threads.md), который разрешает заимствования.

## Паника в потоке

```rust
use std::thread;

let h = thread::spawn(|| {
    let v: Vec<i32> = Vec::new();
    v[0]
});
match h.join() {
    Ok(v) => println!("значение {v}"),
    Err(_) => println!("поток запаниковал"),
}
println!("main продолжает работу");
```

```output
поток запаниковал
main продолжает работу
```

Паника завершает только свой поток. `join` возвращает `Err`, и главный поток решает, что делать. Сообщение паники при этом печатается в `stderr`, поэтому в выводе выше его нет. Паника в главном потоке завершает весь процесс.

## Builder

```rust
use std::thread;

let h = thread::Builder::new()
    .name("worker-1".into())
    .stack_size(4 * 1024 * 1024)
    .spawn(|| thread::current().name().map(String::from))
    .unwrap();
println!("{:?}", h.join().unwrap());
println!("{}", thread::available_parallelism().map(|n| n.get() > 0).unwrap_or(false));
```

```output
Some("worker-1")
true
```

Имя потока появляется в сообщениях паники и в отладчике. `available_parallelism()` возвращает число потоков, которое система может выполнять одновременно; на него ориентируются при выборе размера пула.

## Типичные ошибки

Создавать поток на каждую мелкую задачу. Запуск потока стоит системного вызова и выделения памяти под стек; для тысяч задач нужен пул или [Rayon](07-rayon.md).

Забыть `join` и удивляться, что часть работы не выполнилась.

Использовать `unwrap()` на результате `join` в долгоживущем сервисе. Паника одного рабочего потока превратится в падение всего процесса.

## Упражнения

1. Разделите вектор из миллиона чисел на `available_parallelism()` частей и найдите максимум в каждой в отдельном потоке.
2. Сделайте так, чтобы один из потоков паниковал, и выведите, какой именно, используя имена потоков.
3. Объясните, почему пример с `compile_fail` начинает компилироваться после добавления `move`.

## Источники

- [The Rust Programming Language, 16.1. Using Threads to Run Code Simultaneously](https://doc.rust-lang.org/book/ch16-01-threads.html)
- [`std::thread`](https://doc.rust-lang.org/std/thread/index.html)
- [`std::thread::Builder`](https://doc.rust-lang.org/std/thread/struct.Builder.html)
- [Rust Atomics and Locks, 1. Basics of Rust Concurrency](https://marabos.nl/atomics/basics.html)
