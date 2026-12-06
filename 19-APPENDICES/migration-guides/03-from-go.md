---
id: from-go
type: guide
title: "Rust для программистов на Go"
status: review
---

# Rust для программистов на Go

Go и Rust часто сравнивают, но решают они разные задачи. Go даёт простой язык, сборщик мусора и встроенную среду выполнения для горутин; Rust отказывается от сборщика и встроенной среды ради контроля над памятью и временем, а платит за это более сложным языком. Если вы пишете сетевые сервисы на Go, в Rust вы найдёте знакомую модель каналов и задач, но владение и времена жизни придётся учить с нуля.

## Соответствие понятий

| Go | Rust | Где читать |
|---|---|---|
| `struct`, методы | `struct` и `impl` | [«Структуры»](../../05-DATA-STRUCTURES/01-structs.md), [«Методы и блоки impl»](../../05-DATA-STRUCTURES/02-methods-and-impl.md) |
| интерфейсы (неявная реализация) | трейты (явный `impl Trait for Type`) | [«Трейты»](../../07-GENERICS-AND-TRAITS/02-traits.md) |
| `interface{}` / `any` | `Box<dyn Any>`, но обычно — обобщённый тип или `enum` | [«Трейт-объекты и dyn»](../../07-GENERICS-AND-TRAITS/07-trait-objects.md) |
| срез `[]T` | `Vec<T>` (владеет) и `&[T]` (заимствует) | [«Вектор Vec<T>»](../../05-DATA-STRUCTURES/07-vec.md), [«Срезы»](../../04-OWNERSHIP-SYSTEM/05-slices.md) |
| `map[K]V` | `HashMap<K, V>` | [«HashMap и BTreeMap»](../../05-DATA-STRUCTURES/08-hashmap-and-btreemap.md) |
| `nil` | `Option<T>` | [«Option вместо null»](../../05-DATA-STRUCTURES/04-option.md) |
| `if err != nil { return err }` | оператор `?` | [«Result и оператор ?»](../../06-ERROR-HANDLING/02-result-and-question-mark.md) |
| `panic` / `recover` | `panic!`; перехват — `catch_unwind`, редко | [«Паника и когда она допустима»](../../06-ERROR-HANDLING/01-panic.md) |
| `defer` | `Drop` | [«Drop и RAII»](../../04-OWNERSHIP-SYSTEM/09-drop-and-raii.md) |
| горутины | потоки `std::thread` или асинхронные задачи `tokio::spawn` | [«Потоки»](../../10-CONCURRENCY-AND-ASYNC/01-threads.md), [«Tokio на практике»](../../10-CONCURRENCY-AND-ASYNC/10-tokio.md) |
| каналы `chan T` | `std::sync::mpsc`, `tokio::sync::mpsc`, `crossbeam-channel` | [«Каналы»](../../10-CONCURRENCY-AND-ASYNC/03-message-passing.md) |
| `select` | `tokio::select!`, `crossbeam_channel::select!` | [«Отмена, тайм-ауты, select и обратное давление»](../../10-CONCURRENCY-AND-ASYNC/11-async-patterns.md) |
| `sync.Mutex`, `sync.WaitGroup` | `Mutex<T>`, `thread::scope` или `JoinSet` | [«Mutex, RwLock и Arc»](../../10-CONCURRENCY-AND-ASYNC/04-shared-state.md), [«Потоки с ограниченной областью: thread::scope»](../../10-CONCURRENCY-AND-ASYNC/02-scoped-threads.md) |
| `context.Context` | `CancellationToken` из `tokio-util`, тайм-ауты `tokio::time` | [«Отмена, тайм-ауты, select и обратное давление»](../../10-CONCURRENCY-AND-ASYNC/11-async-patterns.md) |
| встраивание структур | композиция и делегирование | [«Структуры»](../../05-DATA-STRUCTURES/01-structs.md) |
| нулевые значения | `Default` | [«Стандартные трейты: Debug, Clone, PartialEq, Ord, Hash, Default»](../../07-GENERICS-AND-TRAITS/04-standard-traits.md) |
| `go mod`, `go test`, `gofmt`, `go vet` | `cargo`, `cargo test`, `rustfmt`, `clippy` | [«Пакеты, крейты и модули»](../../12-CARGO-AND-ECOSYSTEM/01-packages-and-crates.md) |
| детектор гонок `-race` | компилятор: трейты `Send` и `Sync` | [«Send и Sync»](../../10-CONCURRENCY-AND-ASYNC/05-send-and-sync.md) |

## Обработка ошибок

Шаблон Go:

```go
func readConfig(path string) (Config, error) {
    data, err := os.ReadFile(path)
    if err != nil {
        return Config{}, fmt.Errorf("read %s: %w", path, err)
    }
    ...
}
```

В Rust та же цепочка короче, а забыть проверку невозможно: значение внутри `Result` недоступно, пока вы его не разобрали.

