---
id: cargo-commands
type: reference
title: "Команды Cargo"
status: review
---

# Команды Cargo

Команды Cargo, которые встречаются в повседневной работе, и их полезные флаги. Справка по любой команде: `cargo help <команда>` или `cargo <команда> --help`. Подробнее о самих понятиях — в главе [«Cargo и экосистема»](../../12-CARGO-AND-ECOSYSTEM/README.md).

## Проект

| Команда | Что делает |
|---|---|
| `cargo new имя` | Новый пакет с исполняемым файлом в новом каталоге. `--lib` — библиотека |
| `cargo init` | То же в текущем каталоге |
| `cargo add serde --features derive` | Добавить зависимость в `Cargo.toml`. `--dev`, `--build` — в другие разделы |
| `cargo remove serde` | Удалить зависимость |
| `cargo update` | Обновить `Cargo.lock` в пределах версий из `Cargo.toml`. `-p имя` — только один крейт |
| `cargo tree` | Дерево зависимостей. `-d` — дубликаты версий, `-i имя` — кто тянет крейт, `-e features` — возможности |
| `cargo metadata --format-version 1` | Описание пакета и зависимостей в JSON для инструментов |

## Сборка и запуск

| Команда | Что делает |
|---|---|
| `cargo check` | Проверить типы без генерации кода. Самая быстрая обратная связь |
| `cargo build` | Собрать в `target/debug`. `--release` — с оптимизациями в `target/release` |
| `cargo run -- аргументы` | Собрать и запустить. Всё после `--` уходит программе |
| `cargo run --bin имя`, `--example имя` | Запустить конкретный исполняемый файл или пример |
| `cargo clean` | Удалить `target`. `-p имя` — только артефакты одного пакета |

Общие флаги сборки:

| Флаг | Значение |
|---|---|
| `--release` | Профиль `release` |
| `--profile имя` | Свой профиль из `[profile.имя]` |
| `--target тройка` | Кросс-компиляция, например `wasm32-unknown-unknown` |
| `--features a,b`, `--all-features`, `--no-default-features` | Возможности пакета |
| `-p имя`, `--workspace` | Пакет в рабочем пространстве или все пакеты |
| `--locked` | Ошибка, если `Cargo.lock` нужно менять. Для CI |
| `--offline` | Не обращаться к сети, использовать только загруженное |
| `-j N` | Число параллельных заданий компиляции |
| `--timings` | HTML-отчёт о времени сборки каждого крейта |
| `-v`, `-vv` | Показать команды `rustc` и вывод сценариев сборки |

## Тесты и качество

| Команда | Что делает |
|---|---|
| `cargo test` | Модульные, интеграционные тесты и тесты в документации |
| `cargo test имя` | Только тесты, в имени которых есть подстрока |
| `cargo test -- --nocapture` | Показывать вывод тестов. `--test-threads=1` — по одному |
| `cargo test --doc`, `--lib`, `--test файл` | Только один вид тестов |
| `cargo bench` | Бенчмарки (с Criterion или встроенные на nightly) |
| `cargo fmt` | Отформатировать код. `--check` — только проверить |
| `cargo clippy` | Линтер. `-- -D warnings` — считать предупреждения ошибками |
| `cargo fix` | Применить автоматические исправления компилятора. `--edition` — при переходе на новую редакцию |
| `cargo doc --open` | Собрать документацию и открыть в браузере. `--no-deps` — только свой код |

## Публикация и установка

| Команда | Что делает |
|---|---|
| `cargo login` | Сохранить токен crates.io |
| `cargo package --list` | Показать файлы, которые попадут в архив |
| `cargo publish --dry-run` | Проверить публикацию без отправки |
| `cargo publish` | Опубликовать на crates.io |
| `cargo yank --version 1.2.3` | Отозвать версию: новые проекты не смогут её выбрать |
| `cargo install ripgrep` | Установить программу из crates.io в `~/.cargo/bin`. `--locked` — с `Cargo.lock` автора |
| `cargo install --path .` | Установить из локального каталога |
| `cargo uninstall имя` | Удалить установленную программу |

## Популярные расширения

Команды вида `cargo xxx` можно добавлять: Cargo ищет в `PATH` программу `cargo-xxx`. Устанавливаются через `cargo install`.

| Команда | Крейт | Что делает |
|---|---|---|
| `cargo audit` | `cargo-audit` | Проверка зависимостей по базе RustSec |
| `cargo deny check` | `cargo-deny` | Уязвимости, лицензии, запрещённые крейты |
| `cargo nextest run` | `cargo-nextest` | Более быстрый запуск тестов |
| `cargo llvm-cov` | `cargo-llvm-cov` | Покрытие кода |
| `cargo fuzz` | `cargo-fuzz` | Фаззинг с libFuzzer |
| `cargo expand` | `cargo-expand` | Показать код после раскрытия макросов |
| `cargo watch -x check` | `cargo-watch` | Перезапускать команду при изменении файлов |
| `cargo outdated` | `cargo-outdated` | Зависимости, для которых вышли новые версии |
| `cargo udeps` | `cargo-udeps` | Неиспользуемые зависимости |
| `cargo bloat` | `cargo-bloat` | Что занимает место в исполняемом файле |

## Источники

- [The Cargo Book: Cargo Commands](https://doc.rust-lang.org/cargo/commands/index.html)
- [The Cargo Book: Third-party subcommands](https://doc.rust-lang.org/cargo/reference/external-tools.html#custom-subcommands)
