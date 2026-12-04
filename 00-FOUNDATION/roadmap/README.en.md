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
8. Exercises: fundamentals (planned)
9. [Exercises: ownership and borrowing](../../18-PRACTICE/exercises/02-exercises-ownership.en.md)
10. Project: a file search tool (planned)
<!-- editorial:end track:core -->

## Speeding up an existing program

Goal: rewrite a slow part of a Python, JavaScript or Java program in Rust and plug it back in. Measure first, rewrite second: without a profiler it is easy to spend a week on code that took two percent of the run time.

<!-- editorial:begin track:speed -->
1. Measure first: profiling (planned)
2. Rewriting a hot path in Rust: a method (planned)
3. Zero-cost abstractions in practice (planned)
4. Memory layout: size, alignment, repr (planned)
5. Fewer allocations (planned)
6. Iterators, loops and auto-vectorization (planned)
7. Data parallelism with Rayon (planned)
8. Rust from Python (PyO3), Node.js and other languages (planned)
9. LTO, codegen-units and PGO (planned)
10. Benchmarks with criterion (planned)
11. Project: speed up a Python module with PyO3 (planned)
12. Migrating a codebase to Rust incrementally (planned)
<!-- editorial:end track:speed -->

## Backend development

Goal: build and maintain HTTP services. The route goes through threads and async to a concrete stack (Tokio, axum, sqlx) and ends with architecture.

<!-- editorial:begin track:backend -->
1. [Cargo and the ecosystem](../../12-CARGO-AND-ECOSYSTEM/README.en.md)
2. [Testing and quality](../../13-TESTING-AND-QUALITY/README.en.md)
3. Threads (planned)
4. Mutex, RwLock and Arc (planned)
5. Send and Sync (planned)
6. async/await basics (planned)
7. Tokio in practice (planned)
8. Cancellation, timeouts, select and backpressure (planned)
9. [Backend development](../../16-SPECIALIZATIONS/backend/README.en.md)
10. Project: an async chat with Tokio (planned)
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
6. Project: a key-value store (planned)
<!-- editorial:end track:systems -->

## Game development

Goal: games and interactive graphics. The main topic of this route is data layout: a game loop processes thousands of objects per frame, and how they sit in memory has a visible effect on the frame rate.

<!-- editorial:begin track:gamedev -->
1. [Advanced features](../../08-ADVANCED-FEATURES/README.en.md)
2. Data and the CPU cache (planned)
3. Measure first: profiling (planned)
4. [Game development](../../16-SPECIALIZATIONS/game-development/README.en.md)
5. Project: Conway's Game of Life in the browser with Wasm (planned)
<!-- editorial:end track:gamedev -->

## Embedded systems

Goal: program microcontrollers without an operating system. You will need the chapters on memory and unsafe code: device registers are accessed through raw pointers.

<!-- editorial:begin track:embedded -->
1. [Memory and internals](../../09-MEMORY-AND-INTERNALS/README.en.md)
2. [Unsafe code and FFI](../../11-UNSAFE-AND-FFI/README.en.md)
3. Cross-compilation (planned)
4. [Embedded systems](../../16-SPECIALIZATIONS/embedded/README.en.md)
5. Project: blinking an LED on a microcontroller (planned)
<!-- editorial:end track:embedded -->

## WebAssembly

Goal: run Rust code in the browser and in WASI runtimes. A short route with one twist: the size of the output file matters here, so it includes the lesson on binary size.

<!-- editorial:begin track:wasm -->
1. [Cargo and the ecosystem](../../12-CARGO-AND-ECOSYSTEM/README.en.md)
2. [WebAssembly](../../16-SPECIALIZATIONS/webassembly/README.en.md)
3. Binary size (planned)
4. Project: Conway's Game of Life in the browser with Wasm (planned)
<!-- editorial:end track:wasm -->

## Data and machine learning

Goal: process large datasets and plug Rust into Python pipelines. The route overlaps a lot with speeding up programs, but adds parallel processing and libraries for tables and arrays.

<!-- editorial:begin track:data -->
1. Data parallelism with Rayon (planned)
2. Measure first: profiling (planned)
3. Data and the CPU cache (planned)
4. Rust from Python (PyO3), Node.js and other languages (planned)
5. [Data and machine learning](../../16-SPECIALIZATIONS/data-and-ml/README.en.md)
6. [High-performance computing](../../16-SPECIALIZATIONS/high-performance/README.en.md)
7. Project: speed up a Python module with PyO3 (planned)
<!-- editorial:end track:data -->

## Networking and security

Goal: network services and security-sensitive software. Besides async and FFI, the route covers fuzzing and property testing: that is how you find inputs that break a protocol parser.

<!-- editorial:begin track:security -->
1. [Concurrency and async](../../10-CONCURRENCY-AND-ASYNC/README.en.md)
2. [Unsafe code and FFI](../../11-UNSAFE-AND-FFI/README.en.md)
3. Fuzzing (planned)
4. Property testing with proptest (planned)
5. [Networking and security](../../16-SPECIALIZATIONS/networking-and-security/README.en.md)
6. Project: a multithreaded HTTP server (planned)
<!-- editorial:end track:security -->
