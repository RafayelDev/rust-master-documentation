---
id: futures-and-executors
type: lesson
title: "Future и исполнители"
level: advanced
status: review
prerequisites: [async-basics, pin-and-self-referential, rc-and-arc]
edition: 2024
---

# Future и исполнители

`async fn` превращается в значение, реализующее трейт `Future` с одним методом `poll`. Сам по себе `Future` ничего не делает: его должен опрашивать исполнитель (executor), а будить — `Waker`, когда появляется смысл опросить снова. В этом уроке вы реализуете `Future` вручную и напишете исполнитель на стандартной библиотеке, чтобы увидеть, что делает Tokio под капотом.

## Что вы узнаете

- Контракт `Future::poll`: `Poll::Ready` и `Poll::Pending`.
- Роль `Context` и `Waker` и почему без пробуждения задача зависнет.
- Как устроен простейший исполнитель с очередью задач.
- Во что компилятор превращает `async fn`.

## Трейт Future

<!-- editorial: ignore-reason определение трейта из стандартной библиотеки приведено для чтения, его нельзя объявить повторно -->
```rust,ignore
pub trait Future {
    type Output;
    fn poll(self: Pin<&mut Self>, cx: &mut Context<'_>) -> Poll<Self::Output>;
}
```

`poll` возвращает `Poll::Ready(значение)`, если результат готов, или `Poll::Pending`, если нет. Возвращая `Pending`, футура обязана позаботиться, чтобы `cx.waker()` был вызван, когда появится прогресс: пришли данные, сработал таймер. Иначе исполнитель никогда больше её не опросит.

## Своя футура и свой исполнитель

```rust
use std::future::Future;
use std::pin::Pin;
use std::sync::mpsc::{sync_channel, SyncSender};
use std::sync::{Arc, Mutex};
use std::task::{Context, Poll, Wake, Waker};

struct Countdown {
    name: &'static str,
    left: u32,
}

impl Future for Countdown {
    type Output = &'static str;

    fn poll(mut self: Pin<&mut Self>, cx: &mut Context<'_>) -> Poll<&'static str> {
        if self.left == 0 {
            return Poll::Ready(self.name);
        }
        println!("{}: осталось {}", self.name, self.left);
        self.left -= 1;
        cx.waker().wake_by_ref();
        Poll::Pending
    }
}

type BoxFuture = Pin<Box<dyn Future<Output = ()> + Send>>;

struct Task {
    future: Mutex<Option<BoxFuture>>,
    queue: SyncSender<Arc<Task>>,
}

impl Wake for Task {
    fn wake(self: Arc<Self>) {
        let queue = self.queue.clone();
        queue.send(self).unwrap();
    }
}

fn run(futures: Vec<BoxFuture>) {
    let (tx, rx) = sync_channel::<Arc<Task>>(64);
    for future in futures {
        let task = Task { future: Mutex::new(Some(future)), queue: tx.clone() };
        tx.send(Arc::new(task)).unwrap();
    }
    drop(tx);

    while let Ok(task) = rx.recv() {
        let mut slot = task.future.lock().unwrap();
        if let Some(mut future) = slot.take() {
            let waker = Waker::from(Arc::clone(&task));
            let mut cx = Context::from_waker(&waker);
            if future.as_mut().poll(&mut cx).is_pending() {
                *slot = Some(future);
            }
        }
    }
}

run(vec![
    Box::pin(async {
        let name = Countdown { name: "A", left: 2 }.await;
        println!("{name} готов");
    }),
    Box::pin(async {
        let name = Countdown { name: "B", left: 1 }.await;
        println!("{name} готов");
    }),
]);
println!("очередь пуста");
```

```output
A: осталось 2
B: осталось 1
A: осталось 1
B готов
A готов
очередь пуста
```

Как это работает:

- Задача (`Task`) хранит футуру и отправитель общей очереди. `Waker::from(Arc<Task>)` создаёт пробуждающий объект из любого типа, реализующего трейт `Wake`.
- Исполнитель берёт задачу из очереди и опрашивает её футуру. Если та вернула `Pending`, футура кладётся обратно в задачу и ждёт пробуждения.
- `Countdown` будит себя сразу (`wake_by_ref`), и задача снова попадает в конец очереди. Поэтому задачи A и B чередуются: это и есть конкурентность в одном потоке.
- Когда все задачи завершены, исчезают последние отправители, `recv` возвращает ошибку, и цикл заканчивается.

Настоящая футура не будит себя сразу. Сетевой сокет регистрирует `Waker` в реакторе (epoll, kqueue, IOCP), и тот вызывает `wake`, когда операционная система сообщит о готовности данных. Именно это и добавляет Tokio к схеме выше: реактор ввода-вывода, таймеры и пул потоков.

## Во что превращается async fn

Компилятор строит из `async fn` перечисление-автомат: по варианту на каждую точку `.await`, с полями для локальных переменных, которые живут через эту точку. `poll` автомата продвигает его до следующего `.await`, на котором вложенная футура вернула `Pending`. Если локальная переменная заимствует другую локальную переменную через `.await`, автомат становится самоссылающимся, поэтому `poll` требует `Pin` (см. урок [«Pin и самоссылающиеся типы»](../08-ADVANCED-FEATURES/09-pin-and-self-referential.md)).

## Типичные ошибки

Возвращать `Poll::Pending`, не сохранив и не вызвав `Waker`. Задача повиснет навсегда, и никакой ошибки не будет.

Блокировать поток внутри `poll`. `poll` должен возвращаться быстро; ожидание выражается через `Pending` и пробуждение.

Писать свой исполнитель для продакшена. Пример выше учебный: у него нет реактора, таймеров и защиты от голодания. Используйте Tokio, smol или async-std.

## Упражнения

1. Добавьте третью задачу с `left: 3` и предскажите порядок вывода до запуска.
2. Измените `Countdown` так, чтобы он не вызывал `wake_by_ref`, и объясните, что произойдёт.
3. Напишите футуру `Timer`, которая запускает поток со `sleep` и вызывает сохранённый `Waker` по окончании.

## Источники

- [`std::future::Future`](https://doc.rust-lang.org/std/future/trait.Future.html)
- [`std::task::Wake`](https://doc.rust-lang.org/std/task/trait.Wake.html)
- [The Rust Programming Language, 17.5. Digging Into the Traits for Async](https://doc.rust-lang.org/book/ch17-05-traits-for-async.html)
- [Tokio Tutorial: Async in depth](https://tokio.rs/tokio/tutorial/async)
