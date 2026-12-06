---
id: wasm-basics
type: lesson
title: "Основы WebAssembly"
level: intermediate
status: review
prerequisites: [cross-compilation, raw-pointers, ffi-exposing-rust]
edition: 2024
---

# Основы WebAssembly

WebAssembly (Wasm) — переносимый формат байт-кода. Его исполняют браузеры, Node.js и автономные среды вроде Wasmtime и Wasmer. Rust компилируется в Wasm без дополнительного рантайма: на выходе получается модуль с вашими функциями и линейной памятью, часто в десятки килобайт. В этом уроке вы соберёте модуль вручную, без вспомогательных библиотек, и увидите, что на самом деле пересекает границу между Wasm и JavaScript.

## Что вы узнаете

- Выбирать целевую платформу Wasm.
- Экспортировать функции из модуля и вызывать их из JavaScript.
- Передавать строки через линейную память.
- Понимать, что делает за вас `wasm-bindgen`.

## Целевые платформы

| Цель | Для чего |
|---|---|
| `wasm32-unknown-unknown` | Браузер и любые среды без системного интерфейса. `std` есть, но файлы, время и потоки не работают |
| `wasm32-wasip1` | WASI preview 1: файлы, переменные окружения, стандартный ввод и вывод через Wasmtime и подобные среды |
| `wasm32-wasip2` | WASI 0.2 и компонентная модель |
| `wasm32-unknown-emscripten` | Совместимость с C/C++-кодом, собранным Emscripten |

Цель устанавливается как обычно:

```text
rustup target add wasm32-unknown-unknown
cargo build --release --target wasm32-unknown-unknown
```

В `Cargo.toml` библиотеки нужен тип крейта `cdylib`, иначе компоновщик не создаст модуль `.wasm`:

```toml
[lib]
crate-type = ["cdylib"]
```

## Границу пересекают только числа

Функция Wasm принимает и возвращает только `i32`, `i64`, `f32`, `f64` (плюс ссылочные типы, которыми Rust напрямую почти не пользуется). Строк, срезов и структур на границе нет. Есть линейная память модуля: большой массив байтов, который JavaScript видит как `ArrayBuffer`. Строку передают так: JavaScript просит у модуля буфер, копирует туда байты UTF-8 и передаёт адрес и длину.

Вот библиотека, которую можно собрать в Wasm. Здесь те же функции вызываются из `main`, чтобы пример запускался на обычном компьютере: ABI `extern "C"` одинаков на обеих платформах.

```rust
/// JS вызывает, чтобы получить место в памяти модуля.
#[unsafe(no_mangle)]
pub extern "C" fn buf_alloc(len: usize) -> *mut u8 {
    Box::into_raw(vec![0u8; len].into_boxed_slice()).cast::<u8>()
}

/// # Safety
/// `ptr` и `len` должны быть получены из одного вызова `buf_alloc`.
#[unsafe(no_mangle)]
pub unsafe extern "C" fn buf_free(ptr: *mut u8, len: usize) {
    unsafe { drop(Box::from_raw(std::ptr::slice_from_raw_parts_mut(ptr, len))) }
}

/// # Safety
/// `ptr` должен указывать на `len` инициализированных байтов.
#[unsafe(no_mangle)]
pub unsafe extern "C" fn count_words(ptr: *const u8, len: usize) -> u32 {
    let bytes = unsafe { std::slice::from_raw_parts(ptr, len) };
    match std::str::from_utf8(bytes) {
        Ok(text) => text.split_whitespace().count() as u32,
        Err(_) => u32::MAX, // невалидный UTF-8: сигнал ошибки числом
    }
}

fn main() {
    // Так эти функции вызывает JavaScript: только адреса и длины.
    let text = "Wasm видит только числа";
    let ptr = buf_alloc(text.len());
    unsafe {
        std::ptr::copy_nonoverlapping(text.as_ptr(), ptr, text.len());
        println!("байтов: {}, слов: {}", text.len(), count_words(ptr, text.len()));
        buf_free(ptr, text.len());
    }
}
```

```output
байтов: 39, слов: 4
```

В строке 23 символа, но 39 байтов: кириллица в UTF-8 занимает по два байта на букву. JavaScript должен передать именно длину в байтах. Её даёт `TextEncoder`, а `string.length` для этого не годится.

## Вызов из JavaScript

```javascript
const { instance } = await WebAssembly.instantiateStreaming(fetch("words.wasm"));
const { memory, buf_alloc, buf_free, count_words } = instance.exports;

const bytes = new TextEncoder().encode("Wasm видит только числа");
const ptr = buf_alloc(bytes.length);
new Uint8Array(memory.buffer, ptr, bytes.length).set(bytes);
console.log(count_words(ptr, bytes.length)); // 4
buf_free(ptr, bytes.length);
```

Память модуля экспортируется под именем `memory`. Если Rust-код выделит память и модуль увеличит линейную память, старый `memory.buffer` станет недействительным. Поэтому представление `Uint8Array` создают заново после каждого вызова, который мог выделить память.

Этот код вы пишете для каждой функции, принимающей строку. Для возвращаемых строк, структур, замыканий и исключений его становится ещё больше. Именно его генерирует `wasm-bindgen`, о котором следующий урок.

## Размер модуля

Для браузера размер имеет значение: модуль скачивается при каждой загрузке страницы без кэша. Помогают настройки из урока о размере исполняемого файла (`opt-level = "z"`, `lto = true`, `codegen-units = 1`, `panic = "abort"`) и инструмент `wasm-opt` из набора Binaryen. Форматирование (`format!`, `{:?}`) и паники с сообщениями — частые источники лишних килобайт.

## Типичные ошибки

Передавать в Wasm длину строки в символах JavaScript вместо длины в байтах UTF-8. Для текста только из ASCII ошибка не видна, а на кириллице функция получает обрезанную строку.

Сохранить `new Uint8Array(memory.buffer)` в переменную и пользоваться ею после вызовов, выделяющих память. После роста памяти старый буфер отсоединяется, и запись в него ничего не делает.

Забыть `crate-type = ["cdylib"]`. Сборка проходит, но файла `.wasm` с экспортами нет.

## Упражнения

1. Добавьте функцию `to_upper(ptr, len) -> u64`, которая возвращает новую строку: адрес в младших 32 битах, длину в старших. Освободите её из JavaScript.
2. Соберите пример для `wasm32-unknown-unknown` и посмотрите экспорты модуля через `WebAssembly.Module.exports` в Node.js.
3. Сравните размер модуля с профилем `release` по умолчанию и с настройками из раздела о размере.

## Источники

- [Rust and WebAssembly](https://rustwasm.github.io/docs/book/)
- [The rustc book: wasm32-unknown-unknown](https://doc.rust-lang.org/rustc/platform-support/wasm32-unknown-unknown.html)
- [MDN: WebAssembly](https://developer.mozilla.org/en-US/docs/WebAssembly)
- [WebAssembly specification](https://webassembly.github.io/spec/core/)
