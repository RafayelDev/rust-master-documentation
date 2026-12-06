---
id: project-http-server
type: project
title: "Project: a multithreaded HTTP server"
level: intermediate
status: review
prerequisites: [tcp-and-udp, threads, message-passing, shared-state, drop-and-raii]
edition: 2024
source_hash: "1665178ce248"
---

# Project: a multithreaded HTTP server

You'll write an HTTP/1.1 static file server on `std::net` and threads, without `tokio` or `hyper`. Ready-made frameworks hide exactly what you'll do by hand here: parse a request out of a byte stream, limit resources per connection, hand work to a thread pool, and shut down cleanly. After this project the `axum` lesson reads like a description of things you already know.

## What you will build

A `serve` program serves files from a directory:

```text
$ serve --root ./public --port 8080 --threads 4
listening on http://127.0.0.1:8080 (4 workers)
GET /index.html 200 1543 B 0.4 ms
GET /missing 404 9 B 0.1 ms
GET /../secret.txt 403 9 B 0.1 ms
^C
shutting down: waiting for 2 active connections
```

Behavior:

- `GET` and `HEAD` for files inside `--root`; a directory serves its `index.html`;
- `Content-Type` by extension (`html`, `css`, `js`, `png`, `svg`, `json`, everything else `application/octet-stream`);
- `404` for a missing file, `403` for a path outside the root, `405` for other methods, `400` for an unparseable request;
- keep-alive: several requests on one connection;
- on Ctrl+C the server stops accepting connections and waits for the current ones to finish.

## Requirements

Lessons: ["TCP and UDP"](../../16-SPECIALIZATIONS/networking-and-security/01-tcp-and-udp.en.md), ["Threads"](../../10-CONCURRENCY-AND-ASYNC/01-threads.en.md), ["Channels"](../../10-CONCURRENCY-AND-ASYNC/03-message-passing.en.md), ["Mutex, RwLock and Arc"](../../10-CONCURRENCY-AND-ASYNC/04-shared-state.en.md), ["Drop and RAII"](../../04-OWNERSHIP-SYSTEM/09-drop-and-raii.en.md), ["Files, directories and processes"](../../16-SPECIALIZATIONS/systems/02-files-and-processes.en.md), ["Integration tests"](../../13-TESTING-AND-QUALITY/02-integration-tests.en.md).

Crates: only `std` for the server. `ctrlc` is fine for handling Ctrl+C. `ureq` in `dev-dependencies` is handy for tests. Specification: RFC 9112 (HTTP/1.1 message syntax).

## Milestones

### 1. One request, one thread

`TcpListener::bind`, a loop over `incoming()`, and for each connection read the request line and headers up to an empty line with `BufReader::read_line`, then answer `200` with the body `hello`.

Done when: `curl -v http://127.0.0.1:8080/` gets `hello`, and the `curl` output shows a correct `Content-Length` and `HTTP/1.1 200 OK`.

### 2. Parsing a request

A `Request { method, path, version, headers }` type and a parse function that takes an `impl BufRead` and returns `Result<Request, ParseError>`. Limit the request line length (8 KiB) and the number of headers (100): without a limit a client can make the server read into memory forever. Header names are compared case-insensitively.

Done when: unit tests on `&[u8]` cover a valid request, a request without the final empty line, a line that's too long, and a header without a colon.

### 3. Files and path safety

Decode `%20` and similar sequences, cut off the query string after `?`, join the path to the root. Canonicalize the result (`fs::canonicalize`) and check that it starts with the canonicalized root. A string check for `..` isn't enough: there's `%2e%2e`, symbolic links, and backslashes on Windows.

Done when: a test for `GET /../Cargo.toml` and `GET /%2e%2e/Cargo.toml` gets `403`, and files with a space and Cyrillic letters in the name are served.

### 4. Thread pool

`ThreadPool::new(n)` creates `n` threads that take jobs from an `mpsc::Receiver` wrapped in `Arc<Mutex<_>>`. `execute(f)` sends a closure into the channel. `Drop` for the pool closes the sender and calls `join` on each thread. A thread whose handler panicked must not shrink the pool: catch the panic with `catch_unwind` or restart the thread.

Done when: 1000 requests from `oha -n 1000 -c 50` or `ab -n 1000 -c 50` are handled, and a request that panics in the handler (make one for the test) doesn't lower the throughput of the ones that follow.

### 5. Keep-alive and timeouts

Handle requests on one connection in a loop until the client sends `Connection: close` or closes the connection. Set `set_read_timeout` (say, 5 seconds): otherwise an idle connection occupies a pool thread forever.

Done when: `curl` with two URLs in one command uses one connection (visible as `Re-using existing connection` in `-v`), and `nc 127.0.0.1 8080` with no input gets closed after 5 seconds.

### 6. Graceful shutdown

On Ctrl+C set an `AtomicBool`, stop accepting connections, and let the pool finish through `Drop`. `accept` blocks the thread, so either put the listener into non-blocking mode with a short sleep, or wake it by connecting to yourself.

Done when: Ctrl+C during a long file download waits for it to finish, and new connections after the signal are refused.

### 7. Extras

- `Range` requests (`206 Partial Content`) for video.
- Caching: `Last-Modified` and `If-Modified-Since` → `304`.
- Compare with the same program on `tokio` and `axum` by lines of code and by `oha` results at 10,000 concurrent connections.

## How to check the result

- `cargo test`: unit tests for parsing and integration tests that start the server on port `0` (the system picks a free one) and make requests with a client.
- `curl -I` shows the correct `Content-Type` and `Content-Length` for each file type.
- A load of `oha -z 30s -c 100` produces no errors and no growth in process memory.
- The tests for escaping the root pass on Windows too (`GET /..%5cCargo.toml`).

## Sources

- [The Rust Programming Language, chapter 21: Final Project: Building a Multithreaded Web Server](https://doc.rust-lang.org/book/ch21-00-final-project-a-web-server.html)
- [RFC 9112: HTTP/1.1](https://www.rfc-editor.org/rfc/rfc9112)
- [`std::net::TcpStream::set_read_timeout` documentation](https://doc.rust-lang.org/std/net/struct.TcpStream.html#method.set_read_timeout)
- [`std::fs::canonicalize` documentation](https://doc.rust-lang.org/std/fs/fn.canonicalize.html)
