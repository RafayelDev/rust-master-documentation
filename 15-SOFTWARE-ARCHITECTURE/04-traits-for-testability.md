---
id: traits-for-testability
type: lesson
title: "Трейты для подмены зависимостей и тестов"
level: intermediate
status: review
prerequisites: [traits, trait-objects, unit-tests, interior-mutability]
edition: 2024
---

# Трейты для подмены зависимостей и тестов

Код, который сам читает текущее время, ходит в базу данных и отправляет письма, трудно тестировать: тест зависит от часов, сети и состояния сервера. Решение — описать внешнюю зависимость трейтом и передать реализацию снаружи. В рабочей программе это настоящие часы и SMTP-клиент, в тесте — подставные реализации, которые возвращают нужное время и записывают отправленные письма.

## Что вы узнаете

- Выделять внешние зависимости в трейты.
- Выбирать между обобщённым параметром и `dyn Trait`.
- Писать подставные реализации для тестов без сторонних библиотек.
- Не превращать каждую функцию в трейт.

## Пример: напоминания о счетах

```rust
use std::cell::RefCell;

#[derive(Debug, Clone, Copy, PartialEq, PartialOrd)]
struct Date(u32); // день от начала эпохи, для простоты

trait Clock {
    fn today(&self) -> Date;
}

trait Notifier {
    fn send(&self, to: &str, text: &str) -> Result<(), String>;
}

struct Invoice {
    customer_email: String,
    due: Date,
    paid: bool,
}

struct Reminders<C, N> {
    clock: C,
    notifier: N,
}

impl<C: Clock, N: Notifier> Reminders<C, N> {
    /// Отправляет напоминания по просроченным неоплаченным счетам; возвращает число отправленных.
    fn run(&self, invoices: &[Invoice]) -> usize {
        let today = self.clock.today();
        invoices
            .iter()
            .filter(|i| !i.paid && i.due < today)
            .filter(|i| {
                let days = today.0 - i.due.0;
                self.notifier.send(&i.customer_email, &format!("счёт просрочен на {days} дн.")).is_ok()
            })
            .count()
    }
}

// Подставные реализации для теста.
struct FixedClock(Date);

impl Clock for FixedClock {
    fn today(&self) -> Date {
        self.0
    }
}

#[derive(Default)]
struct RecordingNotifier {
    sent: RefCell<Vec<(String, String)>>,
}

impl Notifier for RecordingNotifier {
    fn send(&self, to: &str, text: &str) -> Result<(), String> {
        self.sent.borrow_mut().push((to.to_string(), text.to_string()));
        Ok(())
    }
}

let invoices = vec![
    Invoice { customer_email: "a@example.com".into(), due: Date(100), paid: false },
    Invoice { customer_email: "b@example.com".into(), due: Date(100), paid: true },
    Invoice { customer_email: "c@example.com".into(), due: Date(120), paid: false },
];
let service = Reminders { clock: FixedClock(Date(110)), notifier: RecordingNotifier::default() };
let count = service.run(&invoices);

assert_eq!(count, 1);
println!("{:?}", service.notifier.sent.borrow());
```

```output
[("a@example.com", "счёт просрочен на 10 дн.")]
```

В тесте время зафиксировано, писем никто не получает, а `RecordingNotifier` позволяет проверить, кому и что было бы отправлено. `RefCell` нужен, потому что `send` принимает `&self`: так трейт удобнее для настоящих реализаций, которые обычно потокобезопасны и не требуют `&mut`.

Рабочая реализация `Clock` — это `struct SystemClock;` с `today()` на основе `SystemTime::now()`, а `Notifier` оборачивает SMTP-клиент или HTTP-API почтового сервиса.

## Обобщённый параметр или dyn

`Reminders<C, N>` использует обобщённые параметры: вызовы разрешаются при компиляции и встраиваются. Цена — параметры типа видны всем, кто хранит `Reminders`, и каждая комбинация реализаций компилируется отдельно.

Альтернатива — `Box<dyn Clock>` или `Arc<dyn Notifier + Send + Sync>`:

<!-- editorial: ignore-reason фрагмент показывает только объявление и использует трейты из предыдущего примера -->

```rust,ignore
struct Reminders {
    clock: Box<dyn Clock>,
    notifier: Arc<dyn Notifier + Send + Sync>,
}
```

Динамический вызов стоит одно косвенное обращение, что для отправки писем или запросов к базе несущественно. Зато тип проще, и реализацию можно выбрать во время выполнения по конфигурации. Обобщения выбирают для горячего кода, `dyn` — для зависимостей уровня приложения, где важнее простота сигнатур.

## Где проводить границу

Трейт нужен там, где код касается внешнего мира: время, случайные числа, файловая система, сеть, база данных, переменные окружения. Чистые функции (расчёт налога, разбор формата) тестируются напрямую, без трейтов.

Определяйте трейт со стороны того, кто его использует, и только с теми методами, которые ему нужны. Трейт `UserRepository` с двадцатью методами заставляет каждую подставную реализацию писать двадцать заглушек; `trait FindUser { fn find(&self, id: UserId) -> ... }` — одну.

Для больших трейтов есть крейт `mockall`, который генерирует подставные реализации с проверкой ожидаемых вызовов. Но если для теста нужен сложный мок, это часто признак, что трейт слишком широкий.

## Типичные ошибки

Делать трейт для каждого типа «на будущее». Трейт с единственной реализацией и без тестов, которые её подменяют, только добавляет код.

Вызывать `SystemTime::now()` или `rand::random()` прямо в бизнес-логике. Тест становится зависимым от времени и случайности и иногда падает.

Подменять в тестах то, что можно использовать по-настоящему. Временный каталог через `tempfile` надёжнее, чем подставная файловая система, а SQLite в памяти часто лучше мока базы данных.

## Упражнения

1. Добавьте в `Reminders` проверку, что по одному счёту не отправляется больше одного напоминания в день. Для этого понадобится хранилище отправленных напоминаний — тоже за трейтом.
2. Сделайте `FailingNotifier`, который возвращает ошибку для определённого адреса, и проверьте, что `run` считает только успешные отправки.
3. Перепишите `Reminders` на `Box<dyn Clock>` и `Box<dyn Notifier>` и сравните, как изменились сигнатуры и тест.

## Источники

- [The Rust Programming Language, 10.2. Traits](https://doc.rust-lang.org/book/ch10-02-traits.html)
- [The Rust Programming Language, 18.2. Using Trait Objects](https://doc.rust-lang.org/book/ch18-02-trait-objects.html)
- [The Rust Programming Language, 15.5. RefCell and the Interior Mutability Pattern](https://doc.rust-lang.org/book/ch15-05-interior-mutability.html)
- [Документация крейта mockall](https://docs.rs/mockall)
