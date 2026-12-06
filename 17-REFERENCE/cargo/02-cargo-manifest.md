---
id: cargo-manifest
type: reference
title: "Поля Cargo.toml"
status: review
---

# Поля Cargo.toml

Разделы и поля манифеста, которые встречаются чаще всего. Полный список — в [справочнике Cargo](https://doc.rust-lang.org/cargo/reference/manifest.html). Объяснения — в уроках [«Пакеты, крейты и модули»](../../12-CARGO-AND-ECOSYSTEM/01-packages-and-crates.md) и [«Зависимости и SemVer»](../../12-CARGO-AND-ECOSYSTEM/02-dependencies-and-semver.md).

## Полный пример

```toml
[package]
name = "textstats"
version = "0.3.1"
edition = "2024"
rust-version = "1.85"
description = "Word and line statistics for text files"
license = "MIT OR Apache-2.0"
repository = "https://github.com/example/textstats"
readme = "README.md"
keywords = ["text", "statistics", "cli"]
categories = ["command-line-utilities", "text-processing"]
exclude = ["tests/fixtures/big/*"]

[lib]
name = "textstats"
path = "src/lib.rs"

[[bin]]
name = "tstat"
path = "src/main.rs"

[dependencies]
serde = { version = "1", features = ["derive"] }
memchr = "2.7"
rayon = { version = "1", optional = true }
local-utils = { path = "../local-utils" }
patched = { git = "https://github.com/example/patched", rev = "a1b2c3d" }

[dev-dependencies]
proptest = "1"

[build-dependencies]
cc = "1"

[target.'cfg(windows)'.dependencies]
windows-sys = { version = "0.59", features = ["Win32_System_Console"] }

[features]
default = ["parallel"]
parallel = ["dep:rayon"]

[profile.release]
lto = "thin"
codegen-units = 1
panic = "abort"
strip = "symbols"

[profile.dev.package."*"]
opt-level = 2

[lints.rust]
unsafe_code = "forbid"

[lints.clippy]
pedantic = { level = "warn", priority = -1 }
```

## [package]

| Поле | Значение |
|---|---|
| `name` | Имя пакета: латиница, цифры, `-`, `_`. В коде `-` превращается в `_` |
| `version` | Версия по SemVer: `MAJOR.MINOR.PATCH` |
| `edition` | Редакция языка: `2015`, `2018`, `2021`, `2024` |
| `rust-version` | Минимальная версия Rust (MSRV). Cargo откажется собирать на более старой |
| `description`, `license`, `repository` | Обязательны для публикации на crates.io (`license` или `license-file`) |
| `readme`, `homepage`, `documentation`, `keywords`, `categories` | Метаданные страницы на crates.io |
| `include`, `exclude` | Какие файлы попадут в опубликованный архив |
| `publish = false` | Запретить случайную публикацию |
| `build = "build.rs"` | Сценарий сборки (по умолчанию `build.rs`, если файл есть) |
| `links = "z"` | Имя нативной библиотеки, к которой подключается пакет; только один пакет в графе может её связывать |
| `autobins`, `autoexamples`, `autotests` | Отключить автоматический поиск целей в `src/bin`, `examples`, `tests` |

## Цели: [lib], [[bin]], [[example]], [[test]], [[bench]]

| Поле | Значение |
|---|---|
| `name` | Имя цели |
| `path` | Корневой файл |
| `crate-type` | Для `[lib]`: `lib`, `rlib`, `cdylib`, `staticlib`, `dylib`, `proc-macro` |
| `proc-macro = true` | Библиотека процедурных макросов |
| `required-features` | Цель собирается, только если включены эти возможности |
| `test`, `doctest`, `bench`, `harness` | Управление тестами цели; `harness = false` для Criterion и своих раннеров |

## Зависимости

| Форма | Значение |
|---|---|
| `"1.2"` | То же, что `"^1.2"`: совместимые версии `>=1.2.0, <2.0.0` |
| `"~1.2.3"` | `>=1.2.3, <1.3.0` |
| `"=1.2.3"` | Ровно эта версия |
| `">=1.2, <1.5"` | Явный диапазон |
| `{ version, features, default-features = false }` | Выбор возможностей зависимости |
| `{ optional = true }` | Зависимость включается только через возможность |
| `{ path = "..." }` | Локальный каталог |
| `{ git = "...", branch / tag / rev }` | Репозиторий Git |
| `{ workspace = true }` | Взять описание из `[workspace.dependencies]` |
| `package = "настоящее-имя"` | Переименовать зависимость в коде |

Разделы: `[dependencies]`, `[dev-dependencies]` (тесты, примеры, бенчмарки), `[build-dependencies]` (`build.rs`), `[target.'cfg(...)'.dependencies]` (только для платформы).

## [features]

| Запись | Значение |
|---|---|
| `default = ["a"]` | Возможности, включённые по умолчанию |
| `a = ["b", "c"]` | Возможность `a` включает `b` и `c` |
| `a = ["dep:x"]` | Включает необязательную зависимость `x`, не создавая одноимённой возможности |
| `a = ["x/feat"]` | Включает возможность `feat` у зависимости `x` (и саму `x`, если она необязательная) |
| `a = ["x?/feat"]` | Включает `feat` у `x`, только если `x` уже включена |

## [profile.*]

| Поле | `dev` | `release` | Значение |
|---|---|---|---|
| `opt-level` | `0` | `3` | `0`–`3`, `"s"`, `"z"` (размер) |
| `debug` | `true` | `false` | Отладочная информация: `false`, `"line-tables-only"`, `"limited"`, `true` |
| `debug-assertions` | `true` | `false` | `debug_assert!` и проверки в std |
| `overflow-checks` | `true` | `false` | Паника при переполнении целых |
| `lto` | `false` | `false` | `false`, `"thin"`, `true` (`"fat"`), `"off"` |
| `codegen-units` | `256` | `16` | Меньше — лучше оптимизация, медленнее сборка |
| `panic` | `"unwind"` | `"unwind"` | `"abort"` — меньше размер, нельзя поймать панику |
| `incremental` | `true` | `false` | Инкрементальная компиляция |
| `strip` | `"none"` | `"debuginfo"` | `"none"`, `"debuginfo"`, `"symbols"` |

В `release` отладочная информация удаляется по умолчанию, пока `debug` не включён (Cargo 1.77 и новее). Свои профили: `[profile.bench-fast]` с `inherits = "release"`.

## [workspace]

```toml
[workspace]
members = ["crates/*"]
exclude = ["crates/experimental"]
resolver = "3"

[workspace.package]
version = "0.3.1"
edition = "2024"

[workspace.dependencies]
serde = { version = "1", features = ["derive"] }

[workspace.lints.clippy]
unwrap_used = "warn"
```

В пакете-участнике: `version.workspace = true`, `serde = { workspace = true }`, `[lints] workspace = true`. Подробнее: урок [«Рабочие пространства»](../../12-CARGO-AND-ECOSYSTEM/04-workspaces.md).

## Прочие разделы

| Раздел | Назначение |
|---|---|
| `[lints.rust]`, `[lints.clippy]`, `[lints.rustdoc]` | Уровни предупреждений для пакета |
| `[patch.crates-io]` | Подменить крейт из реестра локальной копией или веткой Git во всём графе |
| `[badges]` | Устарел; crates.io его больше не показывает |
| `[package.metadata.*]` | Произвольные данные для сторонних инструментов; Cargo их игнорирует |

## Источники

- [The Cargo Book: The Manifest Format](https://doc.rust-lang.org/cargo/reference/manifest.html)
- [The Cargo Book: Specifying Dependencies](https://doc.rust-lang.org/cargo/reference/specifying-dependencies.html)
- [The Cargo Book: Features](https://doc.rust-lang.org/cargo/reference/features.html)
- [The Cargo Book: Profiles](https://doc.rust-lang.org/cargo/reference/profiles.html)
