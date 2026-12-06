---
id: 00-foundation/roadmap
type: guide
title: "Learning routes"
status: review
source_hash: "e60a523d1b70"
---

# Learning routes

A route is a list of chapters and lessons put together for one goal. Every route starts with the common core: without ownership, borrowing and error handling there is no point reading about async or embedded systems, because the compiler simply won't let you write the code. After the core, each route takes from the rest of the documentation only what its goal needs.

The lists below are built from the curriculum (`editorial/data/curriculum.toml`). An item without a link is marked "planned": the lesson is scheduled but not written yet.

## Choosing a route

If you already have a Python, JavaScript or Java program that is limited by speed, take "Speeding up an existing program". It doesn't ask you to rewrite everything: you find the bottleneck with a profiler, move it to Rust and plug it back in.

If you write services, pick backend development. Command-line tools, system programs and data stores belong to "System tools and CLI". Microcontrollers have their own route: a different standard library, no heap by default, and their own tooling.

Routes overlap. The lesson on measuring performance appears in three of them, and that is not repetition: each route needs it at its own point. Skip lessons you have already done.

## Common core

The required base for every route. It takes longer than any specialization, and that's expected: chapters 03–07 are the language itself.

<!-- editorial:begin track:core -->
1. [Introduction](../../01-INTRODUCTION/README.en.md)
2. [Development environment](../../02-DEVELOPMENT-ENVIRONMENT/README.en.md)
3. [Rust fundamentals](../../03-RUST-FUNDAMENTALS/README.en.md)
4. [The ownership system](../../04-OWNERSHIP-SYSTEM/README.en.md)
5. [Data structures](../../05-DATA-STRUCTURES/README.en.md)
6. [Error handling](../../06-ERROR-HANDLING/README.en.md)
7. [Generics and traits](../../07-GENERICS-AND-TRAITS/README.en.md)
8. [Exercises: fundamentals](../../18-PRACTICE/exercises/01-exercises-fundamentals.en.md)
9. [Exercises: ownership and borrowing](../../18-PRACTICE/exercises/02-exercises-ownership.en.md)
10. [Project: a file search tool](../../18-PRACTICE/projects/01-project-text-search.en.md)
<!-- editorial:end track:core -->

## Speeding up an existing program

Goal: rewrite a slow part of a Python, JavaScript or Java program in Rust and plug it back in. Measure first, rewrite second: without a profiler it is easy to spend a week on code that took two percent of the run time.

<!-- editorial:begin track:speed -->
1. [Measure first: profiling](../../14-PERFORMANCE/01-measure-first.en.md)
2. [Rewriting a hot path in Rust: a method](../../14-PERFORMANCE/07-rewriting-hot-paths.en.md)
3. [Zero-cost abstractions in practice](../../09-MEMORY-AND-INTERNALS/02-zero-cost-abstractions.en.md)
4. [Memory layout: size, alignment, repr](../../09-MEMORY-AND-INTERNALS/01-memory-layout.en.md)
5. [Fewer allocations](../../14-PERFORMANCE/02-fewer-allocations.en.md)
6. [Iterators, loops and auto-vectorization](../../14-PERFORMANCE/04-iterators-and-vectorization.en.md)
7. [Data parallelism with Rayon](../../10-CONCURRENCY-AND-ASYNC/07-rayon.en.md)
8. [Rust from Python (PyO3), Node.js and other languages](../../11-UNSAFE-AND-FFI/08-rust-from-other-languages.en.md)
9. [LTO, codegen-units and PGO](../../14-PERFORMANCE/06-release-optimizations.en.md)
10. [Benchmarks with criterion](../../13-TESTING-AND-QUALITY/06-benchmarks.en.md)
11. [Project: speed up a Python module with PyO3](../../18-PRACTICE/projects/06-project-python-extension.en.md)
12. [Migrating a codebase to Rust incrementally](../../15-SOFTWARE-ARCHITECTURE/07-incremental-migration.en.md)
<!-- editorial:end track:speed -->

## Backend development

Goal: build and maintain HTTP services. The route goes through threads and async to a concrete stack (Tokio, axum, sqlx) and ends with architecture.

<!-- editorial:begin track:backend -->
1. [Cargo and the ecosystem](../../12-CARGO-AND-ECOSYSTEM/README.en.md)
2. [Testing and quality](../../13-TESTING-AND-QUALITY/README.en.md)
3. [Threads](../../10-CONCURRENCY-AND-ASYNC/01-threads.en.md)
4. [Mutex, RwLock and Arc](../../10-CONCURRENCY-AND-ASYNC/04-shared-state.en.md)
5. [Send and Sync](../../10-CONCURRENCY-AND-ASYNC/05-send-and-sync.en.md)
6. [async/await basics](../../10-CONCURRENCY-AND-ASYNC/08-async-basics.en.md)
7. [Tokio in practice](../../10-CONCURRENCY-AND-ASYNC/10-tokio.en.md)
8. [Cancellation, timeouts, select and backpressure](../../10-CONCURRENCY-AND-ASYNC/11-async-patterns.en.md)
9. [Backend development](../../16-SPECIALIZATIONS/backend/README.en.md)
10. [Project: an async chat with Tokio](../../18-PRACTICE/projects/05-project-async-chat.en.md)
11. [Software architecture](../../15-SOFTWARE-ARCHITECTURE/README.en.md)
<!-- editorial:end track:backend -->

