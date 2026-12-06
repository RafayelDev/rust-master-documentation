---
id: tls-with-rustls
type: lesson
title: "TLS с rustls"
level: advanced
status: review
prerequisites: [tcp-and-udp, tokio, error-trait-and-conversion]
edition: 2024
---

# TLS с rustls

TLS шифрует TCP-соединение и доказывает клиенту, что на другой стороне именно тот сервер, к которому он обращался. `rustls` — реализация TLS 1.2 и 1.3 на Rust. Она не тянет OpenSSL, собирается без системных библиотек и по умолчанию не включает устаревшие алгоритмы. Её используют `reqwest`, `hyper`, `tonic`, `quinn` и многие серверы. В этом уроке вы откроете защищённое соединение вручную, увидите, как выглядит ошибка проверки сертификата, и настроите сервер.

## Что вы узнаете

- Понимать, что проверяет TLS-клиент и зачем нужно имя сервера.
- Подключаться к серверу по TLS поверх `TcpStream`.
- Поднимать TLS-сервер на Tokio с сертификатом и ключом из PEM-файлов.
- Выбирать криптографический провайдер и корневые сертификаты.

## Что проверяет клиент

При рукопожатии сервер присылает цепочку сертификатов. Клиент проверяет три вещи. Первая: цепочка подписана удостоверяющим центром из списка доверенных корней. Вторая: срок действия сертификата не истёк. Третья: в сертификате указано имя, к которому клиент подключался. Без третьей проверки любой обладатель настоящего сертификата на свой домен мог бы выдать себя за ваш банк. Поэтому `rustls` требует имя сервера (`ServerName`) при создании соединения и сам отправляет его серверу в расширении SNI.

## Клиент

```toml
[dependencies]
rustls = { version = "0.23", default-features = false, features = ["ring", "std", "tls12"] }
webpki-roots = "1"
```

<!-- editorial: ignore-reason обращается к внешнему серверу по сети; собран и запущен с rustls 0.23.47 и webpki-roots 1.0.12, вывод приведён ниже -->

```rust,ignore
use std::io::{Read, Write};
use std::net::TcpStream;
use std::sync::Arc;

fn main() -> Result<(), Box<dyn std::error::Error>> {
    // Корневые сертификаты из пакета Mozilla, встроенного в крейт webpki-roots.
    let roots = rustls::RootCertStore::from_iter(webpki_roots::TLS_SERVER_ROOTS.iter().cloned());
    let config = rustls::ClientConfig::builder()
        .with_root_certificates(roots)
        .with_no_client_auth();

    let host = "www.rust-lang.org";
    let server_name = host.try_into()?; // имя, которое должно быть в сертификате
    let conn = rustls::ClientConnection::new(Arc::new(config), server_name)?;
    let sock = TcpStream::connect((host, 443))?;
    let mut tls = rustls::StreamOwned::new(conn, sock);

    // Рукопожатие происходит при первой записи.
    write!(tls, "GET / HTTP/1.1\r\nHost: {host}\r\nConnection: close\r\n\r\n")?;
    let mut response = Vec::new();
    tls.read_to_end(&mut response)?;

    let text = String::from_utf8_lossy(&response);
    println!("{}", text.lines().next().unwrap_or_default());
    println!("{:?}", tls.conn.protocol_version());
    println!("{:?}", tls.conn.negotiated_cipher_suite().map(|s| s.suite()));
    Ok(())
}
```

Вывод при запуске 6 декабря 2026 года:

```text
HTTP/1.1 301 Moved Permanently
Some(TLSv1_3)
Some(TLS13_AES_128_GCM_SHA256)
```

`StreamOwned` объединяет состояние TLS и сокет в один объект, реализующий `Read` и `Write`. Код, работающий с потоком, не знает, что данные шифруются. Набор шифров и версию протокола выбирают клиент и сервер при рукопожатии, у другого сервера они могут быть другими.

Если заменить имя в `server_name` на `"example.com"`, а подключаться к прежнему адресу, рукопожатие провалится. Вот вывод того же запуска (список имён сокращён):

```text
Error: Custom { kind: InvalidData, error: InvalidCertificate(NotValidForNameContext { expected: DnsName("example.com"), presented: ["DnsName(\"*.github.com\")", ...] }) }
```

Сервер `www.rust-lang.org` в этот момент отдавал сертификат хостинга с другими именами, а клиент ждал `example.com`. Ошибка возникает до отправки первого байта запроса.

## Сервер на Tokio

