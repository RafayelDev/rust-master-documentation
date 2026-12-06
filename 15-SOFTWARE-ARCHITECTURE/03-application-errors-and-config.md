---
id: application-errors-and-config
type: lesson
title: "Ошибки и конфигурация приложения"
level: intermediate
status: review
prerequisites: [error-design, thiserror-and-anyhow, project-structure]
edition: 2024
---

# Ошибки и конфигурация приложения

Две задачи, которые есть в любом приложении и которые легко сделать плохо: что показать, когда что-то пошло не так, и откуда взять настройки. Обе решаются на границах программы. Ошибки накапливают контекст по пути наверх и превращаются в понятное сообщение в `main`. Конфигурация собирается из нескольких источников при старте и проверяется целиком до того, как программа начнёт работу.

## Что вы узнаете

- Разделять ошибки, которые обрабатывает код, и ошибки, которые показывают человеку.
- Добавлять контекст к ошибке, не теряя причину.
- Загружать конфигурацию из файла, переменных окружения и аргументов с понятным приоритетом.
- Проверять конфигурацию при старте и превращать её в типы, где неправильные значения невозможны.

## Два вида ошибок

Ошибку, на которую код реагирует по-разному (повторить запрос, вернуть 404, спросить пароль ещё раз), описывают перечислением с вариантами: `thiserror` в библиотечных крейтах и в доменной логике. Ошибку, которую нужно только показать или записать в лог, удобно передавать как `anyhow::Error` с цепочкой контекста. В типичном приложении первые живут внутри модулей, а вторые появляются на границе: в `main`, обработчике HTTP-запроса или задаче.

## Конфигурация как тип

Загруженные строки сразу превращают в проверенную структуру. Дальше код получает `Config`, а не `HashMap<String, String>`, и не проверяет значения повторно.

```rust
use std::collections::HashMap;
use std::fmt;
use std::time::Duration;

#[derive(Debug)]
struct Config {
    port: u16,
    database_url: String,
    request_timeout: Duration,
}

#[derive(Debug)]
enum ConfigError {
    Missing(&'static str),
    Invalid { key: &'static str, value: String, reason: String },
}

impl fmt::Display for ConfigError {
    fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        match self {
            ConfigError::Missing(key) => write!(f, "не задан параметр {key}"),
            ConfigError::Invalid { key, value, reason } => {
                write!(f, "параметр {key}={value:?}: {reason}")
            }
        }
    }
}

impl std::error::Error for ConfigError {}

/// Собирает конфигурацию из слоёв: значения из более поздних слоёв перекрывают ранние.
fn load(layers: &[HashMap<&str, &str>]) -> Result<Config, Vec<ConfigError>> {
    let mut merged: HashMap<&str, &str> = HashMap::new();
    for layer in layers {
        merged.extend(layer.iter().map(|(k, v)| (*k, *v)));
    }

    let mut errors = Vec::new();
    let port = match merged.get("PORT").map(|v| v.parse::<u16>()) {
        Some(Ok(p)) if p != 0 => p,
        Some(_) => {
            let value = merged["PORT"].to_string();
            errors.push(ConfigError::Invalid { key: "PORT", value, reason: "нужно число 1–65535".into() });
            0
        }
        None => 8080,
    };
    let database_url = match merged.get("DATABASE_URL") {
        Some(v) => v.to_string(),
        None => {
            errors.push(ConfigError::Missing("DATABASE_URL"));
            String::new()
        }
    };
    let timeout_secs = merged.get("TIMEOUT_SECS").map_or(Ok(30), |v| v.parse::<u64>());
    let request_timeout = match timeout_secs {
        Ok(s) => Duration::from_secs(s),
        Err(e) => {
            let value = merged["TIMEOUT_SECS"].to_string();
            errors.push(ConfigError::Invalid { key: "TIMEOUT_SECS", value, reason: e.to_string() });
            Duration::ZERO
        }
    };

    if errors.is_empty() {
        Ok(Config { port, database_url, request_timeout })
    } else {
        Err(errors)
    }
}

let file = HashMap::from([("PORT", "8000"), ("DATABASE_URL", "postgres://localhost/app")]);
let env = HashMap::from([("PORT", "9000")]);
println!("{:?}", load(&[file, env]).unwrap());

let broken = HashMap::from([("PORT", "99999"), ("TIMEOUT_SECS", "полминуты")]);
for e in load(&[broken]).unwrap_err() {
    println!("ошибка конфигурации: {e}");
}
```

