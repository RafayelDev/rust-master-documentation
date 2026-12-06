---
id: installing-rust
type: lesson
title: "Установка Rust через rustup"
level: beginner
status: review
prerequisites: []
edition: 2024
---

# Установка Rust через rustup

Rust устанавливают через rustup — программу, которая скачивает компилятор, Cargo и стандартную библиотеку и потом обновляет их. Пакеты Rust из репозиториев Linux-дистрибутивов часто отстают на несколько версий, поэтому для учёбы и работы используйте rustup.

## Что вы узнаете

- Установить Rust на Linux, macOS и Windows.
- Проверить, что компилятор и Cargo доступны в терминале.
- Обновить Rust и удалить его.

## Linux и macOS

Выполните в терминале команду с сайта [rustup.rs](https://rustup.rs/):

```console
$ curl --proto '=https' --tlsv1.2 -sSf https://sh.rustup.rs | sh
```

Установщик спросит о настройках; вариант по умолчанию подходит. Rust ставится в домашний каталог: инструменты в `~/.cargo/bin`, наборы инструментов (toolchains) в `~/.rustup`. Права администратора не нужны.

Компилятору нужен компоновщик (linker). На macOS его даёт `xcode-select --install`. На Linux поставьте пакет с компилятором C: `build-essential` в Debian и Ubuntu, `gcc` в Fedora.

## Windows

Скачайте `rustup-init.exe` с [rustup.rs](https://rustup.rs/) и запустите. Набор инструментов по умолчанию для Windows — `x86_64-pc-windows-msvc`, ему нужен компоновщик из Microsoft C++ Build Tools. Если их нет, установщик предложит поставить Visual Studio Build Tools с компонентом «Разработка классических приложений на C++».

Альтернатива — набор `x86_64-pc-windows-gnu`, который использует компоновщик MinGW. Выбирайте его, только если проект должен собираться с GCC; библиотеки Windows и большинство руководств рассчитаны на MSVC.

## Проверка

Откройте новый терминал, чтобы он подхватил изменённый `PATH`, и выполните:

```console
$ rustc --version
rustc 1.100.1 (20ddd0171 2026-11-25)
$ cargo --version
cargo 1.100.1 (3acc79c0c 2026-11-05)
```

Номера версий у вас будут другими. Если терминал отвечает «команда не найдена», проверьте, что `~/.cargo/bin` (на Windows `%USERPROFILE%\.cargo\bin`) есть в `PATH`.

Команда `rustup show` печатает установленные наборы инструментов и активный:

```console
$ rustup show
Default host: x86_64-pc-windows-msvc
rustup home:  C:\Users\user\.rustup

installed toolchains
--------------------
stable-x86_64-pc-windows-msvc (active, default)
```

## Обновление и удаление

`rustup update` скачивает новую стабильную версию, когда она выходит, то есть раз в шесть недель. Обновление безопасно: Rust обещает совместимость внутри версий 1.x, об этом урок [«Как развивается Rust»](../01-INTRODUCTION/03-how-rust-is-developed.md).

`rustup self uninstall` удаляет rustup, все наборы инструментов и каталоги `~/.cargo` и `~/.rustup`. Программы, установленные через `cargo install`, тоже удаляются, потому что лежат в `~/.cargo/bin`.

## Документация без интернета

Вместе с компилятором rustup ставит локальную копию документации: книгу The Rust Programming Language, описание стандартной библиотеки и справочник. `rustup doc` открывает её в браузере, `rustup doc --std` — сразу стандартную библиотеку. Подробнее — в уроке [«Документация: rustup doc, docs.rs, `cargo doc`»](07-reading-documentation.md).

## Типичные ошибки

Ставить Rust через пакетный менеджер дистрибутива, а потом ещё и через rustup. В `PATH` оказываются два `cargo` разных версий, и какой из них запустится, зависит от порядка каталогов. Удалите системный пакет и пользуйтесь rustup.

На Windows получать ошибку `linker 'link.exe' not found`. Это значит, что не установлены Build Tools с компонентом C++. Поставьте их и откройте новый терминал.

Запускать установщик с `sudo` на Linux. Тогда Rust окажется в домашнем каталоге root, и обычный пользователь его не увидит. Устанавливайте от своего пользователя.

## Упражнения

1. Установите Rust и выполните `rustc --version`, `cargo --version` и `rustup show`. Запишите, какая у вас платформа (Default host).
2. Выполните `rustup update`. Что напечатала команда, если обновлений нет?
3. Найдите каталог, где лежит `cargo`, командой `which cargo` (на Windows `where cargo`).

## Источники

- [The Rust Programming Language, 1.1. Installation](https://doc.rust-lang.org/book/ch01-01-installation.html)
- [The rustup book](https://rust-lang.github.io/rustup/)
- [rustup.rs](https://rustup.rs/)
