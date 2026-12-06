---
id: backend-deployment
type: lesson
title: "Сборка и развёртывание сервиса"
level: intermediate
status: review
prerequisites: [http-with-axum, observability-with-tracing, cross-compilation, os-interfaces]
edition: 2024
---

# Сборка и развёртывание сервиса

Сервис на Rust собирается в один исполняемый файл без интерпретатора и виртуальной машины. Это упрощает развёртывание: контейнер может содержать только бинарник и сертификаты, а образ весит десятки мегабайт вместо сотен. Сложности в другом: сборка медленная, и без кеширования каждая сборка образа компилирует все зависимости заново. Этот урок собирает образ Docker, настраивает проверки здоровья и корректное завершение.

## Что вы узнаете

- Писать многоэтапный Dockerfile с кешированием зависимостей.
- Выбирать базовый образ: distroless, Alpine с musl или scratch.
- Делать эндпоинты проверки здоровья и корректное завершение по `SIGTERM`.
- Настраивать сервис через переменные окружения и писать журналы в stdout.

## Dockerfile

```dockerfile
# Этап 1: план зависимостей для кеширования.
FROM rust:1.92-bookworm AS chef
RUN cargo install cargo-chef --locked
WORKDIR /app

FROM chef AS planner
COPY . .
RUN cargo chef prepare --recipe-path recipe.json

# Этап 2: сборка зависимостей (кешируется, пока не изменился Cargo.lock), затем приложения.
FROM chef AS builder
COPY --from=planner /app/recipe.json recipe.json
RUN cargo chef cook --release --recipe-path recipe.json
COPY . .
RUN cargo build --release --locked --bin notes-service

# Этап 3: минимальный образ для запуска.
FROM gcr.io/distroless/cc-debian12:nonroot
COPY --from=builder /app/target/release/notes-service /usr/local/bin/notes-service
EXPOSE 3000
ENV RUST_LOG=info
ENTRYPOINT ["/usr/local/bin/notes-service"]
```

Docker кеширует слои: если файл, скопированный командой `COPY`, не изменился, следующий шаг не выполняется заново. Без `cargo-chef` любое изменение в `src/` инвалидирует слой с `cargo build`, и все зависимости компилируются с нуля. `cargo chef cook` собирает только зависимости по `recipe.json`, который меняется лишь вместе с `Cargo.toml` и `Cargo.lock`.

`--locked` запрещает Cargo менять `Cargo.lock` при сборке: в образ попадают ровно те версии, что проверены в CI.

## Базовый образ

| Образ | Размер | Комментарий |
|---|---|---|
| `distroless/cc` | около 20–30 МБ | glibc и libgcc, без оболочки и пакетного менеджера |
| `debian:bookworm-slim` | около 75 МБ | Есть оболочка для отладки, больше уязвимостей для сканеров |
| `alpine` + сборка под `x86_64-unknown-linux-musl` | около 10 МБ | musl; производительность аллокатора musl ниже, часто заменяют на `mimalloc` |
| `scratch` + статический бинарник musl | размер бинарника | Ничего, кроме вашего файла; добавьте CA-сертификаты для исходящего HTTPS |

Бинарник, собранный в `rust:bookworm`, связан с glibc этой версии Debian; запускайте его на образе с той же или более новой glibc. Тег `nonroot` запускает процесс не от root, что ограничивает ущерб при взломе.

## Здоровье и завершение

Оркестратор (Kubernetes, Nomad, ECS) спрашивает сервис о состоянии двумя способами:

- liveness: «процесс жив?». Простой `GET /health` возвращает 200. Если ответа нет, контейнер перезапускают.
- readiness: «готов принимать трафик?». `GET /ready` проверяет соединение с базой и возвращает 503, пока сервис не готов. Трафик на него не направляется, но перезапуска нет.

При остановке Kubernetes отправляет `SIGTERM` и ждёт `terminationGracePeriodSeconds` (по умолчанию 30 секунд). Сервис должен перестать принимать новые соединения и завершить текущие запросы. В axum это `with_graceful_shutdown` с будущим, которое ждёт `SIGTERM` или Ctrl+C:

<!-- editorial: ignore-reason нужны крейты tokio с feature signal и tracing -->

```rust,ignore
async fn shutdown_signal() {
    let ctrl_c = async { tokio::signal::ctrl_c().await.expect("обработчик Ctrl+C") };
    #[cfg(unix)]
    let terminate = async {
        tokio::signal::unix::signal(tokio::signal::unix::SignalKind::terminate())
            .expect("обработчик SIGTERM")
            .recv()
            .await;
    };
    #[cfg(not(unix))]
    let terminate = std::future::pending::<()>();

    tokio::select! {
        _ = ctrl_c => {},
        _ = terminate => {},
    }
    tracing::info!("получен сигнал остановки");
}
```

## Конфигурация и журналы

Конфигурация приходит из переменных окружения: адрес базы, порт, уровень журнала. Секреты (пароли, ключи) подставляет оркестратор из хранилища секретов, а не образ. Журналы пишутся в stdout в формате JSON; их собирает платформа, и файлы журналов внутри контейнера не нужны.

Ограничения ресурсов задаёт оркестратор. Tokio по умолчанию создаёт рабочих потоков по числу ядер, которое видит процесс; при жёстком ограничении CPU контейнера стоит задать число потоков явно через `#[tokio::main(worker_threads = N)]` или переменную `TOKIO_WORKER_THREADS`.

## Типичные ошибки

Копировать весь проект до сборки зависимостей. Каждое изменение кода пересобирает всё, и сборка образа занимает десятки минут.

Собирать отладочную версию в образ. Она в разы медленнее и больше; используйте `--release`.

Не обрабатывать `SIGTERM`. При каждом развёртывании активные запросы обрываются, а клиенты получают ошибки.

## Упражнения

1. Соберите образ сервиса из урока про axum по Dockerfile из урока и сравните размер с образом на основе `rust:1.92`.
2. Измените одну строку в `src/main.rs` и пересоберите образ. Проверьте по выводу Docker, что слой с зависимостями взят из кеша.
3. Добавьте `GET /ready`, который проверяет пул соединений к базе, и обработку `SIGTERM`. Запустите контейнер и остановите его `docker stop`, наблюдая журнал.

## Источники

- [cargo-chef](https://github.com/LukeMathWalker/cargo-chef)
- [Docker: Multi-stage builds](https://docs.docker.com/build/building/multi-stage/)
- [Distroless container images](https://github.com/GoogleContainerTools/distroless)
- [Kubernetes: Configure Liveness, Readiness and Startup Probes](https://kubernetes.io/docs/tasks/configure-pod-container/configure-liveness-readiness-startup-probes/)
- [axum: graceful shutdown example](https://github.com/tokio-rs/axum/tree/main/examples/graceful-shutdown)
