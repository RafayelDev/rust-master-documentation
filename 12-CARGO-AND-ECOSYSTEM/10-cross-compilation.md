---
id: cross-compilation
type: lesson
title: "Кросс-компиляция"
level: advanced
status: review
prerequisites: [profiles-and-build-config, build-scripts]
edition: 2024
---

# Кросс-компиляция

rustc — кросс-компилятор изначально: один и тот же компилятор генерирует код для x86_64, ARM, RISC-V и WebAssembly. Сложности начинаются не с Rust, а с окружения: для целевой платформы нужна стандартная библиотека, линкер и, если есть C-зависимости, C-компилятор с системными заголовками. Этот урок показывает, как собрать всё это вместе.

## Что вы узнаете

- Читать целевые тройки и добавлять их через rustup.
- Настраивать линкер в `.cargo/config.toml`.
- Использовать `cross` и `cargo-zigbuild`, когда нужен набор инструментов для C.
- Писать код, который зависит от платформы, через `cfg`.

## Целевые тройки

Платформа задаётся тройкой `архитектура-производитель-система[-окружение]`:

| Тройка | Платформа |
|---|---|
| `x86_64-unknown-linux-gnu` | Linux, glibc |
| `x86_64-unknown-linux-musl` | Linux, статическая сборка с musl |
| `aarch64-unknown-linux-gnu` | Linux на ARM64 (Raspberry Pi 4, серверы Graviton) |
| `x86_64-pc-windows-msvc` | Windows с линкером MSVC |
| `aarch64-apple-darwin` | macOS на Apple Silicon |
| `wasm32-unknown-unknown` | WebAssembly без системного интерфейса |
| `thumbv7em-none-eabihf` | Микроконтроллеры Cortex-M4F, без ОС |

```text
rustc -vV | grep host                     # платформа текущей машины
rustup target list --installed
rustup target add aarch64-unknown-linux-gnu
cargo build --release --target aarch64-unknown-linux-gnu
```

Результат лежит в `target/aarch64-unknown-linux-gnu/release/`. `rustup target add` скачивает только скомпилированную стандартную библиотеку для цели; линкер он не ставит.

## Линкер

Для Linux на ARM64 нужен линкер, который понимает этот формат. В Debian и Ubuntu его даёт пакет `gcc-aarch64-linux-gnu`:

```toml
# .cargo/config.toml
[target.aarch64-unknown-linux-gnu]
linker = "aarch64-linux-gnu-gcc"
```

Цели без C-зависимостей и с собственным линкером собираются сразу: `wasm32-unknown-unknown` использует `rust-lld`, поставляемый с Rust. Для `x86_64-unknown-linux-musl` на Linux-машине обычно достаточно `rustup target add`, а результат — статический бинарник, который запускается на любом дистрибутиве.

## Когда есть C-зависимости

Если в дереве есть `openssl-sys`, `ring` или любой крейт с `build.rs` на `cc`, нужен ещё C-компилятор для целевой платформы и её системные библиотеки. Два распространённых решения:

- `cross` — замена `cargo`, которая запускает сборку в Docker-контейнере с готовым набором инструментов: `cross build --target aarch64-unknown-linux-gnu`.
- `cargo-zigbuild` использует Zig как C-компилятор и линкер. Docker не нужен, и можно указать версию glibc: `cargo zigbuild --target aarch64-unknown-linux-gnu.2.17`.

Третий путь — убрать C-зависимости: `rustls` вместо OpenSSL часто решает большую часть проблем кросс-сборки.

Сборка под macOS с Linux и Windows ограничена лицензией SDK Apple. Обычно для неё используют CI-машины с macOS.

## Код под платформу

```rust
#[cfg(target_os = "windows")]
fn config_dir() -> &'static str {
    "%APPDATA%"
}

#[cfg(not(target_os = "windows"))]
fn config_dir() -> &'static str {
    "~/.config"
}

println!("ОС: {}", std::env::consts::OS);
println!("архитектура: {}", std::env::consts::ARCH);
println!("указатель: {} бит", usize::BITS);
println!("каталог: {}", config_dir());
```

```text
# Windows x86_64
ОС: windows
архитектура: x86_64
указатель: 64 бит
каталог: %APPDATA%

# Linux x86_64
ОС: linux
архитектура: x86_64
указатель: 64 бит
каталог: ~/.config
```

Вывод зависит от платформы, поэтому выше приведены два настоящих запуска: на Windows и на Linux (в CI). Проверка компилирует этот пример, но не сравнивает вывод. Главное, что `#[cfg(...)]` отбрасывает ненужную ветку на этапе компиляции, а `std::env::consts` сообщает о платформе, для которой программа собрана, а не о машине сборки.

## Типичные ошибки

Проверять кросс-сборку только `cargo check`. Он не линкует, и ошибки отсутствующего линкера или системной библиотеки проявятся только на `cargo build`.

Путать `HOST` и `TARGET` в `build.rs`: сценарий запускается на машине сборки, поэтому `cfg!(target_os)` внутри него говорит о машине сборки. Платформу назначения читайте из `CARGO_CFG_TARGET_OS`.

Собирать бинарник с glibc новее, чем на сервере. Программа падает с `GLIBC_2.xx not found`. Используйте musl или `cargo-zigbuild` с явной версией glibc.

## Упражнения

1. Добавьте цель `x86_64-unknown-linux-musl` и соберите статический бинарник (на Linux или в WSL).
2. Соберите проект под `aarch64-unknown-linux-gnu` с помощью `cross` и запустите его на Raspberry Pi или в QEMU.
3. Напишите функцию с разными реализациями для `target_os = "linux"` и `target_os = "windows"` и проверьте обе сборкой с `--target`.

## Источники

- [The rustc book: Platform Support](https://doc.rust-lang.org/rustc/platform-support.html)
- [The Cargo Book: Configuration, target](https://doc.rust-lang.org/cargo/reference/config.html#target)
- [The Rust Reference: Conditional compilation](https://doc.rust-lang.org/reference/conditional-compilation.html)
- [rustup book: Cross-compilation](https://rust-lang.github.io/rustup/cross-compilation.html)
