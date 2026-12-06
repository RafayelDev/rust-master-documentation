---
id: http-with-axum
type: lesson
title: "An HTTP service with axum"
level: intermediate
status: review
prerequisites: [tokio, serde, application-errors-and-config]
edition: 2024
source_hash: "9ad9109f172f"
---

# An HTTP service with axum

axum is a web framework from the Tokio team. It's built on `hyper` (HTTP) and `tower` (middleware), and its handlers are ordinary async functions whose arguments describe what to take from the request. There are no macros for routes: the router is built with method calls, and mistakes in handler types are visible at compile time. This lesson builds a small notes service with state, JSON, error handling and a test.

## What you will learn

- Build a router and start the server.
- Extract request data: the path, query parameters, JSON, shared state.
- Turn errors into HTTP responses through `IntoResponse`.
- Add middleware layers and test handlers without a network.

## A notes service

```toml
[dependencies]
axum = "0.8"
tokio = { version = "1", features = ["macros", "rt-multi-thread", "net", "signal"] }
serde = { version = "1", features = ["derive"] }
serde_json = "1"
tower-http = { version = "0.6", features = ["trace", "timeout"] }
```

<!-- editorial: ignore-reason needs the axum, tokio, serde and serde_json crates; the example is written for axum 0.8 -->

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

## How extractors work

Each handler argument implements `FromRequestParts` or `FromRequest`, and axum calls them in order before the handler. `Path<u64>` parses a path segment (in axum 0.8 parameters are written as `{id}`), `State<AppState>` clones the state, `Json<NewNote>` reads the body and parses it with serde. If extraction fails, the client gets an error response (400, 415 or 422), and the handler isn't called.

An extractor that reads the request body (`Json`, `String`, `Bytes`) can only be the last argument: the body is read once.

The return value implements `IntoResponse`: a string, `Json<T>`, a `(StatusCode, ...)` tuple, a `Result<T, E>` where both types implement `IntoResponse`. Your own error type with `IntoResponse`, like `ApiError`, lets you use `?` in handlers and keep the mapping of errors to response codes in one place.

## State

`with_state` passes the state to all handlers; it must implement `Clone`, so shared data sits behind an `Arc`. For in-memory data, `RwLock` and `Mutex` from `std` are fine as long as the lock isn't held across an `.await`. In a real service the state usually holds a database connection pool (the next lesson), an HTTP client and the configuration.

## Middleware layers

`tower-http` layers are added to the router:

<!-- editorial: ignore-reason continues the previous example and needs the tower-http crate -->

```rust,ignore
use std::time::Duration;
use tower_http::{timeout::TimeoutLayer, trace::TraceLayer};

let app = app(state)
    .layer(TraceLayer::new_for_http())
    .layer(TimeoutLayer::new(Duration::from_secs(10)));
```

`TraceLayer` records each request in `tracing` (the observability lesson), and `TimeoutLayer` aborts requests that take too long. There are also layers for CORS, response compression, body size limits and request IDs.

## A test without a network

`Router` implements `tower::Service`, so a request can be sent directly:

<!-- editorial: ignore-reason needs the axum, tokio and tower crates, plus the app function from the example above -->

```rust,ignore
use axum::body::Body;
use axum::http::Request;
use tower::ServiceExt; // for oneshot

#[tokio::test]
async fn missing_note_returns_404() {
    let response = app(AppState::default())
        .oneshot(Request::get("/notes/7").body(Body::empty()).unwrap())
        .await
        .unwrap();
    assert_eq!(response.status(), StatusCode::NOT_FOUND);
}
```

The test goes through the router, the extractors and error handling just like a real request, but without opening a port.

## Common mistakes

Holding a `std::sync::MutexGuard` across an `.await`. The future stops being `Send`, and axum refuses the handler with a long and confusing compile error. Release the lock before the `.await` or use `tokio::sync::Mutex`.

Returning internal errors to the client as is. A database error message reveals how the system is built. Write the details to the log, and give the client a code and a general message.

Doing heavy computation right in the handler. It blocks a runtime thread and slows down all other requests; move it into `tokio::task::spawn_blocking`.

## Exercises

1. Add a `DELETE /notes/{id}` route that returns 204 or 404.
2. Add `?limit=10&offset=0` query parameters to the notes list with the `Query` extractor.
3. Write tests for creating a note with empty text (422) and for a successful creation (201) using `oneshot`.

## Sources

- [axum crate documentation](https://docs.rs/axum)
- [axum examples](https://github.com/tokio-rs/axum/tree/main/examples)
- [tower-http crate documentation](https://docs.rs/tower-http)
- [Tokio tutorial](https://tokio.rs/tokio/tutorial)
