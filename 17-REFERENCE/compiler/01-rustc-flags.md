---
id: rustc-flags
type: reference
title: "Флаги rustc"
status: review
---

# Флаги rustc

Флаги компилятора, которые нужны на практике. Обычно `rustc` напрямую не вызывают: Cargo передаёт ему флаги из профиля, а свои добавляют через `RUSTFLAGS` или `.cargo/config.toml`. Полный список: `rustc --help`, `rustc -C help`, `rustc -W help`. Флаги `-Z` работают только на nightly.

## Основные

| Флаг | Значение |
|---|---|
| `--edition 2024` | Редакция языка |
| `--crate-type bin\|lib\|rlib\|cdylib\|staticlib\|proc-macro` | Тип результата |
| `--crate-name имя` | Имя крейта |
| `-o файл`, `--out-dir каталог` | Куда писать результат |
| `-O` | То же, что `-C opt-level=3` |
| `-g` | То же, что `-C debuginfo=2` |
| `--test` | Собрать исполняемый файл с тестами |
| `--target тройка` | Целевая платформа: `x86_64-unknown-linux-gnu`, `aarch64-apple-darwin`, `wasm32-unknown-unknown` |
| `--cfg имя`, `--cfg 'feature="x"'` | Включить условие для `#[cfg(...)]` |
| `-L путь`, `-l имя` | Путь поиска библиотек и библиотека для компоновки |
| `--extern имя=путь` | Подключить внешний крейт (так это делает Cargo) |
| `--explain E0382` | Подробное объяснение кода ошибки |

## Генерация кода: -C

| Флаг | Значение |
|---|---|
| `-C opt-level=0\|1\|2\|3\|s\|z` | Уровень оптимизации; `s` и `z` — по размеру |
| `-C debuginfo=0\|line-tables-only\|limited\|2` | Отладочная информация |
| `-C target-cpu=native` | Использовать все команды процессора, на котором идёт сборка. Программа может не запуститься на старых процессорах |
| `-C target-feature=+avx2,+fma` | Включить отдельные расширения набора команд |
| `-C lto=fat\|thin\|off` | Оптимизация на этапе компоновки |
| `-C codegen-units=N` | На сколько частей делить крейт при генерации кода |
| `-C panic=abort\|unwind` | Стратегия паники |
| `-C overflow-checks=on\|off` | Проверка переполнения целых |
| `-C debug-assertions=on\|off` | `debug_assert!` и `cfg(debug_assertions)` |
| `-C strip=none\|debuginfo\|symbols` | Что удалить из исполняемого файла |
| `-C linker=путь`, `-C link-arg=...` | Компоновщик и аргументы для него |
| `-C relocation-model=pic\|static` | Позиционно-независимый код |
| `-C force-frame-pointers=yes` | Указатели кадра для профилировщиков |
| `-C instrument-coverage` | Инструментирование для покрытия кода |
| `-C profile-generate`, `-C profile-use=файл` | Оптимизация по профилю (PGO) |
| `-C incremental=каталог` | Инкрементальная компиляция |

## Вывод информации: --print и --emit

| Флаг | Что выводит |
|---|---|
| `--print cfg` | Значения `cfg` для текущей цели: `target_os`, `target_arch`, `target_feature` и другие |
| `--print target-list` | Все поддерживаемые целевые платформы |
| `--print target-cpus`, `--print target-features` | Процессоры и расширения для `-C target-cpu` и `-C target-feature` |
| `--print sysroot` | Каталог стандартной библиотеки текущего набора инструментов |
| `--emit asm` | Ассемблер (`.s`) |
| `--emit llvm-ir` | Промежуточный код LLVM (`.ll`) |
| `--emit mir` | MIR — промежуточное представление Rust |
| `--emit metadata` | Только метаданные (это делает `cargo check`) |

Например, `rustc --print cfg` на 64-битной Windows с MSVC среди прочего выводит:

```text
debug_assertions
panic="unwind"
target_arch="x86_64"
target_env="msvc"
target_family="windows"
target_os="windows"
target_pointer_width="64"
windows
```

## Предупреждения и lints

| Флаг | Значение |
|---|---|
| `-W имя`, `-A имя`, `-D имя`, `-F имя` | Уровень lint: warn, allow, deny, forbid |
| `-D warnings` | Все предупреждения считать ошибками |
| `--cap-lints warn` | Не повышать уровень выше указанного (Cargo так собирает зависимости) |
| `-W help` | Список всех lints компилятора |

## Как передать флаги через Cargo

| Способ | Пример | Действует на |
|---|---|---|
| Переменная окружения | `RUSTFLAGS="-C target-cpu=native" cargo build --release` | Все крейты, включая зависимости |
| `.cargo/config.toml` | `[build] rustflags = ["-C", "target-cpu=native"]` | Все крейты в этом каталоге и ниже |
| Только для цели | `[target.x86_64-unknown-linux-gnu] rustflags = [...]` | Сборка для этой цели |
| Только свой крейт | `cargo rustc --release -- -C target-cpu=native` | Только текущий пакет |
| Профиль | `[profile.release] opt-level = 3` в `Cargo.toml` | Основные параметры генерации кода |

Изменение `RUSTFLAGS` вызывает пересборку всех зависимостей. Для параметров, которые есть в профиле (`opt-level`, `lto`, `panic`, `codegen-units`), используйте профиль, а не флаги.

## Источники

- [The rustc book: Command-line Arguments](https://doc.rust-lang.org/rustc/command-line-arguments.html)
- [The rustc book: Codegen Options](https://doc.rust-lang.org/rustc/codegen-options/index.html)
- [The Cargo Book: Configuration](https://doc.rust-lang.org/cargo/reference/config.html)
