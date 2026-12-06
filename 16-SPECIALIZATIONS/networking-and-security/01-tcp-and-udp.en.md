---
id: tcp-and-udp
type: lesson
title: "TCP and UDP"
level: intermediate
status: review
prerequisites: [threads, result-and-question-mark, strings]
edition: 2024
source_hash: "102491e68581"
---

# TCP and UDP

The `std::net` module provides TCP and UDP sockets without external crates. TCP is a reliable, ordered byte stream between two parties. UDP is separate datagrams with no delivery or ordering guarantees. HTTP, databases and SSH run on top of TCP, while DNS, games, video calls and QUIC run on top of UDP. In this lesson you'll write a server and a client for both protocols and look at the mistake almost everyone makes when working with TCP for the first time.

## What you will learn

- Write a TCP server and client with `std::net`.
- Understand that TCP carries a stream, not messages, and how to split it into messages.
- Send and receive UDP datagrams.
- Set timeouts and know when to move to asynchronous I/O.

## TCP: server and client

The server converts each received line to upper case. Each connection is handled in its own thread:

```rust
use std::io::{BufRead, BufReader, Write};
use std::net::{TcpListener, TcpStream};
use std::thread;

fn handle(stream: TcpStream) -> std::io::Result<()> {
    let mut writer = stream.try_clone()?; // a second handle to the same socket, for writing
    for line in BufReader::new(stream).lines() {
        writeln!(writer, "{}", line?.to_uppercase())?;
    }
    Ok(()) // the client closed the connection
}

fn main() -> std::io::Result<()> {
    let listener = TcpListener::bind("127.0.0.1:0")?; // port 0: the OS picks a free port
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
    client.write_all(b"hello\nrust ")?; // one write is a line and a half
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

The client made two writes, and the server received two lines, but the boundaries don't match: the first write contained a line and a half. TCP doesn't preserve the boundaries of `write` calls. The sender may merge several writes into one segment, the network may cut one write into pieces, and `read` on the other side returns as many bytes as have arrived by then. So every protocol on top of TCP defines its own message boundaries. The most common ways:

- a delimiter, like `\n` here (SMTP, Redis and HTTP headers work this way);
- a length prefix: 4 bytes of length, then the message (many binary protocols work this way);
- a format with its own structure, for example an HTTP body with `Content-Length`.

`read_exact` is handy for reading a length prefix: it waits until exactly the needed number of bytes arrives, or returns an `UnexpectedEof` error.

## UDP: datagrams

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
        let (n, from) = server.recv_from(&mut buf)?; // one datagram per call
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

UDP preserves boundaries: one `send_to` is one `recv_from`. If the buffer is smaller than the datagram, the extra bytes are discarded. There's no connection, so the server learns the sender's address from `recv_from` and replies to it. Over the loopback interface datagrams arrive reliably. On a real network they get lost, duplicated and reordered, and a protocol on top of UDP has to account for that: packet numbers, retries, acknowledgments. If you need all of that, you most likely need TCP or QUIC (the `quinn` crate).

Keep datagram size within roughly 1200–1400 bytes. Larger ones are fragmented at the IP level, and losing any fragment loses the whole datagram.

## Timeouts and socket settings

By default `read` waits for data forever. A server that doesn't limit time can end up holding thousands of threads on stuck clients:

<!-- editorial: ignore-reason a fragment inside handle from the example above; shows socket configuration rather than a whole program -->

```rust,ignore
use std::time::Duration;

stream.set_read_timeout(Some(Duration::from_secs(30)))?; // read returns WouldBlock or TimedOut
stream.set_write_timeout(Some(Duration::from_secs(30)))?;
stream.set_nodelay(true)?; // turn off Nagle's algorithm for short interactive messages
```

Nagle's algorithm collects small writes to send them in one packet. For interactive protocols (games, RPC with small requests) that adds latency, and it gets turned off. Another way to cut down on small packets is to wrap writes in a `BufWriter` and call `flush` after a whole message. Options missing from `std` (`SO_REUSEPORT`, buffer sizes, keepalive) come from the `socket2` crate.

## When to move to async

A thread per connection is simple and works well for tens and hundreds of clients. Each thread takes memory for its stack, and at tens of thousands of simultaneous connections that becomes the bottleneck. Then the server is rewritten with Tokio: `tokio::net::TcpListener` and `TcpStream` work the same way, only the methods are asynchronous (the Tokio lesson). The protocol, message boundaries and timeouts stay the same.

## Common mistakes

Assuming one `read` returns one message from the sender. On a local machine this often holds, and the bug shows up only on a real network under load.

Calling `read` with a buffer and using the whole buffer instead of the first `n` bytes the call returned.

Listening on `0.0.0.0` when the service is only needed locally. Such a server is reachable from the network. For local services use `127.0.0.1`.

Not handling an `accept` error and shutting down the whole server because of one failed client. Log errors from individual connections and keep running.

## Exercises

1. Rework the TCP example to use a length prefix: a big-endian `u32`, then the message bytes. Use `read_exact`.
2. Give the server a 5-second read timeout and check that a stuck client gets disconnected.
3. Write a UDP client that retries a request up to three times if no reply arrives within 500 ms (`set_read_timeout`).

## Sources

- [std::net documentation](https://doc.rust-lang.org/std/net/index.html)
- [The Rust Programming Language: Building a Multithreaded Web Server](https://doc.rust-lang.org/book/ch21-00-final-project-a-web-server.html)
- [socket2 crate documentation](https://docs.rs/socket2)
- [RFC 9293: Transmission Control Protocol](https://www.rfc-editor.org/rfc/rfc9293)
- [RFC 768: User Datagram Protocol](https://www.rfc-editor.org/rfc/rfc768)
