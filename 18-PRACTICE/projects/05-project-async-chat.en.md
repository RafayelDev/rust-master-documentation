---
id: project-async-chat
type: project
title: "Project: an async chat with Tokio"
level: advanced
status: review
prerequisites: [async-basics, tokio, async-patterns, message-passing, observability-with-tracing]
edition: 2024
source_hash: "01a797ea726f"
---

# Project: an async chat with Tokio

You'll write a text chat server with rooms: clients connect over TCP, pick a name, join a room and see everyone else's messages. One server holds thousands of connections on a handful of threads. Almost all the difficulty here is in the architecture, not the `async` syntax. Who owns the state? How do you deliver a message to a hundred recipients, what do you do about a slow client, and how do you stop all of it without losing anything?

## What you will build

A `chatd` server and a line-based protocol. `nc` or `telnet` can serve as the client:

```text
$ nc 127.0.0.1 7878
* welcome! choose a name with /nick <name>
/nick ferris
* you are ferris
/join rust
* ferris joined #rust (3 users)
hi everyone
<ferris> hi everyone
<alice> hi!
/quit
* bye
```

Commands: `/nick <name>`, `/join <room>`, `/list` (rooms and how many people are in them), `/who` (people in the room), `/quit`. A line without `/` is a message to the current room.

Server requirements:

- names are unique; a taken name gives an error;
- a line longer than 1 KiB is rejected, and the connection stays open;
- a client that doesn't read its messages doesn't slow down the others: if its queue overflows, the server disconnects it;
- on Ctrl+C every client gets `* server shutting down` and the connections close.

## Requirements

Lessons: ["async/await basics"](../../10-CONCURRENCY-AND-ASYNC/08-async-basics.en.md), ["Futures and executors"](../../10-CONCURRENCY-AND-ASYNC/09-futures-and-executors.en.md), ["Tokio in practice"](../../10-CONCURRENCY-AND-ASYNC/10-tokio.en.md), ["Cancellation, timeouts, select and backpressure"](../../10-CONCURRENCY-AND-ASYNC/11-async-patterns.en.md), ["Channels"](../../10-CONCURRENCY-AND-ASYNC/03-message-passing.en.md), ["Mutex, RwLock and Arc"](../../10-CONCURRENCY-AND-ASYNC/04-shared-state.en.md), ["Logging and tracing with tracing"](../../16-SPECIALIZATIONS/backend/04-observability-with-tracing.en.md).

Crates: `tokio` (with the `full` feature or `rt-multi-thread`, `net`, `io-util`, `sync`, `macros`, `signal`), `tokio-util` (`LinesCodec`), `futures`, `tracing` and `tracing-subscriber`. `tokio::test` is enough for tests.

## Milestones

### 1. Echo server

A `TcpListener` from `tokio`, `tokio::spawn` per connection, `Framed<TcpStream, LinesCodec>` for reading lines. The server echoes each line back. Limit the line length with `LinesCodec::new_with_max_length`.

Done when: ten `nc` sessions at once get their echoes, and a 2 KiB line gives an error without crashing the server.

### 2. One shared room

All clients in one room. Use `tokio::sync::broadcast`: each client subscribes and, in `tokio::select!`, waits for either a line from the socket or a message from the channel. Think about whether a client should see its own message, and make the choice explicit.

Done when: a message from one `nc` shows up for the others, and a client disconnecting doesn't break delivery.

### 3. Server state

Names and rooms. There are two approaches; pick one and describe the choice in the README:

- `Arc<Mutex<State>>` (from `std`, if the lock isn't held across `.await`) with a `HashMap<String, Room>`;
- a separate task as the owner of the state; clients send it commands over `mpsc` and get replies through `oneshot` (the actor model).

Done when: `/nick`, `/join`, `/list`, `/who` work, two clients can't take the same name, and an empty room is removed.

### 4. Slow clients

A `broadcast` that overflows returns `RecvError::Lagged` to the receiver. Decide: skip messages with a warning or disconnect the client. The alternative is a bounded `mpsc` of your own per client with `try_send`: if the queue is full, the client is disconnected.

Done when: a test client that connected and doesn't read gets disconnected by the server, and the other clients keep receiving messages without delay. Check it with an integration test.

### 5. Shutdown and observability

`tokio::signal::ctrl_c()` in the main `select!` loop next to `accept`. Send a stop signal to the tasks with `tokio_util::sync::CancellationToken` or `watch`, and wait for them with a `JoinSet`. Add `tracing`: an event on connect, disconnect and name change, a `span` with the client address for each connection.

Done when: on Ctrl+C every client gets a goodbye line and the process exits within a second. The logs show which client each event belongs to.

### 6. Load

Write a load client on `tokio`: N connections, each sending a message every 100 ms. Measure delivery latency (put the send time into the message text).

Done when: 5000 connections stay up on one server, and the median latency and the 99th percentile are written down in the README together with the machine you measured on.

### 7. Extras

- History: the last 50 messages of a room for a new member.
- TLS with `tokio-rustls` (see the lesson ["TLS with rustls"](../../16-SPECIALIZATIONS/networking-and-security/02-tls-with-rustls.en.md)).
- A WebSocket front end on `axum` over the same state.

## How to check the result

- `cargo test`: integration tests start the server on port `0` in the same program and connect several `TcpStream` clients. Check delivery, name uniqueness, disconnecting a slow client, and shutdown.
- `tokio-console` (with `console-subscriber`) under load shows no tasks hanging without a wake-up for more than a few seconds, apart from waiting on a socket.
- The load client from milestone 6 runs on 5000 connections for a minute without errors, and server memory after all clients disconnect returns to the starting level, give or take allocator buffers.

## Sources

- [Tokio tutorial](https://tokio.rs/tokio/tutorial)
- [`tokio::sync::broadcast` documentation](https://docs.rs/tokio/latest/tokio/sync/broadcast/index.html)
- [`tokio_util::codec::LinesCodec` documentation](https://docs.rs/tokio-util/latest/tokio_util/codec/struct.LinesCodec.html)
- [The chat.rs example from the Tokio repository](https://github.com/tokio-rs/tokio/blob/master/examples/chat.rs)
