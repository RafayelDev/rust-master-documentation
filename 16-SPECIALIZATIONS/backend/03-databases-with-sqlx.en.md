---
id: databases-with-sqlx
type: lesson
title: "Databases with sqlx"
level: intermediate
status: review
prerequisites: [http-with-axum, async-patterns]
edition: 2024
source_hash: "d2b70b0340c7"
---

# Databases with sqlx

`sqlx` is an async library for PostgreSQL, MySQL and SQLite in which you write plain SQL. It's not an ORM: queries stay queries, while sqlx takes care of the connection pool, parameter binding, converting result rows into structs, and migrations. Its distinctive feature is the `query!` and `query_as!` macros, which check SQL and column types at compile time against the real database schema.

## What you will learn

- Create a connection pool and run queries with parameters.
- Get rows into structs with `FromRow` and the compile-time-checked macros.
- Apply migrations and work with transactions.
- Connect the pool to an axum service and test code that uses a database.

## The pool and queries

```toml
[dependencies]
sqlx = { version = "0.8", features = ["runtime-tokio", "tls-rustls", "postgres", "macros", "migrate", "chrono"] }
tokio = { version = "1", features = ["macros", "rt-multi-thread"] }
chrono = { version = "0.4", features = ["serde"] }
anyhow = "1"
```

<!-- editorial: ignore-reason needs the sqlx, tokio, chrono and anyhow crates, plus a running PostgreSQL -->

```rust,ignore
use sqlx::postgres::PgPoolOptions;
use sqlx::{FromRow, PgPool};

#[derive(Debug, FromRow)]
struct Note {
    id: i64,
    text: String,
    created_at: chrono::DateTime<chrono::Utc>,
}

async fn create_note(pool: &PgPool, text: &str) -> sqlx::Result<Note> {
    sqlx::query_as::<_, Note>(
        "INSERT INTO notes (text) VALUES ($1) RETURNING id, text, created_at",
    )
    .bind(text)
    .fetch_one(pool)
    .await
}

async fn find_note(pool: &PgPool, id: i64) -> sqlx::Result<Option<Note>> {
    sqlx::query_as::<_, Note>("SELECT id, text, created_at FROM notes WHERE id = $1")
        .bind(id)
        .fetch_optional(pool)
        .await
}

#[tokio::main]
async fn main() -> anyhow::Result<()> {
    let url = std::env::var("DATABASE_URL")?;
    let pool = PgPoolOptions::new().max_connections(10).connect(&url).await?;
    sqlx::migrate!("./migrations").run(&pool).await?;

    let note = create_note(&pool, "купить хлеб").await?;
    println!("{:?}", find_note(&pool, note.id).await?);
    Ok(())
}
```

Parameters are passed with `$1`, `$2` (in PostgreSQL) or `?` (in MySQL and SQLite) and `.bind()`. The value goes to the database separately from the query text, so SQL injection is impossible even if the note text contains `'; DROP TABLE notes; --`. Never build SQL with `format!` and user data.

`fetch_one` expects exactly one row, `fetch_optional` zero or one, `fetch_all` returns a `Vec`, and `fetch` a stream of rows for large result sets.

## Compile-time checking

<!-- editorial: ignore-reason at compile time the query_as! macro connects to the database from DATABASE_URL or reads the .sqlx directory -->

```rust,ignore
let note = sqlx::query_as!(
    Note,
    "SELECT id, text, created_at FROM notes WHERE id = $1",
    id
)
.fetch_optional(&pool)
.await?;
```

At compile time the macro connects to the database from `DATABASE_URL`, prepares the query, and checks column types against the struct fields and parameter types against the arguments. A typo in a column name or `i32` instead of `i64` becomes a compile error rather than an error in production.

So that the CI build doesn't need a database, run `cargo sqlx prepare`: the query metadata is saved to a `.sqlx` directory committed to the repository. With `SQLX_OFFLINE=true`, the macros read it from there.

## Migrations and transactions

Migrations are SQL files in `migrations/` with a version number in the name. `sqlx migrate add create_notes` creates a file, and `sqlx migrate run` (from `sqlx-cli`) or `sqlx::migrate!()` in code applies the new ones. Applied migrations are recorded in the `_sqlx_migrations` table; an already applied file must not be changed, and a new migration is added instead.

<!-- editorial: ignore-reason needs the sqlx crate and a database with an accounts table -->

```rust,ignore
let mut tx = pool.begin().await?;
sqlx::query("UPDATE accounts SET balance = balance - $1 WHERE id = $2")
    .bind(amount).bind(from).execute(&mut *tx).await?;
sqlx::query("UPDATE accounts SET balance = balance + $1 WHERE id = $2")
    .bind(amount).bind(to).execute(&mut *tx).await?;
tx.commit().await?;
```

If the function returns via `?` before `commit`, `tx` is dropped and the transaction rolls back automatically. That's RAII from the ownership chapter in action: you can't forget the rollback.

## With axum and in tests

`PgPool` already contains an `Arc` inside, it's cheap to clone, and it goes straight into axum's state: `Router::new()...with_state(pool)`, and the handler receives `State(pool): State<PgPool>`.

For tests, sqlx provides the `#[sqlx::test]` attribute: it creates a separate temporary database for each test, applies migrations, and passes the pool as an argument. Tests don't interfere with each other and leave no garbage behind. For SQLite you can use an in-memory database (`sqlite::memory:`).

## Common mistakes

Building a query with `format!` and user data. That's SQL injection; use `.bind()`.

Creating a new connection for every query instead of a pool. Establishing a PostgreSQL connection takes milliseconds and loads the server.

Keeping a transaction open during a network request to another service. Row locks are held all that time, and under load queries start waiting for each other.

## Exercises

1. Replace the in-memory notes storage from the axum lesson with PostgreSQL or SQLite via sqlx.
2. Rewrite the queries with `query_as!` and run `cargo sqlx prepare`. Check the build with `SQLX_OFFLINE=true`.
3. Write a test with `#[sqlx::test]` that checks that a money transfer between accounts rolls back when funds are insufficient.

## Sources

- [sqlx crate documentation](https://docs.rs/sqlx)
- [sqlx: README and examples](https://github.com/launchbadge/sqlx)
- [sqlx-cli](https://github.com/launchbadge/sqlx/tree/main/sqlx-cli)
- [OWASP: SQL Injection Prevention Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/SQL_Injection_Prevention_Cheat_Sheet.html)
