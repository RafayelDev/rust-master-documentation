---
id: ci-for-rust
type: lesson
title: "CI для проекта на Rust"
level: intermediate
status: review
prerequisites: [clippy-lints, unit-tests, cargo-features]
edition: 2024
---

# CI для проекта на Rust

Непрерывная интеграция (CI) запускает проверки на каждый коммит и запрос на слияние: сборку, тесты, форматирование, линты. Для Rust набор проверок почти всегда одинаков, отличаются детали: какие платформы, какие версии компилятора, какие комбинации features. Ниже — рабочая конфигурация для GitHub Actions с объяснением каждого шага.

## Что вы узнаете

- Составлять набор проверок для проекта на Rust.
- Писать workflow для GitHub Actions с матрицей платформ.
- Кешировать сборку, чтобы CI не собирал зависимости с нуля.
- Проверять MSRV, features и уязвимости зависимостей.

## Набор проверок

| Проверка | Команда | Что ловит |
|---|---|---|
| Форматирование | `cargo fmt --all --check` | Несогласованный стиль |
| Линты | `cargo clippy --all-targets --all-features -- -D warnings` | Ошибки и неидиоматичный код |
| Тесты | `cargo test --all-features` | Сломанное поведение |
| Документация | `cargo doc --no-deps` с `RUSTDOCFLAGS="-D warnings"` | Битые ссылки в документации |
| MSRV | `cargo +1.85 check` | Использование новых API |
| Features | `cargo check --no-default-features` | Код, который собирается только со всеми features |
| Уязвимости | `cargo audit` или `cargo deny check` | Зависимости с известными уязвимостями |

Первые три запускаются на каждый запрос на слияние. Остальные можно вынести в отдельные задачи, чтобы быстрые проверки сообщали результат раньше.

## Workflow для GitHub Actions

```yaml
# .github/workflows/ci.yml
name: CI

on:
  push:
    branches: [main]
  pull_request:

env:
  CARGO_TERM_COLOR: always

jobs:
  lint:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: dtolnay/rust-toolchain@stable
        with:
          components: rustfmt, clippy
      - uses: Swatinem/rust-cache@v2
      - run: cargo fmt --all --check
      - run: cargo clippy --workspace --all-targets --all-features -- -D warnings

  test:
    strategy:
      fail-fast: false
      matrix:
        os: [ubuntu-latest, windows-latest, macos-latest]
    runs-on: ${{ matrix.os }}
    steps:
      - uses: actions/checkout@v4
      - uses: dtolnay/rust-toolchain@stable
      - uses: Swatinem/rust-cache@v2
      - run: cargo test --workspace --all-features

  msrv:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: dtolnay/rust-toolchain@1.85
      - uses: Swatinem/rust-cache@v2
      - run: cargo check --workspace

  audit:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: EmbarkStudios/cargo-deny-action@v2
```

Что здесь важно:

- `dtolnay/rust-toolchain` ставит указанную версию Rust и компоненты. Версия задаётся в имени ссылки: `@stable`, `@nightly`, `@1.85`.
- `Swatinem/rust-cache` кеширует `~/.cargo` и `target/` между запусками с ключом по `Cargo.lock`. Без кеша каждая задача заново компилирует все зависимости.
- `fail-fast: false` не отменяет остальные платформы, когда упала одна: видно, где именно проблема.
- `-D warnings` превращает предупреждения в ошибки только в CI, а не в исходном коде, как советует урок про линты.

## Скорость

Первая сборка большого проекта в CI занимает минуты, повторная с кешем — заметно меньше. Что ещё помогает:

- `cargo nextest run` вместо `cargo test`: сторонний инструмент запускает каждый тест в своём процессе и обычно быстрее на больших наборах.
- Задачу `lint` можно выполнить раньше остальных и не тратить время на матрицу, если форматирование сломано: `needs: lint`.
- `CARGO_INCREMENTAL=0` в CI: инкрементальная компиляция не помогает при сборке с нуля и увеличивает кеш.

## Файл `rust-toolchain.toml`

Чтобы локальная разработка и CI использовали одну версию, её фиксируют в корне проекта:

```toml
# rust-toolchain.toml
[toolchain]
channel = "1.92"
components = ["rustfmt", "clippy"]
```

rustup читает этот файл автоматически: `cargo build` в папке проекта сам скачает нужную версию. Обновление компилятора становится обычным коммитом, который проходит CI.

## Типичные ошибки

Проверять только `ubuntu-latest`. Пути с `\`, различия в окончаниях строк и поведении файловой системы всплывают на Windows уже у пользователей.

Не кешировать сборку. CI работает в несколько раз дольше, и разработчики начинают пропускать проверки.

Держать `Cargo.lock` вне репозитория у приложения. Сборка в CI выбирает свежие версии зависимостей и падает по причинам, не связанным с изменением.

## Упражнения

1. Добавьте workflow из урока в свой репозиторий и убедитесь, что все задачи проходят.
2. Добавьте задачу, которая проверяет сборку с `--no-default-features`.
3. Создайте `rust-toolchain.toml` и проверьте, что `rustup show` в папке проекта показывает выбранную версию.

## Источники

- [The Cargo Book: Continuous Integration](https://doc.rust-lang.org/cargo/guide/continuous-integration.html)
- [rustup book: Overrides, the toolchain file](https://rust-lang.github.io/rustup/overrides.html#the-toolchain-file)
- [GitHub Actions documentation](https://docs.github.com/actions)
- [cargo-deny](https://embarkstudios.github.io/cargo-deny/)
