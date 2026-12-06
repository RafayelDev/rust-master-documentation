---
id: http-with-axum
type: lesson
title: "HTTP-сервис на axum"
level: intermediate
status: review
prerequisites: [tokio, serde, application-errors-and-config]
edition: 2024
---

# HTTP-сервис на axum

axum — веб-фреймворк команды Tokio. Он построен на `hyper` (HTTP) и `tower` (промежуточные слои), а обработчики в нём — обычные асинхронные функции, аргументы которых описывают, что взять из запроса. Макросов для маршрутов нет: маршрутизатор собирается вызовами методов, и ошибки в типах обработчиков видны при компиляции. Этот урок строит небольшой сервис заметок с состоянием, JSON, обработкой ошибок и тестом.

## Что вы узнаете

- Собирать маршрутизатор и запускать сервер.
- Извлекать данные запроса: путь, параметры, JSON, общее состояние.
- Превращать ошибки в HTTP-ответы через `IntoResponse`.
- Добавлять промежуточные слои и тестировать обработчики без сети.

## Сервис заметок

```toml
[dependencies]
axum = "0.8"
tokio = { version = "1", features = ["macros", "rt-multi-thread", "net", "signal"] }
serde = { version = "1", features = ["derive"] }
serde_json = "1"
tower-http = { version = "0.6", features = ["trace", "timeout"] }
```

<!-- editorial: ignore-reason нужны крейты axum, tokio, serde и serde_json; пример написан для axum 0.8 -->

```rust,ignore
use std::collections::HashMap;
use std::sync::{Arc, RwLock};

use axum::extract::{Path, State};
use axum::http::StatusCode;
use axum::response::{IntoResponse, Response};
use axum::routing::get;
use axum::{Json, Router};
use serde::{Deserialize, Serialize};

#[derive(Clone, Default)]
struct AppState {
    notes: Arc<RwLock<HashMap<u64, Note>>>,
    next_id: Arc<std::sync::atomic::AtomicU64>,
}

#[derive(Clone, Serialize)]
struct Note {
    id: u64,
    text: String,
}

#[derive(Deserialize)]
struct NewNote {
    text: String,
}

enum ApiError {
    NotFound,
    Validation(String),
}

impl IntoResponse for ApiError {
    fn into_response(self) -> Response {
        let (status, message) = match self {
            ApiError::NotFound => (StatusCode::NOT_FOUND, "заметка не найдена".to_string()),
            ApiError::Validation(m) => (StatusCode::UNPROCESSABLE_ENTITY, m),
        };
        (status, Json(serde_json::json!({ "error": message }))).into_response()
    }
}

async fn create_note(
    State(state): State<AppState>,
    Json(input): Json<NewNote>,
) -> Result<(StatusCode, Json<Note>), ApiError> {
    if input.text.trim().is_empty() {
        return Err(ApiError::Validation("текст не может быть пустым".into()));
    }
    let id = state.next_id.fetch_add(1, std::sync::atomic::Ordering::Relaxed) + 1;
    let note = Note { id, text: input.text };
    state.notes.write().unwrap().insert(id, note.clone());
    Ok((StatusCode::CREATED, Json(note)))
}

async fn get_note(
    State(state): State<AppState>,
    Path(id): Path<u64>,
) -> Result<Json<Note>, ApiError> {
    state.notes.read().unwrap().get(&id).cloned().map(Json).ok_or(ApiError::NotFound)
}

async fn list_notes(State(state): State<AppState>) -> Json<Vec<Note>> {
    let mut notes: Vec<Note> = state.notes.read().unwrap().values().cloned().collect();
    notes.sort_by_key(|n| n.id);
    Json(notes)
}

fn app(state: AppState) -> Router {
    Router::new()
        .route("/health", get(|| async { "ok" }))
        .route("/notes", get(list_notes).post(create_note))
        .route("/notes/{id}", get(get_note))
        .with_state(state)
}

#[tokio::main]
async fn main() -> std::io::Result<()> {
    let listener = tokio::net::TcpListener::bind("0.0.0.0:3000").await?;
    axum::serve(listener, app(AppState::default()))
        .with_graceful_shutdown(async {
            tokio::signal::ctrl_c().await.ok();
        })
        .await
}
```

