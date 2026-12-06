---
id: observability-with-tracing
type: lesson
title: "Logging and tracing with tracing"
level: intermediate
status: review
prerequisites: [http-with-axum, async-basics]
edition: 2024
source_hash: "8c5e704dd93c"
---

# Logging and tracing with tracing

In an async server, log lines from a hundred concurrent requests get mixed together, and a "database write error" message without context is useless: which request, which user, which step? `tracing` solves this with the concept of a span: an interval of work with fields (request ID, user) inside which events happen. Each event automatically carries the fields of all enclosing spans, and their durations form a trace that shows where the time went.

## What you will learn

- Write events with fields using the `info!`, `warn!` and `error!` macros.
- Create spans manually and with `#[instrument]`.
- Configure output with `tracing-subscriber`: format, levels, JSON.
- Understand how traces are exported to OpenTelemetry.

## Events and spans

```toml
[dependencies]
tracing = "0.1"
tracing-subscriber = { version = "0.3", features = ["env-filter", "json"] }
```

<!-- editorial: ignore-reason needs the tracing and tracing-subscriber crates -->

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

`#[instrument]` creates a span named after the function with its arguments as fields. `skip(order)` excludes an argument (it's large or contains personal data), and `fields(order_id = order.id)` adds only the needed field. The card token should be excluded too: secrets ending up in logs is a common leak. That's what `skip_all` and an explicit field list are for.

Fields are written as `key = value`; `%` before a value formats it with `Display`, `?` with `Debug`: `info!(user = %user.name, req = ?headers, "вход")`. Structured fields, unlike text inside the message, can be filtered and aggregated in a log collection system.

## Levels and filters

`EnvFilter` reads the `RUST_LOG` variable. The syntax: a `level` for everything, or comma-separated `target=level`, where the target is a module path. `RUST_LOG=warn,my_service::payments=debug` shows everything from `warn` up, and from `debug` up for the payments module. Filtering happens before formatting, so disabled `debug!` calls cost almost nothing.

| Level | What it's for |
|---|---|
| `error` | An operation failed, a person needs to react |
| `warn` | Something unusual, but work continues |
| `info` | Key events: startup, request completion, payment |
| `debug` | Details for debugging |
| `trace` | Very detailed: every protocol message |

## Output format

For development, the default human-readable format or `.pretty()` works well. In production, logs are usually collected by systems like Loki, Elasticsearch or a cloud service, and JSON suits them: `tracing_subscriber::fmt().json().init()`. Each line is an object with the time, level, message, the event's fields and the fields of the current spans.

## Spans in async code

A span is tied to a future, not to a thread. `#[instrument]` on an `async fn` does this automatically. For a closure in `tokio::spawn`, use `.instrument(span)` from `tracing::Instrument`: otherwise the task loses the request context.

<!-- editorial: ignore-reason needs the tracing and tokio crates, and the run_job function lives in the application code -->

```rust,ignore
use tracing::Instrument;

let span = tracing::info_span!("sync_job", job_id = %job.id);
tokio::spawn(async move { run_job(job).await }.instrument(span));
```

Don't use `span.enter()` with the guard held across an `.await`: when tasks switch on the same thread, the span ends up "entered" in the wrong task.

## OpenTelemetry and metrics

The `tracing-opentelemetry` layer turns spans into OpenTelemetry traces and sends them to Jaeger, Tempo or a cloud service. Then a request that passed through several services is visible as one chain with the duration of each step. In axum, the `TraceLayer` from `tower-http` creates a span for every HTTP request, and all events from the handler land inside it.

## Common mistakes

Putting data into the message text: `info!("пользователь {} оплатил {}", id, sum)`. Such values can't be filtered; write them as fields.

Logging every iteration of a hot loop at `info`. The log becomes unreadable, and writing slows down the service. Log a summary or use `debug`/`trace`.

Logging passwords, tokens and personal data. Use `skip` in `#[instrument]` and check that the `Debug` of structs with secrets hides them.

## Exercises

1. Connect `tracing-subscriber` to the service from the axum lesson, add `TraceLayer`, and see which fields are written for each request.
2. Add `#[instrument]` to the handlers and database access functions, excluding request bodies. Make sure events from the database show up inside the request span.
3. Switch the output to JSON and set `RUST_LOG` so the database module logs at `debug` and everything else at `info`.

## Sources

- [tracing crate documentation](https://docs.rs/tracing)
- [tracing-subscriber crate documentation](https://docs.rs/tracing-subscriber)
- [tracing_subscriber::EnvFilter](https://docs.rs/tracing-subscriber/latest/tracing_subscriber/filter/struct.EnvFilter.html)
- [OpenTelemetry Rust](https://opentelemetry.io/docs/languages/rust/)
