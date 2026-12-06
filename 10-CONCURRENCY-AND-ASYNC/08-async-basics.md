---
id: async-basics
type: lesson
title: "Основы async/await"
level: intermediate
status: review
prerequisites: [threads, closures, traits]
edition: 2024
---

# Основы async/await

Сервер, который держит десять тысяч соединений, большую часть времени ждёт: данных из сети, ответа базы, таймера. Поток на каждое соединение — это десять тысяч стеков и переключений ядра. Асинхронный код позволяет одному потоку вести много задач: пока одна ждёт, выполняется другая. В Rust для этого есть `async fn` и `.await`, а запускает задачи внешняя библиотека — асинхронная среда выполнения.

## Что вы узнаете

- Что возвращает `async fn` и почему без `.await` ничего не происходит.
- Чем асинхронная конкурентность отличается от параллельности потоков.
- Как запустить асинхронный код через среду выполнения Tokio.
- Когда асинхронный код не нужен.

## async fn возвращает Future

```rust
use std::future::Future;
use std::pin::pin;
use std::sync::Arc;
use std::task::{Context, Poll, Wake, Waker};

struct NoopWaker;
impl Wake for NoopWaker {
    fn wake(self: Arc<Self>) {}
}

fn block_on<F: Future>(fut: F) -> F::Output {
    let waker = Waker::from(Arc::new(NoopWaker));
    let mut cx = Context::from_waker(&waker);
    let mut fut = pin!(fut);
    loop {
        if let Poll::Ready(v) = fut.as_mut().poll(&mut cx) {
            return v;
        }
    }
}

async fn fetch_price(item: &str) -> u32 {
    println!("запрос цены {item}");
    item.len() as u32 * 10
}

async fn total() -> u32 {
    let a = fetch_price("чай").await;
    let b = fetch_price("кофе").await;
    a + b
}

let fut = total();
println!("футура создана");
println!("итого {}", block_on(fut));
```

```output
футура создана
запрос цены чай
запрос цены кофе
итого 140
```

Вызов `total()` не выполняет тело функции: он возвращает значение, реализующее `Future<Output = u32>`. Строка «футура создана» печатается раньше любого запроса. Тело начинает работать, только когда кто-то опрашивает футуру; здесь это делает простейший `block_on`, а в реальном коде — среда выполнения. Как устроены `poll` и `Waker`, разобрано в уроке [«Future и исполнители»](09-futures-and-executors.md).

`.await` внутри `async fn` означает «дождаться результата этой футуры, а пока его нет, отдать управление». Компилятор превращает функцию в конечный автомат, где каждое `.await` — точка, в которой выполнение может приостановиться.

## Конкурентность с Tokio

Последовательные `.await` выполняются один за другим. Чтобы ждать нескольких операций одновременно, их объединяют или запускают как отдельные задачи:

```toml
[dependencies]
tokio = { version = "1", features = ["full"] }
```

<!-- editorial: ignore-reason пример использует внешний крейт tokio, проверка компилирует блоки без зависимостей -->
```rust,ignore
use std::time::{Duration, Instant};
use tokio::time::sleep;

async fn fetch(name: &str, ms: u64) -> String {
    sleep(Duration::from_millis(ms)).await;
    format!("{name} готов")
}

#[tokio::main]
async fn main() {
    let start = Instant::now();
    let a = fetch("профиль", 300).await;
    let b = fetch("заказы", 300).await;
    println!("{a}, {b}: {:?}", start.elapsed()); // около 600 мс

    let start = Instant::now();
    let (a, b) = tokio::join!(fetch("профиль", 300), fetch("заказы", 300));
    println!("{a}, {b}: {:?}", start.elapsed()); // около 300 мс

    let handle = tokio::spawn(async { fetch("отчёт", 100).await });
    println!("{}", handle.await.unwrap());
}
```

- `#[tokio::main]` создаёт среду выполнения и запускает в ней `main`.
- `tokio::time::sleep(...).await` не блокирует поток: пока одна футура спит, другая работает.
- `tokio::join!` опрашивает несколько футур в одной задаче, пока все не завершатся.
- `tokio::spawn` запускает независимую задачу, которую среда может выполнять на любом из своих потоков; результат получают через `JoinHandle`.

## Конкурентность и параллельность

Потоки дают параллельность: код буквально выполняется на нескольких ядрах одновременно. Асинхронность даёт конкурентность: много задач продвигаются, чередуясь. Многопоточная среда Tokio совмещает оба подхода, распределяя задачи по потокам. Но выигрыш async — в ожидании, а не в вычислениях: тяжёлый расчёт внутри `async fn` займёт поток и остановит все задачи на нём.

## Когда async не нужен

Для утилиты, которая читает файл и считает статистику, или для расчётной программы асинхронность добавит сложности без пользы. Async оправдан, когда программа много ждёт ввода-вывода одновременно: сетевые серверы, клиенты с сотнями запросов, прокси. Если соединений десятки, потоки проще и работают не хуже.

## Типичные ошибки

Вызвать `async fn` и забыть `.await`. Компилятор предупредит, что футура не используется (`unused_must_use`), но код скомпилируется, и функция не выполнится.

Вызывать в асинхронном коде блокирующие функции: `std::thread::sleep`, синхронное чтение файла, тяжёлые вычисления. Они останавливают поток среды выполнения; используйте асинхронные аналоги или `spawn_blocking`.

Писать `async` везде «на будущее». Асинхронный код заражает: вызывающим функциям тоже придётся стать асинхронными.

## Упражнения

1. Запустите пример с Tokio и сравните время последовательных `.await` и `join!`.
2. Замените в `fetch` асинхронный `sleep` на `std::thread::sleep` и объясните, почему `join!` перестал ускорять выполнение.
3. Запустите через `tokio::spawn` десять задач и соберите их результаты в вектор.

## Источники

- [The Rust Programming Language, 17. Fundamentals of Asynchronous Programming](https://doc.rust-lang.org/book/ch17-00-async-await.html)
- [Asynchronous Programming in Rust](https://rust-lang.github.io/async-book/)
- [Tokio Tutorial](https://tokio.rs/tokio/tutorial)
- [`std::future::Future`](https://doc.rust-lang.org/std/future/trait.Future.html)
