---
id: atomics-and-memory-ordering
type: lesson
title: "Атомарные операции и порядок памяти"
level: advanced
status: review
prerequisites: [shared-state, send-and-sync]
edition: 2024
---

# Атомарные операции и порядок памяти

Для счётчика запросов `Mutex<u64>` избыточен: блокировка ради одного сложения. Атомарные типы (`AtomicU64`, `AtomicBool`, `AtomicUsize`) выполняют чтение, запись и изменение как неделимые операции процессора. Сложность в другом: каждая операция принимает параметр `Ordering`, и от него зависит, что другие потоки увидят в остальной памяти.

## Что вы узнаете

- Использовать атомарные счётчики и флаги через `fetch_add`, `load`, `store`.
- Выполнять условное обновление через `compare_exchange`.
- Понимать разницу между `Relaxed`, `Acquire`/`Release` и `SeqCst`.
- Знать, когда атомарные операции лучше блокировки, а когда нет.

## Счётчик

```rust
use std::sync::atomic::{AtomicU64, Ordering};
use std::thread;

static REQUESTS: AtomicU64 = AtomicU64::new(0);

thread::scope(|s| {
    for _ in 0..4 {
        s.spawn(|| {
            for _ in 0..10_000 {
                REQUESTS.fetch_add(1, Ordering::Relaxed);
            }
        });
    }
});
println!("{}", REQUESTS.load(Ordering::Relaxed));
```

```output
40000
```

`fetch_add` прибавляет и возвращает старое значение одной неделимой операцией. Атомарные типы реализуют `Sync` и меняются через `&self`, поэтому их можно класть в `static` без `Mutex`. `Relaxed` здесь достаточно: нам важно только итоговое значение счётчика, а не порядок относительно других данных.

## compare_exchange

```rust
use std::sync::atomic::{AtomicU32, Ordering};

fn record_max(max: &AtomicU32, value: u32) {
    let mut current = max.load(Ordering::Relaxed);
    while value > current {
        match max.compare_exchange_weak(current, value, Ordering::Relaxed, Ordering::Relaxed) {
            Ok(_) => break,
            Err(actual) => current = actual,
        }
    }
}

let max = AtomicU32::new(0);
std::thread::scope(|s| {
    for chunk in [[3, 9, 1], [7, 2, 8], [5, 12, 4]] {
        let max = &max;
        s.spawn(move || {
            for v in chunk {
                record_max(max, v);
            }
        });
    }
});
println!("{}", max.load(Ordering::Relaxed));
```

```output
12
```

`compare_exchange(old, new, ...)` записывает `new`, только если текущее значение равно `old`, и сообщает, получилось ли. Если другой поток успел изменить значение, мы получаем актуальное и пробуем снова. Вариант `_weak` может изредка вернуть ошибку без причины, но на некоторых процессорах дешевле; в цикле это неважно. Для максимума есть готовый `fetch_max`, но приём с циклом подходит для любого условного обновления.

## Порядок памяти

Процессор и компилятор переставляют операции с памятью, если это не меняет результат для текущего потока. Другой поток может увидеть изменения в ином порядке. `Ordering` ограничивает такие перестановки:

- `Relaxed` — только атомарность самой операции, без гарантий порядка относительно других обращений к памяти. Подходит для счётчиков и статистики.
- `Release` (при записи) и `Acquire` (при чтении) образуют пару: всё, что поток записал до `store(Release)`, увидит другой поток после `load(Acquire)`, вернувшего это значение. Так передают готовность данных.
- `SeqCst` — единый общий порядок всех `SeqCst`-операций во всех потоках. Самый строгий и самый понятный вариант.

```rust
use std::sync::atomic::{AtomicBool, Ordering};
use std::thread;

static mut DATA: u64 = 0;
static READY: AtomicBool = AtomicBool::new(false);

thread::scope(|s| {
    s.spawn(|| {
        unsafe { DATA = 42 };
        READY.store(true, Ordering::Release);
    });
    s.spawn(|| {
        while !READY.load(Ordering::Acquire) {
            std::hint::spin_loop();
        }
        println!("{}", unsafe { DATA });
    });
});
```

```output
42
```

Пара `Release`/`Acquire` гарантирует, что второй поток, увидев `READY == true`, увидит и `DATA = 42`. С `Relaxed` в обеих операциях гарантии нет: на процессорах со слабой моделью памяти (ARM) второй поток мог бы прочитать старое значение `DATA`. Пример использует `static mut` и `unsafe` только чтобы показать механизм; в обычном коде данные передают через `Mutex`, канал или `OnceLock`.

## Когда использовать

Атомарные операции хороши для одиночных значений: счётчиков, флагов остановки, генераторов идентификаторов. Как только нужно согласованно изменить два значения, берите `Mutex`: собрать корректную структуру из нескольких атомарных переменных очень трудно. Если сомневаетесь в выборе `Ordering`, используйте `SeqCst`, а ослабляйте только с обоснованием и тестами.

## Типичные ошибки

Делать `load` и потом `store` вместо одной операции `fetch_add` или `compare_exchange`. Между ними другой поток успеет вмешаться, и обновление потеряется.

Использовать `Relaxed` для флага, который сообщает о готовности других данных. Нужна пара `Release`/`Acquire`.

Писать активное ожидание (`while !flag.load(..) {}`) в обычном коде. Оно занимает ядро впустую; для ожидания есть `Condvar`, каналы и `thread::park`.

## Упражнения

1. Сделайте генератор уникальных идентификаторов на `AtomicU64` и проверьте в восьми потоках, что повторов нет.
2. Реализуйте флаг остановки: рабочие потоки крутятся в цикле, пока `AtomicBool` не станет `true`.
3. Перепишите `record_max` через `fetch_max` и сравните код.

## Источники

- [`std::sync::atomic`](https://doc.rust-lang.org/std/sync/atomic/index.html)
- [`std::sync::atomic::Ordering`](https://doc.rust-lang.org/std/sync/atomic/enum.Ordering.html)
- [The Rustonomicon: Atomics](https://doc.rust-lang.org/nomicon/atomics.html)
- [Rust Atomics and Locks, 3. Memory Ordering](https://marabos.nl/atomics/memory-ordering.html)
