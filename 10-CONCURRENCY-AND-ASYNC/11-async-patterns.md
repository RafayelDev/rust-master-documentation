---
id: async-patterns
type: lesson
title: "Отмена, тайм-ауты, select и обратное давление"
level: advanced
status: review
prerequisites: [tokio, futures-and-executors]
edition: 2024
---

# Отмена, тайм-ауты, select и обратное давление

В асинхронном Rust футура отменяется простым уничтожением: если её больше никто не опрашивает и она уничтожена, работа прекращается в последней точке `.await`. На этом построены тайм-ауты и `select!`. Удобство имеет обратную сторону: код должен быть готов к тому, что выполнение оборвётся на любом `.await`.

## Что вы узнаете

- Ограничивать время операции через `tokio::time::timeout`.
- Ждать первого из нескольких событий через `tokio::select!`.
- Понимать безопасность отмены и какие операции её не выдерживают.
- Ограничивать нагрузку: семафоры, ограниченные каналы, `buffer_unordered`.
- Корректно останавливать сервис по сигналу.

## Тайм-аут

<!-- editorial: ignore-reason пример использует внешний крейт tokio -->
```rust,ignore
use std::time::Duration;
use tokio::time::timeout;

match timeout(Duration::from_secs(2), fetch_profile(user_id)).await {
    Ok(Ok(profile)) => render(profile),
    Ok(Err(e)) => eprintln!("ошибка запроса: {e}"),
    Err(_) => eprintln!("тайм-аут"),
}
```

`timeout` оборачивает футуру. Если время вышло раньше, она уничтожается, и возвращается `Err(Elapsed)`. Два уровня `Result` различают «операция завершилась ошибкой» и «операция не успела».

## select!

<!-- editorial: ignore-reason пример использует внешний крейт tokio -->
```rust,ignore
use tokio::sync::mpsc;
use tokio::time::{interval, Duration};

async fn worker(mut jobs: mpsc::Receiver<Job>, mut shutdown: tokio::sync::watch::Receiver<bool>) {
    let mut tick = interval(Duration::from_secs(30));
    loop {
        tokio::select! {
            Some(job) = jobs.recv() => process(job).await,
            _ = tick.tick() => report_health(),
            _ = shutdown.changed() => {
                println!("останавливаюсь");
                break;
            }
        }
    }
}
```

`select!` опрашивает все ветки и выполняет первую готовую. Остальные футуры уничтожаются. Образец `Some(job) = ...` работает как фильтр: если `recv()` вернул `None` (канал закрыт), ветка отключается, и `select!` ждёт остальные.

## Безопасность отмены

Когда `select!` выбирает одну ветку, футуры других веток уничтожаются посреди работы. Это безопасно, если прерванная операция не потеряла данные:

- `mpsc::Receiver::recv` безопасен: сообщение либо получено, либо осталось в канале.
- `AsyncReadExt::read_exact` небезопасен: часть байт уже прочитана в буфер и пропадёт.
- Своя `async fn`, которая сначала изменяет состояние, а потом делает `.await`, может оставить его наполовину обновлённым.

Документация Tokio отмечает для каждого метода, безопасен ли он при отмене. Если операция небезопасна, создайте футуру один раз вне цикла и передавайте в `select!` ссылку на неё (`&mut fut`), чтобы она не пересоздавалась на каждой итерации.

## Обратное давление

Асинхронная программа легко принимает больше работы, чем успевает выполнить: каждое `spawn` дёшево, и очередь задач растёт без предела. Ограничители:

<!-- editorial: ignore-reason пример использует внешние крейты tokio и futures -->
```rust,ignore
use futures::stream::{self, StreamExt};
use std::sync::Arc;
use tokio::sync::Semaphore;

// не больше 10 запросов одновременно
let results: Vec<_> = stream::iter(urls)
    .map(|url| async move { download(&url).await })
    .buffer_unordered(10)
    .collect()
    .await;

// то же для независимых задач
let limit = Arc::new(Semaphore::new(10));
for url in urls {
    let permit = Arc::clone(&limit).acquire_owned().await.unwrap();
    tokio::spawn(async move {
        let _permit = permit;
        download(&url).await
    });
}
```

- `buffer_unordered(n)` держит в работе не больше `n` футур из потока.
- `Semaphore` выдаёт ограниченное число разрешений; разрешение освобождается при уничтожении.
- Ограниченный канал `mpsc::channel(n)` заставляет отправителя ждать, пока получатель не освободит место.

## Корректная остановка

<!-- editorial: ignore-reason пример использует внешний крейт tokio -->
```rust,ignore
#[tokio::main]
async fn main() {
    let (stop_tx, stop_rx) = tokio::sync::watch::channel(false);
    let server = tokio::spawn(run_server(stop_rx));

    tokio::signal::ctrl_c().await.unwrap();
    println!("получен Ctrl+C, завершаю работу");
    stop_tx.send(true).unwrap();

    let _ = tokio::time::timeout(std::time::Duration::from_secs(10), server).await;
}
```

Сервис получает сигнал, рассылает его задачам через `watch`, даёт им время закончить текущие запросы и завершается. Тайм-аут на ожидание не даёт зависшей задаче держать процесс вечно.

## Типичные ошибки

Использовать в `select!` небезопасную при отмене операцию внутри цикла. Данные теряются молча и редко, поэтому такую ошибку трудно поймать тестами.

Запускать задачу на каждый входящий запрос без ограничения. Под нагрузкой память растёт, пока процесс не упадёт.

Ставить тайм-аут на внешний вызов, но не на запись ответа клиенту. Медленный клиент займёт ресурсы так же надёжно, как медленный сервер.

## Упражнения

1. Напишите функцию, которая делает запрос с тайм-аутом в 1 секунду и до трёх повторов с паузой 200 мс.
2. Добавьте в эхо-сервер из урока [«Tokio на практике»](10-tokio.md) корректную остановку по Ctrl+C.
3. Найдите в документации Tokio раздел «Cancel safety» для `AsyncBufReadExt::read_line` и объясните, почему метод небезопасен.

## Источники

- [Tokio Tutorial: Select](https://tokio.rs/tokio/tutorial/select)
- [Tokio: Graceful Shutdown](https://tokio.rs/tokio/topics/shutdown)
- [`tokio::time::timeout`](https://docs.rs/tokio/latest/tokio/time/fn.timeout.html)
- [`tokio::sync::Semaphore`](https://docs.rs/tokio/latest/tokio/sync/struct.Semaphore.html)
- [`futures::stream::StreamExt::buffer_unordered`](https://docs.rs/futures/latest/futures/stream/trait.StreamExt.html#method.buffer_unordered)
