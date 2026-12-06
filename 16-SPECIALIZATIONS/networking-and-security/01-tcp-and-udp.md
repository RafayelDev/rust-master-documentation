---
id: tcp-and-udp
type: lesson
title: "TCP и UDP"
level: intermediate
status: review
prerequisites: [threads, result-and-question-mark, strings]
edition: 2024
---

# TCP и UDP

Модуль `std::net` даёт сокеты TCP и UDP без внешних крейтов. TCP — надёжный упорядоченный поток байтов между двумя сторонами. UDP — отдельные датаграммы без гарантий доставки и порядка. HTTP, базы данных, SSH работают поверх TCP, а DNS, игры, видеозвонки и QUIC — поверх UDP. В этом уроке вы напишете сервер и клиент для обоих протоколов и разберёте ошибку, которую делает почти каждый, кто впервые работает с TCP.

## Что вы узнаете

- Писать TCP-сервер и клиент на `std::net`.
- Понимать, что TCP передаёт поток, а не сообщения, и как делить его на сообщения.
- Отправлять и принимать датаграммы UDP.
- Настраивать таймауты и знать, когда переходить на асинхронный ввод-вывод.

## TCP: сервер и клиент

Сервер переводит каждую полученную строку в верхний регистр. Каждое соединение обрабатывается в своём потоке:

```rust
use std::io::{BufRead, BufReader, Write};
use std::net::{TcpListener, TcpStream};
use std::thread;

fn handle(stream: TcpStream) -> std::io::Result<()> {
    let mut writer = stream.try_clone()?; // вторая ручка того же сокета для записи
    for line in BufReader::new(stream).lines() {
        writeln!(writer, "{}", line?.to_uppercase())?;
    }
    Ok(()) // клиент закрыл соединение
}

fn main() -> std::io::Result<()> {
    let listener = TcpListener::bind("127.0.0.1:0")?; // порт 0: свободный порт выберет ОС
    let addr = listener.local_addr()?;
    thread::spawn(move || {
        for stream in listener.incoming() {
            match stream {
                Ok(stream) => {
                    thread::spawn(move || handle(stream));
                }
                Err(e) => eprintln!("ошибка accept: {e}"),
            }
        }
    });

    let mut client = TcpStream::connect(addr)?;
    client.write_all(b"hello\nrust ")?; // одна запись — полторы строки
    client.write_all(b"net\n")?;

    let mut reader = BufReader::new(client);
    let mut reply = String::new();
    for _ in 0..2 {
        reply.clear();
        reader.read_line(&mut reply)?;
        print!("{reply}");
    }
    Ok(())
}
```

```output
HELLO
RUST NET
```

Клиент сделал две записи, а сервер получил две строки, но границы не совпадают: первая запись содержала полторы строки. TCP не хранит границы вызовов `write`. Отправитель может склеить несколько записей в один сегмент, сеть может разрезать одну запись на части, и `read` на другой стороне вернёт столько байтов, сколько пришло к этому моменту. Поэтому любой протокол поверх TCP задаёт свои границы сообщений. Самые частые способы:

- разделитель, как здесь `\n` (так устроены SMTP, Redis и заголовки HTTP);
- префикс длины: 4 байта с длиной, затем сообщение (так устроены многие бинарные протоколы);
- формат с собственной структурой, например HTTP-тело с `Content-Length`.

Для чтения префикса длины удобен `read_exact`: он ждёт, пока придёт ровно столько байтов, сколько нужно, или возвращает ошибку `UnexpectedEof`.

## UDP: датаграммы

```rust
use std::net::UdpSocket;

fn main() -> std::io::Result<()> {
    let server = UdpSocket::bind("127.0.0.1:0")?;
    let client = UdpSocket::bind("127.0.0.1:0")?;
    let server_addr = server.local_addr()?;

    client.send_to(b"ping 1", server_addr)?;
    client.send_to(b"ping 2", server_addr)?;

    let mut buf = [0u8; 1500];
    for _ in 0..2 {
        let (n, from) = server.recv_from(&mut buf)?; // одна датаграмма за вызов
        let msg = String::from_utf8_lossy(&buf[..n]).replace("ping", "pong");
        server.send_to(msg.as_bytes(), from)?;
    }
    for _ in 0..2 {
        let n = client.recv(&mut buf)?;
        println!("{}", String::from_utf8_lossy(&buf[..n]));
    }
    Ok(())
}
```