## System tools and CLI

Goal: fast, reliable command-line tools and system programs. You will need to understand how Rust lays data out in memory and how to call operating system functions through FFI.

<!-- editorial:begin track:systems -->
1. [Cargo and the ecosystem](../../12-CARGO-AND-ECOSYSTEM/README.en.md)
2. [Testing and quality](../../13-TESTING-AND-QUALITY/README.en.md)
3. [Systems programming and CLI](../../16-SPECIALIZATIONS/systems/README.en.md)
4. [Memory and internals](../../09-MEMORY-AND-INTERNALS/README.en.md)
5. [Unsafe code and FFI](../../11-UNSAFE-AND-FFI/README.en.md)
6. [Project: a key-value store](../../18-PRACTICE/projects/03-project-key-value-store.en.md)
<!-- editorial:end track:systems -->

## Game development

Goal: games and interactive graphics. The main topic of this route is data layout: a game loop processes thousands of objects per frame, and how they sit in memory has a visible effect on the frame rate.

<!-- editorial:begin track:gamedev -->
1. [Advanced features](../../08-ADVANCED-FEATURES/README.en.md)
2. [Data and the CPU cache](../../14-PERFORMANCE/03-data-oriented-design.en.md)
3. [Measure first: profiling](../../14-PERFORMANCE/01-measure-first.en.md)
4. [Game development](../../16-SPECIALIZATIONS/game-development/README.en.md)
5. [Project: Conway's Game of Life in the browser with Wasm](../../18-PRACTICE/projects/07-project-wasm-life.en.md)
<!-- editorial:end track:gamedev -->

## Embedded systems

Goal: program microcontrollers without an operating system. You will need the chapters on memory and unsafe code: device registers are accessed through raw pointers.

<!-- editorial:begin track:embedded -->
1. [Memory and internals](../../09-MEMORY-AND-INTERNALS/README.en.md)
2. [Unsafe code and FFI](../../11-UNSAFE-AND-FFI/README.en.md)
3. [Cross-compilation](../../12-CARGO-AND-ECOSYSTEM/10-cross-compilation.en.md)
4. [Embedded systems](../../16-SPECIALIZATIONS/embedded/README.en.md)
5. [Project: blinking an LED on a microcontroller](../../18-PRACTICE/projects/08-project-embedded-blink.en.md)
<!-- editorial:end track:embedded -->

## WebAssembly

Goal: run Rust code in the browser and in WASI runtimes. A short route with one twist: the size of the output file matters here, so it includes the lesson on binary size.

<!-- editorial:begin track:wasm -->
1. [Cargo and the ecosystem](../../12-CARGO-AND-ECOSYSTEM/README.en.md)
2. [WebAssembly](../../16-SPECIALIZATIONS/webassembly/README.en.md)
3. [Binary size](../../14-PERFORMANCE/08-binary-size.en.md)
4. [Project: Conway's Game of Life in the browser with Wasm](../../18-PRACTICE/projects/07-project-wasm-life.en.md)
<!-- editorial:end track:wasm -->

## Data and machine learning

Goal: process large datasets and plug Rust into Python pipelines. The route overlaps a lot with speeding up programs, but adds parallel processing and libraries for tables and arrays.

<!-- editorial:begin track:data -->
1. [Data parallelism with Rayon](../../10-CONCURRENCY-AND-ASYNC/07-rayon.en.md)
2. [Measure first: profiling](../../14-PERFORMANCE/01-measure-first.en.md)
3. [Data and the CPU cache](../../14-PERFORMANCE/03-data-oriented-design.en.md)
4. [Rust from Python (PyO3), Node.js and other languages](../../11-UNSAFE-AND-FFI/08-rust-from-other-languages.en.md)
5. [Data and machine learning](../../16-SPECIALIZATIONS/data-and-ml/README.en.md)
6. [High-performance computing](../../16-SPECIALIZATIONS/high-performance/README.en.md)
7. [Project: speed up a Python module with PyO3](../../18-PRACTICE/projects/06-project-python-extension.en.md)
<!-- editorial:end track:data -->

## Networking and security

Goal: network services and security-sensitive software. Besides async and FFI, the route covers fuzzing and property testing: that is how you find inputs that break a protocol parser.

<!-- editorial:begin track:security -->
1. [Concurrency and async](../../10-CONCURRENCY-AND-ASYNC/README.en.md)
2. [Unsafe code and FFI](../../11-UNSAFE-AND-FFI/README.en.md)
3. [Fuzzing](../../13-TESTING-AND-QUALITY/05-fuzzing.en.md)
4. [Property testing with proptest](../../13-TESTING-AND-QUALITY/04-property-testing.en.md)
5. [Networking and security](../../16-SPECIALIZATIONS/networking-and-security/README.en.md)
6. [Project: a multithreaded HTTP server](../../18-PRACTICE/projects/04-project-http-server.en.md)
<!-- editorial:end track:security -->
