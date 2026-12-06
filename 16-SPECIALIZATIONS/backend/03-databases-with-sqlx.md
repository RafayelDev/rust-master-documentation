---
id: databases-with-sqlx
type: lesson
title: "Базы данных с sqlx"
level: intermediate
status: review
prerequisites: [http-with-axum, async-patterns]
edition: 2024
---

# Базы данных с sqlx

`sqlx` — асинхронная библиотека для PostgreSQL, MySQL и SQLite, в которой вы пишете обычный SQL. Это не ORM: запросы остаются запросами, а sqlx берёт на себя пул соединений, привязку параметров, преобразование строк результата в структуры и миграции. Его особенность — макросы `query!` и `query_as!`, которые проверяют SQL и типы столбцов на этапе компиляции по настоящей схеме базы.

## Что вы узнаете

- Создавать пул соединений и выполнять запросы с параметрами.
- Получать строки в структуры через `FromRow` и макросы с проверкой при компиляции.
- Применять миграции и работать с транзакциями.
- Подключать пул к сервису на axum и тестировать код с базой.

## Пул и запросы

```toml
[dependencies]
sqlx = { version = "0.8", features = ["runtime-tokio", "tls-rustls", "postgres", "macros", "migrate", "chrono"] }
tokio = { version = "1", features = ["macros", "rt-multi-thread"] }
chrono = { version = "0.4", features = ["serde"] }
anyhow = "1"
```

<!-- editorial: ignore-reason нужны крейты sqlx, tokio, chrono и anyhow, а также запущенный PostgreSQL -->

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

Параметры передаются через `$1`, `$2` (в PostgreSQL) или `?` (в MySQL и SQLite) и `.bind()`. Значение уходит в базу отдельно от текста запроса, поэтому SQL-инъекция невозможна, даже если в тексте заметки окажется `'; DROP TABLE notes; --`. Никогда не собирайте SQL через `format!` с пользовательскими данными.

`fetch_one` ожидает ровно одну строку, `fetch_optional` — ноль или одну, `fetch_all` возвращает `Vec`, `fetch` — поток строк для больших выборок.

## Проверка при компиляции

<!-- editorial: ignore-reason макрос query_as! при компиляции подключается к базе из DATABASE_URL или читает каталог .sqlx -->

```rust,ignore
let note = sqlx::query_as!(
    Note,
    "SELECT id, text, created_at FROM notes WHERE id = $1",
    id
)
.fetch_optional(&pool)
.await?;
```

Макрос во время компиляции подключается к базе из `DATABASE_URL`, подготавливает запрос и сверяет типы столбцов с полями структуры и типы параметров с аргументами. Опечатка в имени столбца или `i32` вместо `i64` становится ошибкой компиляции, а не ошибкой в рабочей среде.

Чтобы сборка в CI не требовала базы, выполните `cargo sqlx prepare`: сведения о запросах сохранятся в каталог `.sqlx`, который коммитят в репозиторий. При `SQLX_OFFLINE=true` макросы читают их оттуда.

## Миграции и транзакции

Миграции — SQL-файлы в `migrations/` с номером версии в имени. `sqlx migrate add create_notes` создаёт файл, `sqlx migrate run` (из `sqlx-cli`) или `sqlx::migrate!()` в коде применяет новые. Применённые миграции записываются в таблицу `_sqlx_migrations`; изменять уже применённый файл нельзя, вместо этого добавляют новую миграцию.

<!-- editorial: ignore-reason нужен крейт sqlx и база данных с таблицей accounts -->

```rust,ignore
let mut tx = pool.begin().await?;
sqlx::query("UPDATE accounts SET balance = balance - $1 WHERE id = $2")
    .bind(amount).bind(from).execute(&mut *tx).await?;
sqlx::query("UPDATE accounts SET balance = balance + $1 WHERE id = $2")
    .bind(amount).bind(to).execute(&mut *tx).await?;
tx.commit().await?;
```

Если функция вернётся из-за `?` до `commit`, `tx` будет удалена, и транзакция откатится автоматически. Это RAII из главы о владении в действии: забыть откат невозможно.

## С axum и в тестах

`PgPool` внутри уже содержит `Arc`, его дёшево клонировать, и он кладётся прямо в состояние axum: `Router::new()...with_state(pool)`, а обработчик получает `State(pool): State<PgPool>`.

Для тестов sqlx даёт атрибут `#[sqlx::test]`: он создаёт отдельную временную базу на каждый тест, применяет миграции и передаёт пул аргументом. Тесты не мешают друг другу и не оставляют мусора. Для SQLite можно использовать базу в памяти (`sqlite::memory:`).

## Типичные ошибки

Собирать запрос через `format!` с данными пользователя. Это SQL-инъекция; используйте `.bind()`.

Создавать новое соединение на каждый запрос вместо пула. Установка соединения с PostgreSQL занимает миллисекунды и нагружает сервер.

Держать транзакцию открытой во время сетевого запроса к другому сервису. Блокировки строк держатся всё это время, и под нагрузкой запросы начинают ждать друг друга.

## Упражнения

1. Замените хранение заметок в памяти из урока про axum на PostgreSQL или SQLite через sqlx.
2. Перепишите запросы на `query_as!` и выполните `cargo sqlx prepare`. Проверьте сборку с `SQLX_OFFLINE=true`.
3. Напишите тест с `#[sqlx::test]`, который проверяет, что перевод денег между счетами откатывается при недостатке средств.

## Источники

- [Документация крейта sqlx](https://docs.rs/sqlx)
- [sqlx: README и примеры](https://github.com/launchbadge/sqlx)
- [sqlx-cli](https://github.com/launchbadge/sqlx/tree/main/sqlx-cli)
- [OWASP: SQL Injection Prevention Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/SQL_Injection_Prevention_Cheat_Sheet.html)
