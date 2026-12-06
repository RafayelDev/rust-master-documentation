---
id: wasm-bindgen
type: lesson
title: "wasm-bindgen и JavaScript"
level: intermediate
status: review
prerequisites: [wasm-basics, structs, result-and-question-mark]
edition: 2024
---

# wasm-bindgen и JavaScript

В прошлом уроке строка передавалась в Wasm вручную: выделить память под буфер, скопировать байты, передать адрес и длину. `wasm-bindgen` генерирует этот код за вас с обеих сторон: Rust-функции получают `&str`, `String`, структуры и `Result`, а JavaScript получает обычный модуль с функциями и классами. `wasm-pack` собирает всё в пакет, который подключается в браузере или публикуется в npm.

## Что вы узнаете

- Экспортировать функции, структуры и методы в JavaScript.
- Импортировать функции JavaScript в Rust.
- Возвращать ошибки, которые в JavaScript становятся исключениями.
- Собирать пакет `wasm-pack` и подключать его на странице.

## Библиотека

```toml
[package]
name = "words"
version = "0.1.0"
edition = "2024"

[lib]
crate-type = ["cdylib", "rlib"]

[dependencies]
wasm-bindgen = "0.2"
```

`rlib` рядом с `cdylib` нужен, чтобы ту же библиотеку можно было тестировать обычным `cargo test` и подключать из других Rust-крейтов.

<!-- editorial: ignore-reason нужен крейт wasm-bindgen; код проверен командой cargo check с wasm-bindgen 0.2.130 на x86_64, функции работают только в среде Wasm -->

```rust,ignore
use std::collections::HashMap;
use wasm_bindgen::prelude::*;

#[wasm_bindgen]
extern "C" {
    // Импорт функции из JavaScript: console.log.
    #[wasm_bindgen(js_namespace = console)]
    fn log(s: &str);
}

#[wasm_bindgen]
pub fn greet(name: &str) -> String {
    format!("Привет, {name}!")
}

#[wasm_bindgen]
pub struct Counter {
    words: HashMap<String, u32>,
}

#[wasm_bindgen]
impl Counter {
    #[wasm_bindgen(constructor)]
    pub fn new() -> Counter {
        Counter { words: HashMap::new() }
    }

    pub fn add_text(&mut self, text: &str) {
        for word in text.split_whitespace() {
            *self.words.entry(word.to_lowercase()).or_default() += 1;
        }
    }

    pub fn count(&self, word: &str) -> u32 {
        self.words.get(&word.to_lowercase()).copied().unwrap_or(0)
    }

    #[wasm_bindgen(getter)]
    pub fn unique(&self) -> usize {
        self.words.len()
    }
}

#[wasm_bindgen]
pub fn parse_number(s: &str) -> Result<f64, JsError> {
    s.trim().parse::<f64>().map_err(|e| JsError::new(&format!("не число: {e}")))
}

// Выполняется один раз при загрузке модуля.
#[wasm_bindgen(start)]
fn start() {
    log("модуль загружен");
}
```

Что делает каждый атрибут:

- `#[wasm_bindgen]` на функции экспортирует её. `&str` на входе: сгенерированный JavaScript сам закодирует строку в UTF-8 и скопирует в память модуля. `String` на выходе: JavaScript получит обычную строку, а память в Wasm освободится.
- На структуре и блоке `impl` он создаёт класс JavaScript. `constructor` превращает `new` в `new Counter()`, `getter` — в свойство `c.unique`.
- `Result<T, JsError>` в JavaScript превращается в исключение `Error` с вашим сообщением. Паника в Wasm тоже прерывает вызов, но сообщение по умолчанию теряется (см. ниже).
- `extern "C"` с `#[wasm_bindgen]` импортирует функцию JavaScript. Для всего API браузера есть готовые привязки: крейты `js-sys` (встроенные объекты JavaScript) и `web-sys` (DOM, `fetch`, `canvas`).
- `#[wasm_bindgen(start)]` вызывается при инициализации модуля.

