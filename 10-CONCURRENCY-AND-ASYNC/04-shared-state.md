---
id: shared-state
type: lesson
title: "Mutex, RwLock и Arc"
level: intermediate
status: review
prerequisites: [threads, rc-and-arc, interior-mutability]
edition: 2024
---

# Mutex, RwLock и Arc

Иногда данные удобнее не передавать, а держать в одном месте: кеш, счётчики, общий реестр. Тогда нужны два инструмента. `Arc` даёт разделяемое владение между потоками. `Mutex` или `RwLock` гарантирует, что в каждый момент данные меняет только один поток.

## Что вы узнаете

- Защищать данные `Mutex` и понимать, как работает защита блокировки (guard).
- Выбирать между `Mutex` и `RwLock`.
- Понимать, что такое отравление блокировки и как с ним обращаться.
- Избегать взаимных блокировок.

## Arc<Mutex<T>>

```rust
use std::collections::HashMap;
use std::sync::{Arc, Mutex};
use std::thread;

let counts: Arc<Mutex<HashMap<String, u32>>> = Arc::new(Mutex::new(HashMap::new()));
let pages = ["/", "/about", "/", "/blog", "/", "/blog"];

let handles: Vec<_> = pages
    .chunks(2)
    .map(|chunk| {
        let counts = Arc::clone(&counts);
        let chunk: Vec<String> = chunk.iter().map(|s| s.to_string()).collect();
        thread::spawn(move || {
            for page in chunk {
                *counts.lock().unwrap().entry(page).or_insert(0) += 1;
            }
        })
    })
    .collect();

for h in handles {
    h.join().unwrap();
}

let mut result: Vec<_> = counts.lock().unwrap().clone().into_iter().collect();
result.sort();
println!("{result:?}");
```

```output
[("/", 3), ("/about", 1), ("/blog", 2)]
```

`lock()` блокирует поток, пока мьютекс занят, и возвращает `MutexGuard`. Через него доступны данные, а при уничтожении защиты блокировка снимается. Добраться до данных в обход `lock()` нельзя: `Mutex<T>` владеет `T`, и тип не даёт к нему другого пути. Так Rust связывает данные с блокировкой, которая их защищает.

## Короткие критические секции

Держите блокировку как можно меньше времени:

```rust
use std::sync::Mutex;

let log = Mutex::new(Vec::<String>::new());

fn expensive(n: u32) -> String {
    format!("результат {}", n * n)
}

for n in 1..=3 {
    let line = expensive(n);
    log.lock().unwrap().push(line);
}
println!("{:?}", log.lock().unwrap());
```

```output
["результат 1", "результат 4", "результат 9"]
```

Дорогое вычисление выполняется до взятия блокировки, а внутри неё только `push`. Если бы `expensive` вызывалась под блокировкой, другие потоки ждали бы всё это время.

## RwLock

`RwLock` разрешает много читателей одновременно или одного писателя:

```rust
use std::sync::{Arc, RwLock};
use std::thread;

let config = Arc::new(RwLock::new(String::from("v1")));

let readers: Vec<_> = (0..3)
    .map(|_| {
        let c = Arc::clone(&config);
        thread::spawn(move || c.read().unwrap().len())
    })
    .collect();
let total: usize = readers.into_iter().map(|h| h.join().unwrap()).sum();

*config.write().unwrap() = String::from("v2-final");
println!("{total} {}", config.read().unwrap());
```

```output
6 v2-final
```

`RwLock` выигрывает, когда чтений гораздо больше, чем записей, и каждое чтение длится заметное время. Для коротких операций обычный `Mutex` часто не медленнее: учёт читателей тоже стоит. Измеряйте на своей нагрузке.

## Отравление

Если поток паникует, держа блокировку, мьютекс помечается как отравленный: данные могли остаться в несогласованном состоянии. Следующий `lock()` вернёт `Err(PoisonError)`. Поэтому в примерах стоит `unwrap()`: паника в одном потоке превращается в панику в следующем, который тронет те же данные. Если состояние можно проверить и восстановить, используйте `lock().unwrap_or_else(|e| e.into_inner())`.

## Взаимная блокировка

Два потока, которые берут блокировки A и B в разном порядке, могут навсегда ждать друг друга. Компилятор такое не обнаруживает. Правила, которые помогают:

- всегда берите несколько блокировок в одном и том же порядке;
- не вызывайте под блокировкой код, который может взять другую блокировку (обратные вызовы, методы трейтов);
- не держите защиту дольше, чем нужно; при необходимости уничтожайте её явно через `drop(guard)`.

## Типичные ошибки

`Mutex` в однопоточном коде. Для внутренней изменяемости без потоков достаточно `RefCell`.

Держать `MutexGuard` через `.await` в асинхронном коде. Стандартный `MutexGuard` не реализует `Send`, и задача не сможет перейти в другой поток; для этого нужен асинхронный мьютекс или перестройка кода.

`let _ = m.lock().unwrap();` в надежде удержать блокировку. Значение сразу уничтожается; нужен `let _guard`.

## Упражнения

1. Перепишите пример со счётчиками страниц так, чтобы каждый поток считал свою `HashMap` локально, а слияние происходило под блокировкой один раз.
2. Смоделируйте взаимную блокировку двумя `Mutex` и двумя потоками, затем исправьте порядок захвата.
3. Сделайте так, чтобы один поток запаниковал под блокировкой, и восстановите данные через `into_inner`.

## Источники

- [The Rust Programming Language, 16.3. Shared-State Concurrency](https://doc.rust-lang.org/book/ch16-03-shared-state.html)
- [`std::sync::Mutex`](https://doc.rust-lang.org/std/sync/struct.Mutex.html)
- [`std::sync::RwLock`](https://doc.rust-lang.org/std/sync/struct.RwLock.html)
- [Rust Atomics and Locks, 1. Locking: Mutexes and RwLocks](https://marabos.nl/atomics/basics.html#locking)