```rust,no_run
use std::fs;
use std::io;

fn read_port(path: &str) -> Result<u16, Box<dyn std::error::Error>> {
    let text = fs::read_to_string(path)
        .map_err(|e| io::Error::new(e.kind(), format!("read {path}: {e}")))?;
    let port: u16 = text.trim().parse()?;
    Ok(port)
}

fn main() {
    match read_port("port.txt") {
        Ok(p) => println!("port {p}"),
        Err(e) => eprintln!("error: {e}"),
    }
}
```

Аналог `%w` и `errors.Is` в Rust — типы ошибок с источником (`source()`), которые удобно писать через `thiserror`, и `anyhow::Context` для добавления контекста. См. [«thiserror и anyhow»](../../06-ERROR-HANDLING/05-thiserror-and-anyhow.md).

## Горутины и каналы

Модель «рабочие читают из канала, результат уходит в другой канал» переносится почти дословно на потоки:

```rust
use std::sync::mpsc;
use std::thread;

fn main() {
    let (jobs_tx, jobs_rx) = mpsc::channel::<u64>();
    let (results_tx, results_rx) = mpsc::channel::<u64>();
    let jobs_rx = std::sync::Arc::new(std::sync::Mutex::new(jobs_rx));

    let mut workers = Vec::new();
    for _ in 0..3 {
        let rx = std::sync::Arc::clone(&jobs_rx);
        let tx = results_tx.clone();
        workers.push(thread::spawn(move || {
            loop {
                let job = rx.lock().unwrap().recv();
                match job {
                    Ok(n) => tx.send(n * n).unwrap(),
                    Err(_) => break,
                }
            }
        }));
    }
    drop(results_tx);

    for n in 1..=5 {
        jobs_tx.send(n).unwrap();
    }
    drop(jobs_tx);

    let sum: u64 = results_rx.iter().sum();
    for w in workers {
        w.join().unwrap();
    }
    println!("sum of squares: {sum}");
}
```

```output
sum of squares: 55
```

Отличия от Go видны в коде. `mpsc` — это «много отправителей, один получатель», поэтому общий получатель для нескольких рабочих обёрнут в `Arc<Mutex<_>>`; в `crossbeam-channel` получатель клонируется, как в Go. Канал закрывается, когда удалены все отправители: `drop(jobs_tx)` играет роль `close(jobs)`.

Поток в Rust — это поток ОС, а не горутина: десятки тысяч потоков обойдутся дорого. Для тысяч одновременных соединений используйте `async` и Tokio, где задачи лёгкие, как горутины. Разница в том, что среда выполнения подключается как библиотека, а функции, которые ждут ввода-вывода, помечаются `async`. См. [«Основы async/await»](../../10-CONCURRENCY-AND-ASYNC/08-async-basics.md).

## Что компилятор запретит

Горутина в Go может захватить переменную по ссылке, и гонку покажет только `-race` во время работы. В Rust поток, который может пережить функцию, не может заимствовать её локальные переменные:

```rust,compile_fail,E0373
use std::thread;

fn main() {
    let mut hits = Vec::new();
    let h = thread::spawn(|| {
        hits.push(1);
    });
    h.join().unwrap();
}
```

Решения: передать владение (`move`), разделить данные через `Arc<Mutex<_>>` или использовать `thread::scope`, который гарантирует, что потоки завершатся до выхода из области видимости.

## Что будет непривычно

- Интерфейс в Go реализуется молча, если совпали методы. Трейт в Rust реализуется явно, и реализовать чужой трейт для чужого типа нельзя. См. [«Когерентность и правило сироты»](../../07-GENERICS-AND-TRAITS/11-coherence-and-orphan-rule.md).
- Обобщённые типы в Rust мономорфизируются: для каждого типа создаётся своя копия кода. Это быстро, но увеличивает размер бинарника и время компиляции. См. [«Мономорфизация и динамическая диспетчеризация»](../../09-MEMORY-AND-INTERNALS/03-monomorphization-and-dispatch.md).
- Компиляция заметно медленнее, чем в Go. Помогают `cargo check` во время работы и разбиение на крейты рабочего пространства.
- Нулевых значений нет: каждое поле должно быть инициализировано. `#[derive(Default)]` даёт аналог.

## Куда дальше

- Серверная разработка: [«Tokio на практике»](../../10-CONCURRENCY-AND-ASYNC/10-tokio.md), [«HTTP-сервис на axum»](../../16-SPECIALIZATIONS/backend/02-http-with-axum.md), [«Базы данных с sqlx»](../../16-SPECIALIZATIONS/backend/03-databases-with-sqlx.md).
- Утилиты командной строки, которые в Go пишут на `cobra`: [«Утилита командной строки с clap»](../../16-SPECIALIZATIONS/systems/01-cli-with-clap.md).
- Проект для закрепления: [«Проект: асинхронный чат на Tokio»](../../18-PRACTICE/projects/05-project-async-chat.md).