## Как работают экстракторы

Каждый аргумент обработчика реализует `FromRequestParts` или `FromRequest`, и axum вызывает их по порядку перед обработчиком. `Path<u64>` разбирает сегмент пути (в axum 0.8 параметры пишутся как `{id}`), `State<AppState>` клонирует состояние, `Json<NewNote>` читает тело и разбирает его через serde. Если извлечение не удалось, клиент получает ответ с ошибкой (400, 415 или 422), а обработчик не вызывается.

Экстрактор, который читает тело запроса (`Json`, `String`, `Bytes`), может быть только последним аргументом: тело читается один раз.

Возвращаемое значение реализует `IntoResponse`: строка, `Json<T>`, кортеж `(StatusCode, ...)`, `Result<T, E>`, где оба типа реализуют `IntoResponse`. Свой тип ошибки с `IntoResponse`, как `ApiError`, позволяет писать `?` в обработчиках и держать перевод ошибок в коды ответа в одном месте.

## Состояние

`with_state` передаёт состояние всем обработчикам; оно должно реализовывать `Clone`, поэтому общие данные лежат за `Arc`. Для данных в памяти подходят `RwLock` и `Mutex` из `std`, если блокировка не удерживается через `.await`. В реальном сервисе в состоянии обычно лежит пул соединений с базой данных (следующий урок), HTTP-клиент и конфигурация.

## Промежуточные слои

Слои `tower-http` добавляются к маршрутизатору:

<!-- editorial: ignore-reason продолжение предыдущего примера, нужен крейт tower-http -->

```rust,ignore
use std::time::Duration;
use tower_http::{timeout::TimeoutLayer, trace::TraceLayer};

let app = app(state)
    .layer(TraceLayer::new_for_http())
    .layer(TimeoutLayer::new(Duration::from_secs(10)));
```

`TraceLayer` пишет каждое обращение в `tracing` (урок о наблюдаемости), `TimeoutLayer` прерывает слишком долгие запросы. Есть также слои для CORS, сжатия ответов, ограничения размера тела и идентификаторов запросов.

## Тест без сети

`Router` реализует `tower::Service`, поэтому запрос можно отправить напрямую:

<!-- editorial: ignore-reason нужны крейты axum, tokio и tower, а также функция app из примера выше -->

```rust,ignore
use axum::body::Body;
use axum::http::Request;
use tower::ServiceExt; // для oneshot

#[tokio::test]
async fn missing_note_returns_404() {
    let response = app(AppState::default())
        .oneshot(Request::get("/notes/7").body(Body::empty()).unwrap())
        .await
        .unwrap();
    assert_eq!(response.status(), StatusCode::NOT_FOUND);
}
```

Тест проходит через маршрутизатор, экстракторы и обработку ошибок так же, как настоящий запрос, но без открытия порта.

## Типичные ошибки

Удерживать `std::sync::MutexGuard` через `.await`. Будущее перестаёт быть `Send`, и axum откажется принимать обработчик с длинной и непонятной ошибкой компиляции. Отпускайте блокировку до `.await` или используйте `tokio::sync::Mutex`.

Возвращать внутренние ошибки клиенту как есть. Текст ошибки базы данных раскрывает устройство системы. Записывайте подробности в лог, а клиенту отдавайте код и общее сообщение.

Делать тяжёлые вычисления прямо в обработчике. Они блокируют поток рантайма и замедляют все остальные запросы; выносите их в `tokio::task::spawn_blocking`.

## Упражнения

1. Добавьте маршрут `DELETE /notes/{id}`, который возвращает 204 или 404.
2. Добавьте параметры запроса `?limit=10&offset=0` для списка заметок через экстрактор `Query`.
3. Напишите тесты для создания заметки с пустым текстом (422) и для успешного создания (201) через `oneshot`.

## Источники

- [Документация крейта axum](https://docs.rs/axum)
- [axum examples](https://github.com/tokio-rs/axum/tree/main/examples)
- [Документация крейта tower-http](https://docs.rs/tower-http)
- [Tokio tutorial](https://tokio.rs/tokio/tutorial)
