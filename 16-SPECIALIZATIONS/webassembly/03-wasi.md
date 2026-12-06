---
id: wasi
type: lesson
title: "WASI и Wasm вне браузера"
level: advanced
status: review
prerequisites: [wasm-basics, files-and-processes, plugin-architecture]
edition: 2024
---

# WASI и Wasm вне браузера

WASI (WebAssembly System Interface) — стандартный набор системных функций для Wasm: файлы, часы, случайные числа, переменные окружения, стандартный ввод и вывод. С ним обычная консольная программа на Rust собирается в `.wasm` и запускается в Wasmtime на любой ОС и процессоре. Среда выдаёт модулю только те права, которые вы разрешили явно. На этом построены плагины, функции в облаке и изолированное выполнение чужого кода.

## Что вы узнаете

- Собирать консольную программу для WASI и запускать её в Wasmtime.
- Понимать модель прав доступа WASI.
- Описывать интерфейс компонента на WIT.
- Встраивать Wasm-модули в собственную программу.

## Обычная программа, другая цель

Для WASI не нужен особый код: `std` работает. Утилита, которая читает стандартный ввод и пишет в стандартный вывод, переносится без изменений. Удобно отделить логику от источника данных, тогда её можно проверить и на компьютере:

```rust
use std::io::{self, BufRead, Write};

/// Ядро утилиты: читает строки, печатает совпадения, возвращает их число.
fn filter(input: impl BufRead, mut out: impl Write, needle: &str) -> io::Result<usize> {
    let mut found = 0;
    for line in input.lines() {
        let line = line?;
        if line.contains(needle) {
            writeln!(out, "{line}")?;
            found += 1;
        }
    }
    Ok(found)
}

fn main() -> io::Result<()> {
    // В настоящей утилите: filter(io::stdin().lock(), io::stdout().lock(), &needle)
    let log = "INFO старт\nERROR диск полон\nINFO запрос\nERROR таймаут\n";
    let n = filter(io::Cursor::new(log), io::stdout().lock(), "ERROR")?;
    println!("найдено: {n}");
    Ok(())
}
```

```output
ERROR диск полон
ERROR таймаут
найдено: 2
```

Сборка и запуск:

```text
rustup target add wasm32-wasip1
cargo build --release --target wasm32-wasip1
wasmtime run target/wasm32-wasip1/release/logfilter.wasm ERROR < app.log
```

Цель `wasm32-wasip1` раньше называлась `wasm32-wasi`. Старое имя удалено в Rust 1.84, и в старых статьях вы встретите именно его.

## Права выдаются явно

Модуль WASI не видит файловую систему хоста, пока вы не откроете ему каталог:

```text
wasmtime run --dir=./data logfilter.wasm
wasmtime run --dir=./data::/input logfilter.wasm
```

Первая команда даёт доступ к `./data` под тем же именем, вторая монтирует его внутри модуля как `/input`. Попытка открыть `/etc/passwd` вернёт ошибку `std::io::Error`, а не содержимое файла. Сеть, переменные окружения и аргументы тоже передаются только явно (`--env`, флаги после имени модуля). Это модель возможностей (capability-based security): у кода нет прав по умолчанию, их выдают поштучно.

## Компонентная модель и WIT

WASI 0.2 (цель `wasm32-wasip2`) построен на компонентной модели. Компонент описывает свой интерфейс на языке WIT, с настоящими типами: строки, списки, записи, варианты, `result`. Числа и адреса в линейной памяти, как в уроке об основах, больше не нужны. Компонент на Rust может вызываться из хоста на Python, Go или JavaScript, если те поддерживают компонентную модель.

```text
// wit/words.wit
package example:text;

interface words {
    count: func(text: string) -> u32;
}

world counter {
    export words;
}
```

<!-- editorial: ignore-reason нужен крейт wit-bindgen и файл wit/words.wit; собирается для цели wasm32-wasip2 -->

```rust,ignore
wit_bindgen::generate!({ world: "counter", path: "wit" });

struct Component;

impl exports::example::text::words::Guest for Component {
    fn count(text: String) -> u32 {
        text.split_whitespace().count() as u32
    }
}

export!(Component);
```

Макрос `generate!` читает WIT-файл и создаёт трейт `Guest` с сигнатурами на Rust: `string` стал `String`, `u32` остался `u32`. Сборка: `cargo build --target wasm32-wasip2`.

## Wasm внутри вашей программы

Крейт `wasmtime` позволяет запускать модули и компоненты из Rust-программы. Так делают системы плагинов: пользователь пишет плагин на любом языке, компилирует в Wasm, а хост загружает его в песочницу с ограниченной памятью и временем выполнения. Сбой в плагине не роняет хост, а доступ к файлам и сети плагин получает только через функции, которые хост ему передал. Это вариант архитектуры из урока о плагинах, в котором граница проведена на уровне машинного кода, а не трейтов.

<!-- editorial: ignore-reason нужен крейт wasmtime и файл counter.wasm, собранный из примера выше для wasm32-wasip2 -->

```rust,ignore
use wasmtime::component::{Component, Linker};
use wasmtime::{Engine, Store};

wasmtime::component::bindgen!({ world: "counter", path: "wit" });

fn main() -> wasmtime::Result<()> {
    let engine = Engine::default();
    let component = Component::from_file(&engine, "counter.wasm")?;
    let linker = Linker::new(&engine);
    let mut store = Store::new(&engine, ());
    let counter = Counter::instantiate(&mut store, &component, &linker)?;
    let n = counter.example_text_words().call_count(&mut store, "раз два три")?;
    println!("{n}");
    Ok(())
}
```

Имена сгенерированных методов (`example_text_words`, `call_count`) получаются из пакета и интерфейса в WIT-файле. Если модуль импортирует функции WASI (файлы, часы), их нужно добавить в `linker` через `wasmtime_wasi`.

## Типичные ошибки

Ждать от модуля доступа к файлам без `--dir`. Ошибка выглядит как обычная «file not found» или «permission denied», и причина не очевидна.

Пользоваться потоками. В `wasm32-wasip1` `std::thread::spawn` возвращает ошибку. Для многопоточности есть отдельная цель `wasm32-wasip1-threads` с ограниченной поддержкой в средах выполнения.

Путать WASI preview 1 и 0.2. Это разные интерфейсы: модуль для `wasip1` и компонент для `wasip2` запускаются по-разному, а инструменты поддерживают их в разной степени. Проверьте, что поддерживает ваша среда.

## Упражнения

1. Соберите утилиту из примера для `wasm32-wasip1` и запустите её в Wasmtime с файлом журнала на стандартном вводе.
2. Сделайте так, чтобы утилита читала файл по пути из аргумента, и посмотрите на ошибку при запуске без `--dir`.
3. Добавьте в WIT-интерфейс функцию `top(text: string, n: u32) -> list<string>` и реализуйте её в компоненте.

## Источники

- [WASI.dev](https://wasi.dev/)
- [The rustc book: wasm32-wasip1](https://doc.rust-lang.org/rustc/platform-support/wasm32-wasip1.html)
- [The rustc book: wasm32-wasip2](https://doc.rust-lang.org/rustc/platform-support/wasm32-wasip2.html)
- [The WebAssembly Component Model](https://component-model.bytecodealliance.org/)
- [Документация крейта wasmtime](https://docs.rs/wasmtime)
