---
id: ffi-calling-c
type: lesson
title: "Вызов C из Rust"
level: advanced
status: review
prerequisites: [raw-pointers, memory-layout]
edition: 2024
---

# Вызов C из Rust

Огромное количество полезного кода написано на C: SQLite, zlib, OpenSSL, драйверы, системные API. Rust вызывает такие функции напрямую, без промежуточного слоя: достаточно объявить сигнатуру в блоке `extern "C"` и подключить библиотеку. Сложность не в вызове, а в согласовании типов, строк, владения памятью и ошибок между двумя языками.

## Что вы узнаете

- Объявлять внешние функции в блоке `unsafe extern "C"`.
- Передавать числа, строки (`CString`, `CStr`), срезы и обратные вызовы.
- Подключать библиотеку через атрибут `#[link]` или сценарий сборки.
- Оборачивать вызовы C в безопасный API.

## Первый вызов

```rust
use std::ffi::{c_char, c_int, CStr, CString};

unsafe extern "C" {
    safe fn abs(x: c_int) -> c_int;
    fn strlen(s: *const c_char) -> usize;
}

println!("{}", abs(-42));

let s = CString::new("привет").unwrap();
let len = unsafe { strlen(s.as_ptr()) };
println!("{len}");

let back: &CStr = s.as_c_str();
println!("{:?}", back.to_str());
```

```output
42
12
Ok("привет")
```

`abs` и `strlen` есть в стандартной библиотеке C, которую Rust и так подключает, поэтому `#[link]` не понадобился. Функцию `abs` мы пометили `safe fn`: она корректна при любом `c_int`, и вызывать её можно без `unsafe`. `strlen` требует указатель на строку с нулевым байтом в конце; передать ей что-то другое — UB, поэтому вызов остаётся `unsafe`.

Строки Rust не заканчиваются нулём и могут содержать нулевые байты внутри. `CString::new` добавляет завершающий ноль и возвращает ошибку, если ноль уже встречается в строке. Обратное преобразование — `CStr::from_ptr` для указателя, полученного из C. `strlen` вернула 12, потому что считает байты, а кириллица в UTF-8 занимает два байта на букву.

## Типы

| C | Rust |
|---|---|
| `int`, `long`, `char` | `c_int`, `c_long`, `c_char` из `std::ffi` |
| `int32_t`, `uint8_t` | `i32`, `u8` |
| `size_t` | `usize` |
| `const char*` | `*const c_char` |
| `T*` | `*mut T` или `*const T` |
| `struct` | `#[repr(C)] struct` |
| указатель на функцию | `extern "C" fn(...)` или `Option<extern "C" fn(...)>`, если может быть NULL |

Размер `int` и `long` зависит от платформы (у `long` на 64-битной Windows 4 байта, на Linux 8), поэтому используйте типы из `std::ffi`, а не `i32`/`i64` наугад.

## Обратный вызов

`qsort` принимает указатель на функцию сравнения. Функция на Rust с `extern "C"` подходит напрямую:

```rust
use std::ffi::{c_int, c_void};

unsafe extern "C" {
    fn qsort(base: *mut c_void, n: usize, size: usize, cmp: extern "C" fn(*const c_void, *const c_void) -> c_int);
}

extern "C" fn by_value(a: *const c_void, b: *const c_void) -> c_int {
    // SAFETY: qsort передаёт указатели на элементы нашего массива i32.
    let (a, b) = unsafe { (*(a as *const i32), *(b as *const i32)) };
    a.cmp(&b) as c_int
}

let mut data = [5i32, -1, 3, 0];
// SAFETY: указатель, длина и размер элемента соответствуют массиву data.
unsafe { qsort(data.as_mut_ptr().cast(), data.len(), size_of::<i32>(), by_value) };
println!("{data:?}");
```

```output
[-1, 0, 3, 5]
```

Паника не должна выходить из `extern "C"` функции через код C. В Rust 2024 при такой попытке процесс аварийно завершается. Если обратный вызов может паниковать, оберните тело в `std::panic::catch_unwind`.

## Подключение своей библиотеки

<!-- editorial: ignore-reason пример требует внешней библиотеки libsqlite3, которой нет в среде проверки -->
```rust,ignore
use std::ffi::{c_char, CStr};

#[link(name = "sqlite3")]
unsafe extern "C" {
    fn sqlite3_libversion() -> *const c_char;
}

fn sqlite_version() -> String {
    // SAFETY: функция возвращает указатель на статическую строку с нулём в конце.
    unsafe { CStr::from_ptr(sqlite3_libversion()) }.to_string_lossy().into_owned()
}
```

`#[link(name = "sqlite3")]` просит компоновщик подключить `libsqlite3`. Путь к библиотеке и сборку исходников на C обычно задают в `build.rs` (урок [«Сценарии сборки»](../12-CARGO-AND-ECOSYSTEM/06-build-scripts.md)), а для популярных библиотек уже есть крейты `*-sys`, которые делают это за вас.

## Безопасная обёртка

Внешний код вызывают в одном модуле, а наружу отдают функции с типами Rust: `&str` вместо `*const c_char`, `Result` вместо кода ошибки, структуру с `Drop` вместо пары `open`/`close`. Обёртку над функцией `sqlite_version` выше пользователь вызывает без `unsafe`, и это правильно: все предусловия выполнены внутри.

## Типичные ошибки

Передать в C указатель на временную строку: `strlen(CString::new("x").unwrap().as_ptr())`. Временное значение уничтожается в конце инструкции, и C получает висячий указатель, если сохранит его. Держите `CString` в переменной, пока C использует указатель.

Освобождать в Rust память, выделенную в C (или наоборот). Аллокаторы разные; освобождайте той же стороной, что выделяла.

Объявлять сигнатуру по памяти, а не по заголовочному файлу. Ошибка в типе аргумента не обнаружится компилятором, и программа будет читать мусор. Для больших API используйте `bindgen` (урок [«bindgen и cbindgen»](07-bindgen-and-cbindgen.md)).

## Упражнения

1. Вызовите `atoi` из стандартной библиотеки C и сравните результат с `str::parse` для строк `"42"`, `"42abc"`, `"abc"`.
2. Объявите `#[repr(C)] struct` с двумя `c_int` и функцию C, которая принимает на неё указатель, через `cc` и `build.rs`.
3. Оберните `qsort` в безопасную обобщённую функцию `fn c_sort<T: Ord>(v: &mut [T])` и объясните, почему это сложнее, чем кажется.

## Источники

- [The Rust Programming Language, 20.1. Using extern Functions to Call External Code](https://doc.rust-lang.org/book/ch20-01-unsafe-rust.html#using-extern-functions-to-call-external-code)
- [The Rustonomicon: FFI](https://doc.rust-lang.org/nomicon/ffi.html)
- [`std::ffi`](https://doc.rust-lang.org/std/ffi/index.html)
- [The Rust Reference: External blocks](https://doc.rust-lang.org/reference/items/external-blocks.html)