```output
pong 1
pong 2
```

У UDP границы сохраняются: один `send_to` — один `recv_from`. Если буфер меньше датаграммы, лишние байты отбрасываются. Соединения нет, поэтому сервер узнаёт адрес отправителя из `recv_from` и отвечает на него. Через петлевой интерфейс датаграммы доходят надёжно. В настоящей сети они теряются, дублируются и приходят не по порядку, и протокол поверх UDP должен это учитывать: номера пакетов, повторы, подтверждения. Если всё это нужно, скорее всего нужен TCP или QUIC (крейт `quinn`).

Размер датаграммы держите в пределах примерно 1200–1400 байтов. Более крупные дробятся на уровне IP, и потеря любого фрагмента теряет всю датаграмму.

## Таймауты и настройки сокета

По умолчанию `read` ждёт данных вечно. Сервер, который не ограничивает время, может держать тысячи потоков на зависших клиентах:

<!-- editorial: ignore-reason фрагмент внутри handle из примера выше; показывает настройку сокета, а не программу целиком -->

```rust,ignore
use std::time::Duration;

stream.set_read_timeout(Some(Duration::from_secs(30)))?; // read вернёт WouldBlock или TimedOut
stream.set_write_timeout(Some(Duration::from_secs(30)))?;
stream.set_nodelay(true)?; // отключить алгоритм Нейгла для коротких интерактивных сообщений
```

Алгоритм Нейгла копит мелкие записи, чтобы отправить их одним пакетом. Для интерактивных протоколов (игры, RPC с маленькими запросами) это добавляет задержку, и его отключают. Ещё один способ уменьшить число мелких пакетов — оборачивать запись в `BufWriter` и вызывать `flush` после целого сообщения. Опций, которых нет в `std` (`SO_REUSEPORT`, размеры буферов, keepalive), даёт крейт `socket2`.

## Когда переходить на async

Поток на соединение прост и хорошо работает для десятков и сотен клиентов. Каждый поток занимает память под стек, и на десятках тысяч одновременных соединений это становится узким местом. Тогда сервер переписывают на Tokio: `tokio::net::TcpListener` и `TcpStream` устроены так же, только методы асинхронные (урок про Tokio). Протокол, границы сообщений и таймауты остаются теми же.

## Типичные ошибки

Считать, что один `read` возвращает одно сообщение отправителя. На локальной машине это часто совпадает, и ошибка проявляется только в настоящей сети под нагрузкой.

Вызывать `read` с буфером и использовать весь буфер вместо первых `n` байтов, которые вернул вызов.

Слушать на `0.0.0.0`, когда сервис нужен только локально. Такой сервер доступен из сети. Для локальных сервисов используйте `127.0.0.1`.

Не обрабатывать ошибку `accept` и завершать весь сервер из-за одного неудачного клиента. Ошибки отдельных соединений логируйте и продолжайте работу.

## Упражнения

1. Переделайте TCP-пример на префикс длины: `u32` в порядке big-endian, затем байты сообщения. Используйте `read_exact`.
2. Добавьте серверу таймаут чтения 5 секунд и проверьте, что зависший клиент отключается.
3. Напишите UDP-клиент, который повторяет запрос до трёх раз, если ответ не пришёл за 500 мс (`set_read_timeout`).

## Источники

- [Документация std::net](https://doc.rust-lang.org/std/net/index.html)
- [The Rust Programming Language: Building a Multithreaded Web Server](https://doc.rust-lang.org/book/ch21-00-final-project-a-web-server.html)
- [Документация крейта socket2](https://docs.rs/socket2)
- [RFC 9293: Transmission Control Protocol](https://www.rfc-editor.org/rfc/rfc9293)
- [RFC 768: User Datagram Protocol](https://www.rfc-editor.org/rfc/rfc768)