## Сборка и подключение

```text
cargo install wasm-pack
wasm-pack build --target web
```

В папке `pkg/` появятся `words_bg.wasm`, `words.js` с клеевым кодом и `words.d.ts` с типами для TypeScript. Подключение на странице:

```javascript
import init, { greet, Counter, parse_number } from "./pkg/words.js";

await init(); // загружает .wasm, вызывает start(): в консоли «модуль загружен»
console.log(greet("мир")); // Привет, мир!

const c = new Counter();
c.add_text("Rust и Wasm и JS");
console.log(c.count("и"), c.unique); // 2 4
c.free(); // освободить память структуры в Wasm

try {
  parse_number("abc");
} catch (e) {
  console.log(e.message); // не число: invalid float literal
}
```

`c.free()` важен. Объект `Counter` живёт в памяти Wasm, а JavaScript держит только его номер. Сборщик мусора JavaScript о памяти Wasm не знает. С флагом `--weak-refs` `wasm-bindgen` регистрирует такие объекты в `FinalizationRegistry` и освобождает их, когда JavaScript-объект собран. Но момент сборки не определён, поэтому для больших структур явный `free()` надёжнее.

`--target web` даёт ES-модуль для браузера. Для сборщиков вроде Vite и webpack есть `--target bundler`, для Node.js — `--target nodejs`.

## Паника и отладка

По умолчанию паника в Wasm выглядит в консоли как `RuntimeError: unreachable`, без сообщения. Крейт `console_error_panic_hook` перенаправляет сообщение паники в `console.error`:

<!-- editorial: ignore-reason нужны крейты wasm-bindgen и console_error_panic_hook и среда Wasm -->

```rust,ignore
#[wasm_bindgen(start)]
fn start() {
    console_error_panic_hook::set_once();
}
```

Тесты, которым нужен браузер или Node.js, запускают через `wasm-bindgen-test` и `wasm-pack test --node` или `--headless --chrome`. Логику, не трогающую JavaScript (как подсчёт слов в `Counter`), проще тестировать обычным `cargo test`, для этого и нужен `rlib`.

## Стоимость границы

Каждый вызов через `wasm-bindgen` со строкой копирует её и перекодирует из UTF-16 JavaScript в UTF-8 Rust. Для одного вызова на нажатие кнопки это незаметно. А для миллиона вызовов в цикле граница становится узким местом. Передавайте данные крупными порциями: один вызов с массивом вместо тысячи вызовов с числом. Типизированные массивы (`&[f32]`, `Vec<u8>`) копируются одним блоком.

## Типичные ошибки

Не вызывать `free()` у долгоживущих объектов, созданных в цикле. Память Wasm растёт, хотя JavaScript-объекты уже недоступны.

Ждать, что Rust-код будет быстрее JavaScript на любой задаче. Короткие функции с частыми вызовами через границу часто медленнее, чем тот же код на JavaScript. Выигрыш появляется на объёмных вычислениях внутри Wasm.

Использовать `std::time::Instant::now()` или `std::thread` в `wasm32-unknown-unknown`. Они компилируются, но паникуют при вызове. Для времени есть `js_sys::Date::now()` или `web_sys::Performance`.

## Упражнения

1. Добавьте в `Counter` метод `top(n: usize) -> Vec<String>`, возвращающий самые частые слова, и посмотрите на тип в `words.d.ts`.
2. Импортируйте `window.alert` через `extern "C"` и вызовите его из Rust.
3. Используя `web-sys`, найдите на странице элемент `<textarea>` и подсчитайте слова в нём при каждом вводе.

## Источники

- [The wasm-bindgen Guide](https://wasm-bindgen.github.io/wasm-bindgen/)
- [Документация крейта wasm-bindgen](https://docs.rs/wasm-bindgen)
- [Документация крейта web-sys](https://docs.rs/web-sys)
- [wasm-pack](https://github.com/drager/wasm-pack)
