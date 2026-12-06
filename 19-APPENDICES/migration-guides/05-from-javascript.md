---
id: from-javascript
type: guide
title: "Rust для программистов на JavaScript и TypeScript"
status: review
---

# Rust для программистов на JavaScript и TypeScript

Если вы пишете на TypeScript, система типов Rust покажется знакомой по духу: объединения, сужение типа проверкой, обобщения, строгий режим. Разница в том, что типы Rust существуют и во время выполнения, ничего не стирается, `any` нет. Другая половина различий — память: в JavaScript объекты разделяются по ссылке, и их освобождает сборщик мусора, в Rust у каждого значения один владелец.

## Соответствие понятий

| JavaScript / TypeScript | Rust | Где читать |
|---|---|---|
| `npm`, `package.json`, `package-lock.json` | Cargo, `Cargo.toml`, `Cargo.lock` | [«Пакеты, крейты и модули»](../../12-CARGO-AND-ECOSYSTEM/01-packages-and-crates.md) |
| `number` | `i32`, `u64`, `f64` и другие числовые типы | [«Скалярные типы: числа, bool, char»](../../03-RUST-FUNDAMENTALS/02-scalar-types.md) |
| `string` | `String` и `&str` | [«Строки: String, &str и UTF-8»](../../05-DATA-STRUCTURES/06-strings.md) |
| `Array` | `Vec<T>` | [«Вектор Vec<T>»](../../05-DATA-STRUCTURES/07-vec.md) |
| `Map`, `Set`, объект как словарь | `HashMap`, `HashSet` | [«HashMap и BTreeMap»](../../05-DATA-STRUCTURES/08-hashmap-and-btreemap.md) |
| `undefined`, `null`, `?.` | `Option<T>`, `?`, `map`, `and_then` | [«Option вместо null»](../../05-DATA-STRUCTURES/04-option.md) |
| `throw`, `try`/`catch` | `Result<T, E>` и `?` | [«Result и оператор ?»](../../06-ERROR-HANDLING/02-result-and-question-mark.md) |
| `interface` (структурная типизация) | трейт (номинальная: реализация объявляется) | [«Трейты»](../../07-GENERICS-AND-TRAITS/02-traits.md) |
| объединения с полем-признаком | `enum` с данными | [«Перечисления»](../../05-DATA-STRUCTURES/03-enums.md) |
| `switch` с проверкой `never` | `match`: полнота проверяется всегда | [«Сопоставление с образцом: match, if let, let else»](../../05-DATA-STRUCTURES/05-pattern-matching.md) |
| `map`, `filter`, `reduce` | итераторы: ленивые, заканчиваются `collect`, `sum`, `fold` | [«Итераторы»](../../05-DATA-STRUCTURES/10-iterators.md) |
| стрелочные функции | замыкания | [«Замыкания»](../../05-DATA-STRUCTURES/11-closures.md) |
| `Promise`, `async`/`await` | `Future`, `async`/`await` с Tokio | [«Основы async/await»](../../10-CONCURRENCY-AND-ASYNC/08-async-basics.md) |
| Node.js, цикл событий | Tokio | [«Tokio на практике»](../../10-CONCURRENCY-AND-ASYNC/10-tokio.md) |
| `JSON.parse` / `JSON.stringify` | `serde_json` | [«Сериализация с serde»](../../16-SPECIALIZATIONS/backend/01-serde.md) |
| Jest, Vitest | `cargo test` | [«Модульные тесты»](../../13-TESTING-AND-QUALITY/01-unit-tests.md) |
| ESLint, Prettier | `clippy`, `rustfmt` | [«Линты Clippy и собственные правила проекта»](../../13-TESTING-AND-QUALITY/07-clippy-lints.md) |

## Объединение типов и `match`

TypeScript:

```ts
type Event =
  | { kind: "click"; x: number; y: number }
  | { kind: "key"; code: string }
  | { kind: "resize"; width: number; height: number };

function describe(e: Event): string {
  switch (e.kind) {
    case "click": return `click at ${e.x},${e.y}`;
    case "key": return `key ${e.code}`;
    case "resize": return `resize to ${e.width}x${e.height}`;
  }
}
```

Rust:

```rust
enum Event {
    Click { x: i32, y: i32 },
    Key { code: String },
    Resize { width: u32, height: u32 },
}

fn describe(e: &Event) -> String {
    match e {
        Event::Click { x, y } => format!("click at {x},{y}"),
        Event::Key { code } => format!("key {code}"),
        Event::Resize { width, height } => format!("resize to {width}x{height}"),
    }
}

fn main() {
    let events = [
        Event::Click { x: 10, y: 20 },
        Event::Key { code: "Enter".into() },
        Event::Resize { width: 800, height: 600 },
    ];
    for e in &events {
        println!("{}", describe(e));
    }
}
```

```output
click at 10,20
key Enter
resize to 800x600
```

Поле-признак не нужно: вариант перечисления сам является признаком. Если добавить вариант и забыть его в `match`, программа не скомпилируется.

## Итераторы ленивы

`array.map(f)` в JavaScript сразу создаёт новый массив. Итератор в Rust ничего не вычисляет, пока результат не потребуют:

```rust
fn main() {
    let prices = [120, 45, 300, 80];
    let total: i32 = prices.iter().filter(|&&p| p >= 80).map(|p| p * 2).sum();
    let doubled: Vec<i32> = prices.iter().map(|p| p * 2).collect();
    println!("{total} {doubled:?}");
}
```

```output
1000 [240, 90, 600, 160]
```

Без `sum` или `collect` цепочка `map` не выполнится вообще, и компилятор предупредит о неиспользованном итераторе. Зато промежуточных массивов нет.

## Что будет непривычно

### Объекты не разделяются по ссылке молча

В JavaScript `const b = a` для объекта даёт вторую ссылку, и изменение через `b` видно через `a`. В Rust это перемещение: `a` больше недоступна. Чтобы два места читали одно значение, передайте ссылку `&a`; чтобы оба могли менять его, нужна явная конструкция вроде `Rc<RefCell<T>>`, и это обычно повод пересмотреть устройство программы. См. [«Правила владения»](../../04-OWNERSHIP-SYSTEM/02-ownership-rules.md).

### Чисел много

Один тип `number` (вещественное с двойной точностью) заменяется десятком типов. Индексы и длины — `usize`, деньги — целые в минимальных единицах (копейках, центах), а не `f64`. Смешивать типы без явного преобразования нельзя: `i32 + i64` не компилируется. См. [«Скалярные типы: числа, bool, char»](../../03-RUST-FUNDAMENTALS/02-scalar-types.md).

### `Future` ленивые и требуют среды выполнения

`Promise` начинает работу сразу после создания, а в Node.js цикл событий уже запущен. В Rust `Future` ничего не делает, пока его не ждут, а среда выполнения подключается явно: `#[tokio::main]` над `main`. См. [«Future и исполнители»](../../10-CONCURRENCY-AND-ASYNC/09-futures-and-executors.md).

### Структурной типизации нет

В TypeScript объект подходит к интерфейсу, если у него есть нужные поля. В Rust тип реализует трейт, только если это написано: `impl Display for User`. Взамен нет случайных совпадений, и можно реализовать трейт для типа, который вы не писали.

## Rust рядом с JavaScript

Rust не обязательно заменяет JavaScript. Два частых сочетания:

- WebAssembly в браузере: горячая часть на Rust, интерфейс на JavaScript. См. [«Основы WebAssembly»](../../16-SPECIALIZATIONS/webassembly/01-wasm-basics.md), [«wasm-bindgen и JavaScript»](../../16-SPECIALIZATIONS/webassembly/02-wasm-bindgen.md) и проект [«Проект: «Жизнь» Конвея в браузере на Wasm»](../../18-PRACTICE/projects/07-project-wasm-life.md).
- Нативный модуль для Node.js через `napi-rs`, по той же схеме, что расширение для Python в [«Rust в Python (PyO3), Node.js и других языках»](../../11-UNSAFE-AND-FFI/08-rust-from-other-languages.md).

Многие инструменты экосистемы JavaScript уже написаны на Rust: сборщики Rspack и Rolldown, компилятор SWC, линтер Oxc, Biome.

## Куда дальше

- Серверная разработка, если вы пишете на Node.js: [«Tokio на практике»](../../10-CONCURRENCY-AND-ASYNC/10-tokio.md), [«HTTP-сервис на axum»](../../16-SPECIALIZATIONS/backend/02-http-with-axum.md), [«Сериализация с serde»](../../16-SPECIALIZATIONS/backend/01-serde.md).
- Маршрут «WebAssembly» в [дорожной карте](../../00-FOUNDATION/roadmap/README.md).
- Работа со строками, которая отличается от JavaScript сильнее всего: [«Строки: String, &str и UTF-8»](../../05-DATA-STRUCTURES/06-strings.md).