Серверу нужны сертификат и закрытый ключ. Для локальной разработки их выпускают инструментом `mkcert` или крейтом `rcgen`, в продакшене — через Let's Encrypt.

<!-- editorial: ignore-reason нужны крейты tokio, tokio-rustls и rustls с возможностью ring, а также файлы cert.pem и key.pem; типы проверены cargo check с tokio-rustls 0.26.6 и rustls 0.23.47 -->

```rust,ignore
use std::sync::Arc;
use rustls::pki_types::{CertificateDer, PrivateKeyDer, pem::PemObject};
use tokio::io::{AsyncReadExt, AsyncWriteExt};
use tokio::net::TcpListener;
use tokio_rustls::TlsAcceptor;

#[tokio::main]
async fn main() -> Result<(), Box<dyn std::error::Error>> {
    let certs = CertificateDer::pem_file_iter("cert.pem")?.collect::<Result<Vec<_>, _>>()?;
    let key = PrivateKeyDer::from_pem_file("key.pem")?;
    let config = rustls::ServerConfig::builder()
        .with_no_client_auth()
        .with_single_cert(certs, key)?;
    let acceptor = TlsAcceptor::from(Arc::new(config));

    let listener = TcpListener::bind("127.0.0.1:8443").await?;
    loop {
        let (tcp, _) = listener.accept().await?;
        let acceptor = acceptor.clone();
        tokio::spawn(async move {
            // Рукопожатие внутри задачи: медленный клиент не задерживает accept.
            let Ok(mut tls) = acceptor.accept(tcp).await else { return };
            let mut buf = [0u8; 1024];
            if let Ok(n) = tls.read(&mut buf).await {
                let _ = tls.write_all(&buf[..n]).await;
            }
        });
    }
}
```

`TlsAcceptor` превращает принятый `TcpStream` в `TlsStream`, который реализует `AsyncRead` и `AsyncWrite`. Дальше с ним работают как с обычным сокетом Tokio. Чтобы сервер говорил HTTP/2, в `config.alpn_protocols` добавляют `b"h2"`. Для взаимной аутентификации (mTLS), когда сервер проверяет и сертификат клиента, вместо `with_no_client_auth` используют `with_client_cert_verifier`.

## Провайдер и корни

`rustls` не содержит собственной криптографии. Её даёт провайдер: `aws-lc-rs` (возможность по умолчанию) или `ring`. `aws-lc-rs` поддерживает больше алгоритмов, включая постквантовый обмен ключами, но для сборки ему нужны CMake и компилятор C. `ring` проще собирается. Если включены оба, провайдер нужно выбрать явно через `CryptoProvider::install_default`.

Корневые сертификаты можно взять из двух мест. `webpki-roots` встраивает список Mozilla в программу: работает одинаково везде, но обновляется только вместе с зависимостью. `rustls-platform-verifier` использует хранилище операционной системы и учитывает корпоративные сертификаты, которые администратор добавил в систему.

## Типичные ошибки

Отключать проверку сертификата, чтобы «заработало» с самоподписанным сертификатом. В `rustls` для этого нужно специально реализовать `ServerCertVerifier`, и такой код рано или поздно попадает в продакшен. Вместо этого добавьте свой корневой сертификат в `RootCertStore` или используйте `mkcert`.

Подключаться по IP-адресу и передавать в `ServerName` тот же IP. Публичные сертификаты почти никогда не выписывают на IP. Передавайте доменное имя, даже если сокет открыт по адресу.

Делать рукопожатие в цикле `accept`, а не в отдельной задаче. Один медленный клиент останавливает приём всех остальных.

## Упражнения

1. Запустите клиента для `rust-lang.org` без `www` и посмотрите, какой статус вернёт сервер.
2. Выпустите сертификат для `localhost` через `rcgen` или `mkcert`, запустите сервер из урока и подключитесь к нему клиентом, добавив свой корень в `RootCertStore`.
3. Включите в сервере ALPN с `h2` и `http/1.1` и выведите, какой протокол выбрал клиент (`alpn_protocol()`).

## Источники

- [Документация крейта rustls](https://docs.rs/rustls)
- [Документация крейта tokio-rustls](https://docs.rs/tokio-rustls)
- [RFC 8446: TLS 1.3](https://www.rfc-editor.org/rfc/rfc8446)
- [Документация крейта webpki-roots](https://docs.rs/webpki-roots)
- [Документация крейта rustls-platform-verifier](https://docs.rs/rustls-platform-verifier)