```output
Config { port: 9000, database_url: "postgres://localhost/app", request_timeout: 30s }
ошибка конфигурации: параметр PORT="99999": нужно число 1–65535
ошибка конфигурации: не задан параметр DATABASE_URL
ошибка конфигурации: параметр TIMEOUT_SECS="полминуты": invalid digit found in string
```

Что важно в этом примере:

- Слои применяются по порядку: значения по умолчанию, файл, переменные окружения, аргументы командной строки. Переменная `PORT=9000` перекрыла значение из файла.
- Проверка собирает все ошибки сразу, а не останавливается на первой. Человек, который настраивает сервис, исправит три параметра за один раз, а не за три перезапуска.
- После проверки `Config` содержит `u16` и `Duration`, а не строки. Код, который его использует, не может получить порт `"abc"`.

В реальном проекте слои читают крейты `figment` или `config`, а `serde` превращает их в структуру. `clap` с атрибутом `env` объединяет аргументы и переменные окружения. Принцип тот же: загрузить, проверить, превратить в типы — один раз при старте.

## Ошибки на границе

В `main` приложения ошибка превращается в сообщение и код возврата:

<!-- editorial: ignore-reason нужен крейт anyhow и модули приложения, которых нет в отдельном блоке -->

```rust,ignore
fn main() -> anyhow::Result<()> {
    let config = config::load().context("не удалось загрузить конфигурацию")?;
    let db = Database::connect(&config.database_url)
        .with_context(|| format!("подключение к {}", config.database_url))?;
    server::run(config, db)
}
```

Если `main` возвращает `Err`, Rust печатает ошибку через `Debug`, и у `anyhow::Error` это вся цепочка: сообщение, затем «Caused by:» с причинами. Каждый `context` добавляет то, что знает его уровень: какой файл, какой адрес, какая операция. Нижний уровень сообщает «connection refused», а пользователь видит, к чему именно не удалось подключиться.

Для HTTP-сервиса граница — обработчик запроса: доменная ошибка превращается в код ответа (`NotFound` в 404, `Validation` в 422), а неожиданная записывается в лог с полной цепочкой и возвращает 500 без внутренних подробностей.

## Секреты

Пароли и токены не должны попадать в логи вместе с конфигурацией. Не выводите `Config` через `{:?}` целиком, если в нём есть секреты, или оберните их в тип с собственной реализацией `Debug`, которая печатает `"***"`. Крейт `secrecy` делает это готовым типом `SecretString`.

## Типичные ошибки

Читать переменные окружения через `std::env::var` в глубине кода. Конфигурация расползается по программе, её невозможно проверить при старте и трудно подменить в тестах.

`unwrap()` при разборе конфигурации. Сервис падает с сообщением `called Result::unwrap() on an Err value: ParseIntError`, и непонятно, какой параметр виноват.

Терять причину ошибки: `map_err(|_| MyError::Io)`. Сохраняйте исходную ошибку в варианте или через `#[source]`.

## Упражнения

1. Добавьте в пример параметр `LOG_LEVEL` с допустимыми значениями `error`, `warn`, `info`, `debug` и превратите его в перечисление.
2. Сделайте тип `Secret(String)`, у которого `Debug` печатает `Secret(***)`, и используйте его для пароля базы данных.
3. Найдите в своём приложении место, где ошибка теряет контекст, и добавьте `context` с информацией, которой не хватало при отладке.

## Источники

- [The Rust Programming Language, 9. Error Handling](https://doc.rust-lang.org/book/ch09-00-error-handling.html)
- [The Rust Programming Language, 12.5. Working with Environment Variables](https://doc.rust-lang.org/book/ch12-05-working-with-environment-variables.html)
- [std::process::Termination](https://doc.rust-lang.org/std/process/trait.Termination.html)
- [Документация крейта anyhow](https://docs.rs/anyhow)
- [The Twelve-Factor App: Config](https://12factor.net/config)
