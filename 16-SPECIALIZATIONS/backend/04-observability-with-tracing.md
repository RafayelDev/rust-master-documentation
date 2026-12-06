---
id: observability-with-tracing
type: lesson
title: "Журналирование и трассировка с tracing"
level: intermediate
status: review
prerequisites: [http-with-axum, async-basics]
edition: 2024
---

# Журналирование и трассировка с tracing

В асинхронном сервере строки журнала от сотни одновременных запросов перемешиваются, и сообщение «ошибка записи в базу» без контекста бесполезно: непонятно, какой запрос, какой пользователь, какой шаг. `tracing` решает это понятием span: интервал работы с полями (идентификатор запроса, пользователь), внутри которого происходят события. Каждое событие автоматически несёт поля всех охватывающих span, а их длительности дают трассировку, по которой видно, на что ушло время.

## Что вы узнаете

- Писать события с полями макросами `info!`, `warn!`, `error!`.
- Создавать span вручную и через `#[instrument]`.
- Настраивать вывод через `tracing-subscriber`: формат, уровни, JSON.
- Понимать, как трассировка уходит в OpenTelemetry.

## События и span

```toml
[dependencies]
tracing = "0.1"
tracing-subscriber = { version = "0.3", features = ["env-filter", "json"] }
```

<!-- editorial: ignore-reason нужны крейты tracing и tracing-subscriber -->

```rust,ignore
use tracing::{debug, error, info, instrument, warn};

#[derive(Debug)]
struct Order {
    id: u64,
    total_cents: u64,
}

#[instrument(skip(order), fields(order_id = order.id))]
fn charge(order: &Order, card_token: &str) -> Result<(), String> {
    debug!(amount = order.total_cents, "списание");
    if order.total_cents == 0 {
        warn!("заказ с нулевой суммой");
        return Ok(());
    }
    if card_token.is_empty() {
        error!(reason = "нет токена карты", "платёж отклонён");
        return Err("нет токена".into());
    }
    info!("оплачено");
    Ok(())
}

fn main() {
    tracing_subscriber::fmt()
        .with_env_filter(
            tracing_subscriber::EnvFilter::try_from_default_env()
                .unwrap_or_else(|_| "info,my_service=debug".into()),
        )
        .init();

    let _ = charge(&Order { id: 7, total_cents: 125_000 }, "tok_1");
    let _ = charge(&Order { id: 8, total_cents: 990 }, "");
}
```

`#[instrument]` создаёт span с именем функции и аргументами в качестве полей. `skip(order)` исключает аргумент (он большой или содержит личные данные), а `fields(order_id = order.id)` добавляет только нужное поле. Токен карты тоже стоило бы исключить: попадание секретов в журнал — частая утечка. Для этого есть `skip_all` и явный список полей.

Поля пишутся как `ключ = значение`; `%` перед значением форматирует через `Display`, `?` — через `Debug`: `info!(user = %user.name, req = ?headers, "вход")`. Структурированные поля, в отличие от текста внутри сообщения, можно фильтровать и агрегировать в системе сбора журналов.

## Уровни и фильтры

`EnvFilter` читает переменную `RUST_LOG`. Синтаксис: `уровень` для всего или `цель=уровень` через запятую, где цель — путь модуля. `RUST_LOG=warn,my_service::payments=debug` показывает всё от уровня `warn`, а для модуля платежей — от `debug`. Фильтрация происходит до форматирования, поэтому выключенные `debug!` почти ничего не стоят.

| Уровень | Для чего |
|---|---|
| `error` | Операция не выполнена, нужна реакция человека |
| `warn` | Что-то необычное, но работа продолжается |
| `info` | Ключевые события: запуск, завершение запроса, оплата |
| `debug` | Подробности для отладки |
| `trace` | Очень подробно: каждое сообщение протокола |

## Формат вывода

Для разработки подходит человекочитаемый формат по умолчанию или `.pretty()`. В рабочей среде журналы обычно собирают системы вроде Loki, Elasticsearch или облачного сервиса, и для них удобен JSON: `tracing_subscriber::fmt().json().init()`. Каждая строка — объект с временем, уровнем, сообщением, полями события и полями текущих span.

## Span в асинхронном коде

Span привязан к будущему, а не к потоку. `#[instrument]` на `async fn` делает это автоматически. Для замыкания в `tokio::spawn` используйте `.instrument(span)` из `tracing::Instrument`: иначе задача потеряет контекст запроса.

<!-- editorial: ignore-reason нужны крейты tracing и tokio, а функция run_job находится в коде приложения -->

```rust,ignore
use tracing::Instrument;

let span = tracing::info_span!("sync_job", job_id = %job.id);
tokio::spawn(async move { run_job(job).await }.instrument(span));
```

Не используйте `span.enter()` с удержанием guard через `.await`: при переключении задачи на том же потоке span окажется «входящим» не в ту задачу.

## OpenTelemetry и метрики

Слой `tracing-opentelemetry` превращает span в трассировки OpenTelemetry и отправляет их в Jaeger, Tempo или облачный сервис. Тогда запрос, прошедший через несколько сервисов, виден как одна цепочка с длительностью каждого шага. В axum слой `TraceLayer` из `tower-http` создаёт span на каждый HTTP-запрос, и все события обработчика попадают внутрь него.

## Типичные ошибки

Писать данные в текст сообщения: `info!("пользователь {} оплатил {}", id, sum)`. Такие значения нельзя отфильтровать; пишите их полями.

Логировать на уровне `info` каждую итерацию горячего цикла. Журнал становится нечитаемым, а запись замедляет сервис. Пишите итог или используйте `debug`/`trace`.

Записывать пароли, токены и персональные данные. Используйте `skip` в `#[instrument]` и проверяйте, что `Debug` структур с секретами их скрывает.

## Упражнения

1. Подключите `tracing-subscriber` к сервису из урока про axum, добавьте `TraceLayer` и посмотрите, какие поля пишутся для каждого запроса.
2. Добавьте `#[instrument]` к обработчикам и функциям доступа к базе, исключив тела запросов. Убедитесь, что события из базы видны внутри span запроса.
3. Переключите вывод на JSON и настройте `RUST_LOG` так, чтобы модуль базы данных писал `debug`, а остальное — `info`.

## Источники

- [Документация крейта tracing](https://docs.rs/tracing)
- [Документация крейта tracing-subscriber](https://docs.rs/tracing-subscriber)
- [tracing_subscriber::EnvFilter](https://docs.rs/tracing-subscriber/latest/tracing_subscriber/filter/struct.EnvFilter.html)
- [OpenTelemetry Rust](https://opentelemetry.io/docs/languages/rust/)
