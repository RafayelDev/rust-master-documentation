---
id: os-interfaces
type: lesson
title: "Сигналы, переменные окружения и платформенный код"
level: advanced
status: review
prerequisites: [files-and-processes, cross-compilation, atomics-and-memory-ordering]
edition: 2024
---

# Сигналы, переменные окружения и платформенный код

Системная программа общается с ОС не только через файлы. Она получает сигналы (Ctrl+C, `SIGTERM` от systemd или Kubernetes), читает переменные окружения, возвращает код завершения и иногда использует возможности, которые есть только на одной платформе. Этот урок разбирает эти интерфейсы и показывает, как писать код, который корректно ведёт себя на Linux, macOS и Windows.

## Что вы узнаете

- Корректно завершать программу по Ctrl+C и `SIGTERM`.
- Читать переменные окружения и понимать, почему их изменение стало `unsafe`.
- Возвращать коды завершения через `ExitCode`.
- Использовать платформенные расширения из `std::os` под `#[cfg]`.

## Переменные окружения и код завершения

```rust
use std::env;
use std::process::ExitCode;

fn main() -> ExitCode {
    // var возвращает Err, если переменной нет или она не в UTF-8.
    let level = env::var("APP_LOG").unwrap_or_else(|_| "info".to_string());
    println!("уровень журнала: {level}");

    // var_os не требует UTF-8: подходит для путей.
    match env::var_os("APP_DATA_DIR") {
        Some(dir) => println!("каталог данных: {}", dir.to_string_lossy()),
        None => println!("каталог данных не задан"),
    }

    // SAFETY: программа ещё однопоточна, и никто не читает окружение одновременно.
    unsafe { env::set_var("APP_MODE", "test") };
    println!("APP_MODE={}", env::var("APP_MODE").unwrap());

    if level == "trace" { ExitCode::from(2) } else { ExitCode::SUCCESS }
}
```

```output
уровень журнала: info
каталог данных не задан
APP_MODE=test
```

С редакции 2024 `env::set_var` и `env::remove_var` — небезопасные функции. Причина в C-библиотеке: на большинстве Unix-систем чтение окружения через `getenv` из другого потока (а его вызывают и сторонние C-библиотеки, например при разрешении DNS-имён) одновременно с изменением — гонка данных. Безопасно менять окружение только до запуска потоков; для дочерних процессов используйте `Command::env`, который не трогает окружение текущего процесса.

`ExitCode` в возвращаемом типе `main` задаёт код завершения без вызова `std::process::exit`. Это важно: `exit` завершает процесс сразу и не вызывает деструкторы, поэтому буферы `BufWriter` и временные файлы останутся неубранными.

## Ctrl+C и SIGTERM

Стандартная библиотека не даёт API для сигналов. Обычные варианты: крейт `ctrlc` для простого случая, `signal-hook` для Unix-сигналов, `tokio::signal` в асинхронной программе. Общий приём: обработчик сигнала только поднимает флаг, а основной цикл его проверяет и завершается штатно.

<!-- editorial: ignore-reason нужны крейты ctrlc и anyhow, а функции обработки находятся в коде приложения -->

```rust,ignore
use std::sync::Arc;
use std::sync::atomic::{AtomicBool, Ordering};

fn main() -> anyhow::Result<()> {
    let stop = Arc::new(AtomicBool::new(false));
    let flag = Arc::clone(&stop);
    ctrlc::set_handler(move || flag.store(true, Ordering::Relaxed))?;

    while !stop.load(Ordering::Relaxed) {
        process_next_batch()?;
    }
    flush_and_close()?;
    eprintln!("остановлено по сигналу");
    Ok(())
}
```

Обработчик сигнала выполняется в особом контексте: в нём нельзя выделять память, брать блокировки и вызывать большинство функций. Поэтому `ctrlc` и `signal-hook` запускают ваше замыкание в отдельном потоке, а внутри лучше ограничиться атомарным флагом или отправкой в канал.

В асинхронном сервере то же выглядит так: `tokio::select!` ждёт либо `tokio::signal::ctrl_c()`, либо завершения сервера, а axum принимает будущее остановки через `with_graceful_shutdown`. Kubernetes отправляет `SIGTERM` и ждёт 30 секунд по умолчанию, затем отправляет `SIGKILL`; за это время сервер должен перестать принимать новые соединения и завершить текущие запросы.

## Платформенный код

```rust
use std::fs::File;
use std::io;

#[cfg(unix)]
fn make_private(file: &File) -> io::Result<()> {
    use std::os::unix::fs::PermissionsExt;
    let mut perms = file.metadata()?.permissions();
    perms.set_mode(0o600); // чтение и запись только владельцу
    file.set_permissions(perms)
}

#[cfg(windows)]
fn make_private(_file: &File) -> io::Result<()> {
    // В Windows права задаются списками доступа (ACL); файлы в профиле
    // пользователя по умолчанию недоступны другим обычным пользователям.
    Ok(())
}

fn main() -> io::Result<()> {
    let path = std::env::temp_dir().join(format!("rmd-secret-{}", std::process::id()));
    let file = File::create(&path)?;
    make_private(&file)?;
    drop(file);
    std::fs::remove_file(&path)?;
    println!("готово");
    Ok(())
}
```

```output
готово
```

Модули `std::os::unix`, `std::os::linux`, `std::os::windows` содержат трейты-расширения: `PermissionsExt::set_mode`, `MetadataExt::uid`, `OsStrExt::as_bytes` на Unix, `OsStrExt::encode_wide` на Windows и другие. Они доступны только под соответствующим `#[cfg]`, поэтому платформенный код собирают в отдельные функции или модули с общим интерфейсом, как `make_private` выше. Для более широкого доступа к системным вызовам есть крейты `rustix` и `nix` для Unix и `windows` или `windows-sys` для Windows.

## Типичные ошибки

Вызывать `std::process::exit` в середине программы. Деструкторы не выполнятся, и буферизованные данные пропадут. Возвращайте `ExitCode` или `Result` из `main`.

Менять переменные окружения после запуска потоков, чтобы «передать настройку» в библиотеку. Передавайте конфигурацию явно, а дочерним процессам — через `Command::env`.

Обрабатывать Ctrl+C, но не `SIGTERM`. В контейнерах и под systemd программу останавливают именно `SIGTERM`, и без обработки она будет убита посреди записи.

## Упражнения

1. Напишите программу, которая обрабатывает строки из stdin, а по Ctrl+C дописывает итог и завершается с кодом 130.
2. Выведите права доступа файла в виде `rw-r--r--` на Unix и признак «только чтение» на Windows, используя `#[cfg]`.
3. Запустите дочерний процесс с изменённой переменной `PATH` через `Command::env`, не меняя окружение текущего процесса.

## Источники

- [std::env](https://doc.rust-lang.org/std/env/index.html)
- [std::env::set_var](https://doc.rust-lang.org/std/env/fn.set_var.html)
- [std::process::ExitCode](https://doc.rust-lang.org/std/process/struct.ExitCode.html)
- [std::os](https://doc.rust-lang.org/std/os/index.html)
- [Rust Edition Guide: Unsafe functions in std::env](https://doc.rust-lang.org/edition-guide/rust-2024/newly-unsafe-functions.html)
- [Документация крейта signal-hook](https://docs.rs/signal-hook)
