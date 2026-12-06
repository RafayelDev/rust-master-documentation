---
id: profiles-and-build-config
type: lesson
title: "Профили сборки и настройка"
level: intermediate
status: review
prerequisites: [packages-and-crates]
edition: 2024
---

# Профили сборки и настройка

`cargo build` и `cargo build --release` отличаются не волшебством, а профилем: набором параметров компилятора. Профиль `dev` выбирает быструю компиляцию и отладочную информацию, `release` — оптимизацию. Оба можно менять, и можно добавлять свои. Второй слой настройки — файл `.cargo/config.toml`: флаги rustc, линкер, псевдонимы команд.

## Что вы узнаете

- Знать параметры профилей и их значения по умолчанию.
- Ускорять отладочную сборку, оптимизируя только зависимости.
- Создавать собственный профиль.
- Использовать `.cargo/config.toml` и переменные окружения.

## Профили по умолчанию

| Параметр | `dev` | `release` |
|---|---|---|
| `opt-level` | 0 | 3 |
| `debug` | `true` | `false` |
| `debug-assertions` | `true` | `false` |
| `overflow-checks` | `true` | `false` |
| `lto` | `false` | `false` |
| `incremental` | `true` | `false` |
| `codegen-units` | 256 | 16 |
| `panic` | `unwind` | `unwind` |

Тесты используют `dev`, бенчмарки — `release` (через профили `test` и `bench`, наследующие их).

Важное следствие: переполнение `u8` в отладочной сборке вызывает панику, а в release по умолчанию тихо оборачивается. `debug_assert!` в release не выполняется.

```rust
let x: u8 = 250;
let y = x.wrapping_add(10);
let checked = x.checked_add(10);
println!("{y} {checked:?}");
println!("debug_assertions: {}", cfg!(debug_assertions));
```

```output
4 None
debug_assertions: true
```

Проверка запускает примеры в отладочной конфигурации, поэтому `debug_assertions` здесь `true`. Явные `wrapping_add` и `checked_add` ведут себя одинаково в любом профиле; на них стоит полагаться, если переполнение возможно.

## Настройка профилей

```toml
# Отладочная сборка: свой код без оптимизаций, зависимости — с ними.
[profile.dev.package."*"]
opt-level = 2

# Release для продакшена.
[profile.release]
lto = "thin"
codegen-units = 1
debug = "line-tables-only"   # читаемые backtrace без полной отладочной информации

# Свой профиль: release с проверками переполнения.
[profile.release-checked]
inherits = "release"
overflow-checks = true
debug-assertions = true
```

Свой профиль выбирается флагом: `cargo build --profile release-checked`, результат попадает в `target/release-checked/`.

Первый блок — частый приём для игр и численных программ: в отладке без оптимизаций зависимости вроде `image` или `nalgebra` работают в десятки раз медленнее, а свой код при этом всё равно удобно отлаживать.

## .cargo/config.toml

Файл ищется в папке проекта и выше по дереву, а также в `~/.cargo/config.toml`.

```toml
[alias]
xtask = "run --package xtask --"
ci = "clippy --workspace --all-targets -- -D warnings"

[build]
rustflags = ["-C", "target-cpu=native"]

[target.x86_64-unknown-linux-gnu]
linker = "clang"
rustflags = ["-C", "link-arg=-fuse-ld=lld"]

[env]
APP_ENV = "dev"
```

`target-cpu=native` разрешает компилятору все расширения набора команд текущего процессора. Программа может не запуститься на другой машине, поэтому для распространяемых бинарников так не делают.

Переменная окружения `RUSTFLAGS` перекрывает `build.rustflags`, а `CARGO_PROFILE_RELEASE_LTO=true` — параметр профиля. Это удобно в CI, но легко забыть, почему локальная сборка ведёт себя иначе.

## Типичные ошибки

Измерять скорость в отладочной сборке. Разница с release бывает в десятки раз; любые замеры делайте с `--release`.

Ставить `panic = "abort"` в библиотеке. Профиль задаёт только корневой пакет: в зависимостях параметры профиля из их `Cargo.toml` игнорируются.

Класть `rustflags` в `.cargo/config.toml` репозитория, а потом удивляться, что все зависимости пересобрались. Изменение флагов инвалидирует весь кеш сборки.

## Упражнения

1. Добавьте `[profile.dev.package."*"] opt-level = 2` в проект с тяжёлой зависимостью и сравните время работы отладочной сборки.
2. Создайте профиль `release-checked` и выполните под ним тесты: `cargo test --profile release-checked`.
3. Сделайте псевдоним `cargo ci`, который запускает Clippy и тесты.

## Источники

- [The Cargo Book: Profiles](https://doc.rust-lang.org/cargo/reference/profiles.html)
- [The Cargo Book: Configuration](https://doc.rust-lang.org/cargo/reference/config.html)
- [The Cargo Book: Environment Variables](https://doc.rust-lang.org/cargo/reference/environment-variables.html)
