---
id: tokio
type: lesson
title: "Tokio на практике"
level: intermediate
status: review
prerequisites: [async-basics]
edition: 2024
---

# Tokio на практике

Tokio — самая распространённая асинхронная среда выполнения для Rust. На ней построены axum, tonic, reqwest, sqlx и большая часть сетевых крейтов. Этот урок собирает то, что нужно для первого сервиса: настройку среды, сетевой ввод-вывод, задачи, асинхронные каналы и мьютексы, выполнение блокирующего кода.

## Что вы узнаете

- Выбирать набор возможностей крейта и тип среды выполнения.
- Написать TCP-сервер, который обслуживает каждое соединение в отдельной задаче.
- Обмениваться данными между задачами через `tokio::sync::mpsc` и защищать общее состояние.
- Выполнять блокирующий код через `spawn_blocking`.

## Подключение

```toml
[dependencies]
tokio = { version = "1", features = ["full"] }
```

`full` включает всё: сеть, таймеры, файловую систему, процессы, макросы. В библиотеках включают только нужное, например `["rt", "net", "macros"]`, чтобы не заставлять пользователей компилировать лишнее.

`#[tokio::main]` по умолчанию создаёт многопоточную среду с числом рабочих потоков по числу ядер. `#[tokio::main(flavor = "current_thread")]` выполняет все задачи в одном потоке; это удобно для тестов и простых утилит.

## Эхо-сервер

<!-- editorial: ignore-reason пример использует внешний крейт tokio и открывает сетевой порт -->
```rust,ignore
use tokio::io::{AsyncBufReadExt, AsyncWriteExt, BufReader};
use tokio::net::TcpListener;

#[tokio::main]
async fn main() -> std::io::Result<()> {
    let listener = TcpListener::bind("127.0.0.1:7878").await?;
    println!("слушаю 127.0.0.1:7878");

    loop {
        let (socket, addr) = listener.accept().await?;
        tokio::spawn(async move {
            let (reader, mut writer) = socket.into_split();
            let mut lines = BufReader::new(reader).lines();
            while let Ok(Some(line)) = lines.next_line().await {
                if writer.write_all(format!("{line}\n").as_bytes()).await.is_err() {
                    break;
                }
            }
            println!("{addr} отключился");
        });
    }
}
```

Каждое соединение обслуживает своя задача, созданная через `tokio::spawn`. Задача весит несколько сотен байт, а не мегабайты стека, поэтому тысячи соединений не проблема. `into_split` делит сокет на половины для чтения и записи. Проверить сервер можно командой `nc 127.0.0.1 7878` или `telnet`.

## Каналы и общее состояние

<!-- editorial: ignore-reason пример использует внешний крейт tokio -->
```rust,ignore
use std::collections::HashMap;
use std::sync::{Arc, Mutex};
use tokio::sync::mpsc;

#[tokio::main]
async fn main() {
    let (tx, mut rx) = mpsc::channel::<(String, u32)>(100);
    let stats: Arc<Mutex<HashMap<String, u32>>> = Arc::default();

    let writer = {
        let stats = Arc::clone(&stats);
        tokio::spawn(async move {
            while let Some((key, n)) = rx.recv().await {
                *stats.lock().unwrap().entry(key).or_default() += n;
            }
        })
    };

    for i in 0..10 {
        let tx = tx.clone();
        tokio::spawn(async move {
            tx.send((format!("worker-{}", i % 3), 1)).await.unwrap();
        });
    }
    drop(tx);
    writer.await.unwrap();
    println!("{:?}", stats.lock().unwrap().len());
}
```

- `tokio::sync::mpsc::channel(n)` — ограниченный асинхронный канал: `send(...).await` ждёт, если очередь полна, не блокируя поток.
- Стандартный `std::sync::Mutex` годится, если блокировка держится недолго и не пересекает `.await`. Так рекомендует и документация Tokio.
- `tokio::sync::Mutex` нужен, только если защиту приходится держать через `.await`. Он медленнее стандартного.
- Для других схем есть `oneshot` (один ответ), `broadcast` (каждому подписчику) и `watch` (последнее значение).

## Блокирующий код

<!-- editorial: ignore-reason пример использует внешний крейт tokio -->
```rust,ignore
let hash = tokio::task::spawn_blocking(move || {
    expensive_password_hash(&password)
})
.await
.unwrap();
```

`spawn_blocking` выполняет замыкание в отдельном пуле потоков, предназначенном для блокирующих операций. Туда отправляют синхронные библиотеки, тяжёлые вычисления и работу с файлами через `std::fs`. Без этого задача займёт рабочий поток, и остальные задачи на нём будут ждать.

## Тесты

<!-- editorial: ignore-reason пример использует внешний крейт tokio -->
```rust,ignore
#[tokio::test]
async fn echo_returns_line() {
    let result = process("ping").await;
    assert_eq!(result, "ping");
}
```

`#[tokio::test]` создаёт однопоточную среду для каждого теста. Для тестов со временем полезна возможность `test-util` и `tokio::time::pause()`: время останавливается, и `sleep` на час выполняется мгновенно.

## Типичные ошибки

Создавать среду выполнения внутри асинхронной функции (`Runtime::new().block_on(...)`). Tokio завершится паникой: вложенные среды запрещены. Используйте `.await` или `spawn_blocking`.

Держать `std::sync::MutexGuard` через `.await`. Задача перестанет быть `Send`, и `tokio::spawn` не скомпилируется.

Забыть, что задача, созданная через `spawn`, продолжает работать после уничтожения `JoinHandle`. Чтобы остановить её, вызывайте `handle.abort()` или используйте механизмы отмены из урока [«Отмена, тайм-ауты, select и обратное давление»](11-async-patterns.md).

## Упражнения

1. Превратите эхо-сервер в чат: каждая строка рассылается всем подключённым клиентам через `broadcast`.
2. Ограничьте число одновременных соединений сотней с помощью `tokio::sync::Semaphore`.
3. Напишите тест с `tokio::time::pause()`, который проверяет срабатывание таймера через 10 минут без реального ожидания.

## Источники

- [Tokio Tutorial](https://tokio.rs/tokio/tutorial)
- [Документация Tokio](https://docs.rs/tokio)
- [Tokio Tutorial: Shared state](https://tokio.rs/tokio/tutorial/shared-state)
- [`tokio::task::spawn_blocking`](https://docs.rs/tokio/latest/tokio/task/fn.spawn_blocking.html)
