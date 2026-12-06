---
id: from-java-and-csharp
type: guide
title: "Rust для программистов на Java и C#"
status: review
---

# Rust для программистов на Java и C#

В Java и C# почти всё — объект в куче, на который указывают ссылки, а память освобождает сборщик мусора. В Rust значение по умолчанию лежит там, где его объявили (на стеке, в поле, в векторе), у него один владелец, и освобождается оно в момент, когда владелец выходит из области видимости. Из этого следует главная перемена в проектировании: граф объектов, которые ссылаются друг на друга, в Rust строят иначе, а иерархии классов заменяют трейтами и перечислениями.

## Соответствие понятий

| Java / C# | Rust | Где читать |
|---|---|---|
| `class` | `struct` и `impl` | [«Структуры»](../../05-DATA-STRUCTURES/01-structs.md), [«Методы и блоки impl»](../../05-DATA-STRUCTURES/02-methods-and-impl.md) |
| `interface` | трейт | [«Трейты»](../../07-GENERICS-AND-TRAITS/02-traits.md) |
| методы по умолчанию в интерфейсах | методы по умолчанию в трейтах | [«Трейты»](../../07-GENERICS-AND-TRAITS/02-traits.md) |
| наследование классов | композиция, трейты, `enum` | [«Трейт-объекты и dyn»](../../07-GENERICS-AND-TRAITS/07-trait-objects.md), [«Перечисления»](../../05-DATA-STRUCTURES/03-enums.md) |
| `abstract class` с общими полями | структура с общими полями плюс трейт для различающегося поведения | [«Проектирование API»](../../15-SOFTWARE-ARCHITECTURE/02-api-design.md) |
| `null` | `Option<T>` | [«Option вместо null»](../../05-DATA-STRUCTURES/04-option.md) |
| исключения | `Result<T, E>`; паника для ошибок программиста | [«Result и оператор ?»](../../06-ERROR-HANDLING/02-result-and-question-mark.md) |
| `try-with-resources` / `using` | `Drop` | [«Drop и RAII»](../../04-OWNERSHIP-SYSTEM/09-drop-and-raii.md) |
| `equals` / `hashCode` / `Equals` / `GetHashCode` | `#[derive(PartialEq, Eq, Hash)]` | [«Стандартные трейты: Debug, Clone, PartialEq, Ord, Hash, Default»](../../07-GENERICS-AND-TRAITS/04-standard-traits.md) |
| `toString()` / `ToString()` | трейт `Display` | [«Стандартные трейты: Debug, Clone, PartialEq, Ord, Hash, Default»](../../07-GENERICS-AND-TRAITS/04-standard-traits.md) |
| `Comparable` / `IComparable` | `PartialOrd`, `Ord` | [«Стандартные трейты: Debug, Clone, PartialEq, Ord, Hash, Default»](../../07-GENERICS-AND-TRAITS/04-standard-traits.md) |
| обобщения (стирание в Java, реифицированные в C#) | обобщённые типы, мономорфизация | [«Обобщённые типы»](../../07-GENERICS-AND-TRAITS/01-generics.md), [«Мономорфизация и динамическая диспетчеризация»](../../09-MEMORY-AND-INTERNALS/03-monomorphization-and-dispatch.md) |
| Stream API / LINQ | итераторы | [«Итераторы»](../../05-DATA-STRUCTURES/10-iterators.md) |
| `final` / `readonly` | неизменяемость по умолчанию, `mut` по запросу | [«Переменные, изменяемость и затенение»](../../03-RUST-FUNDAMENTALS/01-variables-and-mutability.md) |
| `record` | `struct` с `#[derive(...)]` | [«Структуры»](../../05-DATA-STRUCTURES/01-structs.md) |
| `sealed` иерархии и `switch` по типам | `enum` и `match` | [«Сопоставление с образцом: match, if let, let else»](../../05-DATA-STRUCTURES/05-pattern-matching.md) |
| `synchronized`, `lock` | `Mutex<T>`: данные внутри замка | [«Mutex, RwLock и Arc»](../../10-CONCURRENCY-AND-ASYNC/04-shared-state.md) |
| `CompletableFuture`, `Task`, `async`/`await` | `Future`, `async`/`await`, среда выполнения Tokio | [«Основы async/await»](../../10-CONCURRENCY-AND-ASYNC/08-async-basics.md) |
| Maven, Gradle, NuGet | Cargo | [«Пакеты, крейты и модули»](../../12-CARGO-AND-ECOSYSTEM/01-packages-and-crates.md) |
| JUnit, xUnit | `cargo test` | [«Модульные тесты»](../../13-TESTING-AND-QUALITY/01-unit-tests.md) |
| пакеты и пространства имён | модули | [«Модули, пути и видимость»](../../03-RUST-FUNDAMENTALS/09-modules-and-paths.md) |

## Интерфейс и несколько реализаций

Код, который в Java был бы интерфейсом `Shape` и двумя классами:

```rust
use std::f64::consts::PI;

trait Shape {
    fn area(&self) -> f64;
    fn name(&self) -> String {
        String::from("shape")
    }
}

struct Circle { r: f64 }
struct Rect { w: f64, h: f64 }

impl Shape for Circle {
    fn area(&self) -> f64 { PI * self.r * self.r }
    fn name(&self) -> String { format!("circle r={}", self.r) }
}

impl Shape for Rect {
    fn area(&self) -> f64 { self.w * self.h }
}

fn main() {
    let shapes: Vec<Box<dyn Shape>> = vec![Box::new(Circle { r: 1.0 }), Box::new(Rect { w: 2.0, h: 3.0 })];
    for s in &shapes {
        println!("{}: {:.2}", s.name(), s.area());
    }
}
```

```output
circle r=1: 3.14
shape: 6.00
```

`Box<dyn Shape>` — ближайший аналог ссылки на интерфейс: значение в куче и вызов через таблицу виртуальных методов. Если набор фигур известен заранее, в Rust чаще пишут `enum Shape { Circle { r: f64 }, Rect { w: f64, h: f64 } }` и `match`: компилятор проверит, что каждый вариант обработан, как `switch` по `sealed`-иерархии.

## Равенство и хеширование одной строкой

То, что в Java требует переопределить `equals` и `hashCode` (и не забыть одно из двух), в Rust выводится автоматически и всегда согласовано:

```rust
use std::collections::HashSet;

#[derive(Debug, Clone, PartialEq, Eq, Hash)]
struct UserId {
    tenant: String,
    id: u64,
}

fn main() {
    let mut seen = HashSet::new();
    seen.insert(UserId { tenant: "acme".into(), id: 7 });
    let again = UserId { tenant: "acme".into(), id: 7 };
    println!("{}", seen.contains(&again));
}
```

```output
true
```

## Что будет непривычно

### Объекты, которые ссылаются друг на друга

Двусвязный список, дерево с указателем на родителя, граф «заказ ↔ клиент» в Java пишутся без раздумий. В Rust у значения один владелец, а ссылки не могут образовать цикл без `Rc` и `Weak`. Обычно лучше хранить объекты в `Vec` и ссылаться на них индексами или идентификаторами — это быстрее и проще отлаживать. См. [«Rc и Arc: разделяемое владение»](../../08-ADVANCED-FEATURES/02-rc-and-arc.md) и [«Данные и кэш процессора»](../../14-PERFORMANCE/03-data-oriented-design.md).

### Нет `null`, нет исключений

Отсутствие значения — `Option`, ошибка — `Result`, и оба видны в типе. `NullPointerException` и неожиданное непроверяемое исключение перестают быть классом ошибок, но каждый вызов, который может не сработать, нужно явно обработать или пробросить через `?`.

### Будущие значения ленивы

`Task` в C# и `CompletableFuture` в Java начинают выполняться сразу после создания. `Future` в Rust ничего не делает, пока его не ждут через `.await` или не отдали среде выполнения через `tokio::spawn`. Вызов `async fn` без `.await` — частая ошибка; компилятор предупреждает о ней.

### Сборщика мусора нет, но и ручного `free` нет

Память освобождается в `Drop` владельца, детерминированно. Финализаторов, пауз сборщика и настройки кучи нет. Взамен компилятор требует, чтобы ссылка не пережила значение.

## Чего ждать по скорости

Хорошо прогретая JVM или CLR на долгих вычислениях часто близка к Rust по скорости. Заметная разница обычно в другом: в памяти (нет заголовков объектов и запаса кучи под сборщик), во времени запуска и в отсутствии пауз сборщика. Для задач, чувствительных к задержкам, это и есть причина переходить. Измеряйте до решения: [«Сначала измерить: профилирование»](../../14-PERFORMANCE/01-measure-first.md).

## Куда дальше

- Как спроектировать API без наследования: [«Проектирование API»](../../15-SOFTWARE-ARCHITECTURE/02-api-design.md), [«Проектирование через типы: newtype и недопустимые состояния»](../../05-DATA-STRUCTURES/12-type-driven-design.md).
- Серверная разработка: [«Tokio на практике»](../../10-CONCURRENCY-AND-ASYNC/10-tokio.md), [«HTTP-сервис на axum»](../../16-SPECIALIZATIONS/backend/02-http-with-axum.md).
- Вызов Rust из JVM или .NET через C-интерфейс: [«Rust в Python (PyO3), Node.js и других языках»](../../11-UNSAFE-AND-FFI/08-rust-from-other-languages.md).
