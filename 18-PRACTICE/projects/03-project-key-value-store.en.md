---
id: project-key-value-store
type: project
title: "Project: a key-value store"
level: intermediate
status: review
prerequisites: [hashmap-and-btreemap, files-and-processes, error-design, serde, integration-tests]
edition: 2024
source_hash: "d2b15bea893e"
---

# Project: a key-value store

You'll write `kvs`, a persistent store of "string → string" pairs kept as a log on disk, close in design to Bitcask. Every record is appended to the end of the file, and memory holds a "key → file offset" index. The scheme is simple, but it raises the real questions of storage systems: what happens on a power cut in the middle of a write, when to compact the log, and how not to lose data while compacting.

## What you will build

A library with a `KvStore` type and a command-line program on top of it:

```text
$ kvs set lang rust
$ kvs set year 2015
$ kvs get lang
rust
$ kvs rm year
$ kvs get year
Key not found
$ kvs rm year
Key not found
$ echo $?
1
```

The library API:

- `KvStore::open(dir: impl Into<PathBuf>) -> Result<KvStore>` opens or creates a store in a directory and rebuilds the index from the log;
- `set(&mut self, key: String, value: String) -> Result<()>`;
- `get(&mut self, key: String) -> Result<Option<String>>`;
- `remove(&mut self, key: String) -> Result<()>` returns a `KeyNotFound` error if the key is absent.

Data survives a program restart: everything `set` wrote is visible to the next process.

## Requirements

Lessons: ["HashMap and BTreeMap"](../../05-DATA-STRUCTURES/08-hashmap-and-btreemap.en.md), ["Files, directories and processes"](../../16-SPECIALIZATIONS/systems/02-files-and-processes.en.md), ["Designing errors for libraries and applications"](../../06-ERROR-HANDLING/06-error-design.en.md), ["Custom error types"](../../06-ERROR-HANDLING/03-custom-error-types.en.md), ["Serialization with serde"](../../16-SPECIALIZATIONS/backend/01-serde.en.md), ["Integration tests"](../../13-TESTING-AND-QUALITY/02-integration-tests.en.md), ["Benchmarks with criterion"](../../13-TESTING-AND-QUALITY/06-benchmarks.en.md).

Crates: `serde` and `serde_json` (or `bincode`) for the record format, `clap` for commands, `thiserror` for errors. In `dev-dependencies`: `tempfile` for tests and `criterion` for measurements.

## Milestones

### 1. In-memory store

A `KvStore` on top of `HashMap<String, String>` with the same API. Write integration tests for the API now: they'll stay the same once the store becomes persistent.

Done when: tests for `set`/`get`/`remove`/overwrite pass.

### 2. Command log

Describe `enum Command { Set { key, value }, Remove { key } }` with `#[derive(Serialize, Deserialize)]`. `set` and `remove` append a command to the log file. `open` reads the whole log and replays the commands, building a `HashMap` in memory.

Done when: a test opens a store in a temporary directory, writes, closes it (`drop`), opens it again and reads the same values.

### 3. Offset index

Keep positions in memory, not values: `HashMap<String, CommandPos { offset: u64, len: u64 }>`. `get` does a `seek` and reads one record. For that a record has to know its length: use `serde_json::Deserializer::from_reader(...).into_iter::<Command>()` and `byte_offset()`, or a length-prefixed format.

Done when: process memory grows with the number of keys, not with the size of values. Check it: write 100,000 values of 10 KiB each and look at memory after `open`.

### 4. Log compaction

Overwriting a key leaves a dead record in the log. Count the "stale" bytes and, once they pass a threshold (say, 1 MiB), rewrite the live records into a new file. Order matters: first write and sync (`File::sync_all`) the new file, then switch the index, then delete the old one. That way a failure at any step leaves at least one full copy of the data on disk.

Done when: 10,000 overwrites of one key don't grow the directory past the threshold, and a test that "fails" between compaction steps (returns an error midway) sees all data after another `open`.

### 5. A damaged tail

A power cut can leave an incomplete record at the end of the log. `open` must detect it, truncate it (`File::set_len`) and carry on. A record in the middle of the file that doesn't parse isn't a cut-off write but corruption; return an error.

Done when: a test appends half a record to the end of the log by hand, and `open` successfully recovers everything except that record.

### 6. Command line and measurements

`set`, `get` and `rm` subcommands with `clap`. Errors go to stderr with code `1`. Measure `set` and `get` with `criterion` on 1000 random keys and compare with a store on `sled` or `redb` if you want a sense of scale.

Done when: the example from "What you will build" reproduces literally.

### 7. Extras

- A `KvsEngine` trait and a second implementation on top of `sled`/`redb`.
- A network server: a protocol over TCP and a `kvs-client`.
- Multithreaded access: `KvStore: Clone + Send`, reads without blocking the writer.

## How to check the result

- `cargo test` passes, including tests for recovery after a restart, compaction and a damaged tail.
- Kill the process (`kill -9` or the task manager) during a loop of 100,000 `set` calls. The next `open` opens the store, and every key for which `set` returned `Ok` before the last few milliseconds is there. Without `sync_all` after each write the guarantees cover only a process crash, not a power cut; state in the README which guarantee your implementation gives.
- `cargo clippy -- -D warnings` is clean.

## Sources

- [Bitcask: A Log-Structured Hash Table for Fast Key/Value Data](https://riak.com/assets/bitcask-intro.pdf)
- [`std::fs::File::sync_all` documentation](https://doc.rust-lang.org/std/fs/struct.File.html#method.sync_all)
- [`serde_json::StreamDeserializer` documentation](https://docs.rs/serde_json/latest/serde_json/struct.StreamDeserializer.html)
- [PingCAP Talent Plan course, the kvs project](https://github.com/pingcap/talent-plan)
