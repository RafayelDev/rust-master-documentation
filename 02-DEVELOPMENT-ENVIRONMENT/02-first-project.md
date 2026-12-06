---
id: first-project
type: lesson
title: "Первый проект на Cargo"
level: beginner
status: review
prerequisites: [installing-rust]
edition: 2024
---

# Первый проект на Cargo

Cargo — система сборки и менеджер пакетов Rust. Он создаёт проект, скачивает зависимости, вызывает компилятор, запускает тесты и программу. Вызывать `rustc` напрямую почти никогда не нужно.

## Что вы узнаете

- Создать проект командой `cargo new` и объяснить назначение каждого файла.
- Собрать и запустить программу в отладочном и оптимизированном режимах.
- Выбрать между `cargo check`, `cargo build` и `cargo run`.

## Создание проекта

```console
$ cargo new hello
    Creating binary (application) `hello` package
note: see more `Cargo.toml` keys and their definitions at https://doc.rust-lang.org/cargo/reference/manifest.html
```

Cargo создал каталог `hello`:

```text
hello/
├── .gitignore
├── Cargo.toml
└── src/
    └── main.rs
```

Заодно Cargo инициализировал репозиторий Git; флаг `--vcs none` это отключает. `Cargo.toml` — манифест пакета:

```toml
[package]
name = "hello"
version = "0.1.0"
edition = "2024"

[dependencies]
```

`name` и `version` описывают пакет, `edition` выбирает редакцию языка. В `[dependencies]` перечисляются внешние крейты; о них урок «Зависимости и SemVer» в главе [«Cargo и экосистема»](../12-CARGO-AND-ECOSYSTEM/README.md).

`src/main.rs` содержит точку входа:

```rust
fn main() {
    println!("Hello, world!");
}
```

```output
Hello, world!
```

`fn main` — функция, с которой начинается выполнение программы. `println!` с восклицательным знаком — макрос, а не функция: он проверяет строку формата при компиляции.

## Сборка и запуск

```console
$ cargo run
   Compiling hello v0.1.0 (/home/user/hello)
    Finished `dev` profile [unoptimized + debuginfo] target(s) in 0.56s
     Running `target/debug/hello`
Hello, world!
```

`cargo run` собирает проект, если исходники изменились, и запускает программу. Исполняемый файл лежит в `target/debug/`. Повторный запуск без изменений пропускает компиляцию.

Три команды, которыми вы будете пользоваться постоянно:

| Команда | Что делает | Когда нужна |
|---|---|---|
| `cargo check` | проверяет типы и заимствования, не создаёт исполняемый файл | после каждой правки: самая быстрая обратная связь |
| `cargo build` | собирает исполняемый файл в `target/debug/` | когда нужен сам файл |
| `cargo run` | собирает и запускает | чтобы увидеть результат |

Аргументы программе передаются после `--`: `cargo run -- input.txt`. Всё, что до `--`, получает Cargo, всё, что после, — ваша программа.

## Отладочная и оптимизированная сборка

По умолчанию Cargo собирает профиль `dev`: без оптимизаций, с отладочной информацией и с проверкой переполнения целых чисел. Компилируется он быстро, но программа работает медленно, иногда в десятки раз медленнее оптимизированной.

```console
$ cargo build --release
   Compiling hello v0.1.0 (/home/user/hello)
    Finished `release` profile [optimized] target(s) in 0.40s
```

Профиль `release` включает оптимизации и кладёт результат в `target/release/`. Измерять скорость программы имеет смысл только в нём. Настройка профилей описана в уроке «Профили сборки и настройка» главы 12.

## Cargo.lock и target

После первой сборки появляются `Cargo.lock` и каталог `target`. `Cargo.lock` фиксирует точные версии всех зависимостей, чтобы сборка повторялась на любой машине. Для программ его добавляют в Git. `target` содержит результаты компиляции; он уже записан в `.gitignore`, а удалить его можно командой `cargo clean`.

## Типичные ошибки

Запускать `rustc main.rs` в проекте с зависимостями. `rustc` ничего не знает о `Cargo.toml` и не найдёт внешние крейты. Пользуйтесь `cargo build` и `cargo run`.

Измерять скорость в отладочной сборке. Цифры получатся неверными в разы. Запускайте `cargo run --release`.

Передавать аргументы программы без `--`. `cargo run input.txt` Cargo примет за свой аргумент и сообщит об ошибке.

## Упражнения

1. Создайте проект `greeter` и измените программу так, чтобы она печатала ваше имя.
2. Выполните `cargo check`, `cargo build` и `cargo build --release` и сравните содержимое `target/debug` и `target/release`.
3. Прочитайте аргумент командной строки через `std::env::args().nth(1)` и напечатайте его. Запустите программу командой `cargo run -- Мир`.

## Источники

- [The Rust Programming Language, 1.3. Hello, Cargo!](https://doc.rust-lang.org/book/ch01-03-hello-cargo.html)
- [The Cargo Book: First Steps with Cargo](https://doc.rust-lang.org/cargo/getting-started/first-steps.html)
- [The Cargo Book: Cargo.toml vs Cargo.lock](https://doc.rust-lang.org/cargo/guide/cargo-toml-vs-cargo-lock.html)
