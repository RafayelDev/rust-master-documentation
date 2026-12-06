---
id: publishing
type: lesson
title: "Публикация на crates.io"
level: intermediate
status: review
prerequisites: [dependencies-and-semver, rustdoc]
edition: 2024
---

# Публикация на crates.io

`cargo publish` упаковывает крейт в архив `.crate`, проверяет, что он собирается из этого архива, и загружает его на crates.io. Опубликованную версию нельзя удалить или изменить, можно только отозвать (yank). Поэтому перед первой публикацией стоит проверить метаданные, состав архива и номер версии.

## Что вы узнаете

- Заполнить метаданные, которые требует crates.io.
- Проверить содержимое пакета до загрузки.
- Выпускать новые версии и отзывать неудачные.
- Указывать минимальную версию Rust.

## Метаданные

```toml
[package]
name = "timekit"
version = "0.1.0"
edition = "2024"
rust-version = "1.85"
description = "Разбор и форматирование времени суток без выделения памяти"
license = "MIT OR Apache-2.0"
repository = "https://github.com/example/timekit"
readme = "README.md"
keywords = ["time", "parser", "no-std"]
categories = ["date-and-time", "parser-implementations", "no-std"]
include = ["src/**/*", "README.md", "LICENSE-*"]
```

Обязательны `description` и `license` (или `license-file`). Остальное помогает найти крейт: `keywords` — до пяти слов, `categories` — из списка на crates.io. Двойная лицензия `MIT OR Apache-2.0` — соглашение экосистемы Rust; её использует сам язык и большинство популярных крейтов.

`include` или `exclude` определяют, что попадёт в архив. Без них туда попадает всё, кроме игнорируемого git, включая тестовые данные на сотни мегабайт. Лимит crates.io — 10 МБ на архив.

## Проверка перед загрузкой

```text
cargo package --list          # какие файлы попадут в архив
cargo publish --dry-run       # собрать из архива, ничего не загружая
cargo login                   # один раз: токен с crates.io/settings/tokens
cargo publish
```

`--dry-run` ловит типичные ошибки: зависимость по `path` без `version`, файл, на который ссылается `include_str!`, но который исключён из архива, незакоммиченные изменения (Cargo откажется публиковать грязное рабочее дерево без `--allow-dirty`).

## Версии и отзыв

Каждая публикация требует новый номер версии по правилам SemVer из урока про зависимости. Для нестабильного API используйте `0.x`: переход `0.3 → 0.4` считается несовместимым.

```text
cargo yank --version 0.3.1         # отозвать
cargo yank --version 0.3.1 --undo  # вернуть
```

Отзыв не удаляет версию. Проекты с `Cargo.lock`, где она уже записана, продолжают собираться, но новые проекты её не выберут. Это инструмент для версий с серьёзной ошибкой, а не для исправления опечаток в README.

Если секрет случайно попал в опубликованный архив, считайте его скомпрометированным и отзовите сам секрет; удаление версии с crates.io возможно только через обращение к команде сайта.

## rust-version

`rust-version = "1.85"` объявляет минимальную поддерживаемую версию компилятора (MSRV). Cargo с более старым rustc откажется собирать крейт с понятным сообщением вместо загадочной ошибки компиляции. Повышение MSRV многие проекты считают допустимым в минорном выпуске, но это стоит указать в CHANGELOG.

## Типичные ошибки

Публиковать `1.0.0` с первой версии. После `1.0` каждое несовместимое изменение требует `2.0`, а первые месяцы API меняется часто.

Не проверять `cargo package --list`. В архив попадают `.env`, дампы баз и большие фикстуры.

Занимать имя пустым крейтом «на будущее». Правила crates.io запрещают такой захват имён, и пустые крейты могут быть переданы другим.

## Упражнения

1. Выполните `cargo package --list` для своего крейта и добавьте `include`, чтобы в архиве остались только нужные файлы.
2. Запустите `cargo publish --dry-run` и исправьте все замечания.
3. Укажите `rust-version` и проверьте сборку на этой версии: `cargo +1.85 check`.

## Источники

- [The Cargo Book: Publishing on crates.io](https://doc.rust-lang.org/cargo/reference/publishing.html)
- [The Cargo Book: The Manifest Format](https://doc.rust-lang.org/cargo/reference/manifest.html)
- [The Cargo Book: rust-version](https://doc.rust-lang.org/cargo/reference/rust-version.html)
- [crates.io: Usage Policy](https://crates.io/policies)
