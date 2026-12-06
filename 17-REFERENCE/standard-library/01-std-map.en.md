---
id: std-map
type: reference
title: "Map of the standard library"
status: review
source_hash: "5fc2bf8cf629"
---

# Map of the standard library

Where to look in `std` for what you need. Modules are grouped by task. Each row has the module, its main types and functions, and when to reach for them. The full description is always in the [std documentation](https://doc.rust-lang.org/std/), which opens locally with `rustup doc --std`.

## The prelude

Available without `use`:

- types and variants: `Option`, `Some`, `None`, `Result`, `Ok`, `Err`, `Vec`, `String`, `Box`;
- conversion and copying traits: `ToString`, `ToOwned`, `Clone`, `Copy`, `Default`, `Drop`, `AsRef`, `AsMut`, `Into`, `From`, `TryFrom`, `TryInto`;
- iterator and comparison traits: `Iterator`, `IntoIterator`, `Extend`, `FromIterator`, `PartialEq`, `Eq`, `PartialOrd`, `Ord`;
- closure traits and markers: `Fn`, `FnMut`, `FnOnce`, `Send`, `Sync`, `Sized`, `Unpin`;
- the `drop` function.

Since the 2024 edition the prelude also includes `Future` and `IntoFuture`.

## Data and collections

| Module | Main items | When |
|---|---|---|
| `std::vec` | `Vec<T>` | The default sequence |
| `std::string` | `String` | A growable UTF-8 string |
| `std::collections` | `HashMap`, `HashSet`, `BTreeMap`, `BTreeSet`, `VecDeque`, `BinaryHeap`, `LinkedList` | Maps, sets, queues, a priority queue |
| `std::slice`, `std::array` | Slice and array methods: `sort`, `binary_search`, `chunks`, `windows` | Processing sequences without ownership |
| `std::str` | `from_utf8`, `FromStr`, `&str` methods | Parsing and analyzing strings |
| `std::char` | `char` methods, `from_u32` | Classifying characters |
| `std::num` | `NonZeroU32`, `Wrapping`, `Saturating`, `ParseIntError` | Non-zero numbers, modular arithmetic |
| `std::option`, `std::result` | `Option`, `Result` and their methods | Missing values and errors |
| `std::borrow` | `Cow`, `Borrow` | A borrowed or owned value depending on the case |

## Traits and operators

| Module | Main items | When |
|---|---|---|
| `std::fmt` | `Display`, `Debug`, `Formatter`, `Write` | Printing values, custom formatting |
| `std::cmp` | `Ordering`, `Reverse`, `min`, `max` | Comparison, sorting in descending order |
| `std::ops` | `Add`, `Index`, `Deref`, `Range`, `ControlFlow` | Operator overloading, ranges |
| `std::convert` | `From`, `TryFrom`, `AsRef`, `Infallible` | Type conversions |
| `std::hash` | `Hash`, `Hasher`, `BuildHasher` | Custom keys for `HashMap` |
| `std::iter` | `Iterator`, `once`, `repeat`, `from_fn`, `successors`, `zip` | Creating and combining iterators |
| `std::any` | `Any`, `TypeId`, `type_name` | Run-time type checks |
| `std::default`, `std::clone`, `std::marker` | `Default`, `Clone`, `PhantomData`, `Send`, `Sync` | Markers and basic traits |

## Memory and pointers

| Module | Main items | When |
|---|---|---|
| `std::boxed` | `Box<T>` | A value on the heap, recursive types, `dyn Trait` |
| `std::rc` | `Rc`, `Weak` | Shared ownership in one thread |
| `std::sync` | `Arc`, `Mutex`, `RwLock`, `OnceLock`, `LazyLock`, `Condvar`, `Barrier`, `mpsc` | Shared data and synchronization between threads |
| `std::sync::atomic` | `AtomicUsize`, `AtomicBool`, `Ordering` | Lock-free counters and flags |
| `std::cell` | `Cell`, `RefCell`, `OnceCell`, `LazyCell` | Interior mutability in one thread |
| `std::mem` | `size_of`, `swap`, `replace`, `take`, `forget`, `MaybeUninit` | Moving values around, type sizes |
| `std::ptr` | `NonNull`, `null`, `copy`, `read`, `write` | Raw pointers in `unsafe` |
| `std::alloc` | `GlobalAlloc`, `Layout`, `System` | A custom allocator |
| `std::pin` | `Pin`, `pin!` | Self-referential types, working with a `Future` by hand |

## I/O and the system

| Module | Main items | When |
|---|---|---|
| `std::io` | `Read`, `Write`, `BufRead`, `BufReader`, `BufWriter`, `stdin`, `stdout`, `Error`, `Cursor` | Byte streams, the console |
| `std::fs` | `File`, `read_to_string`, `write`, `read_dir`, `create_dir_all`, `metadata` | Files and directories |
| `std::path` | `Path`, `PathBuf`, `Component` | Paths portable across operating systems |
| `std::env` | `args`, `var`, `current_dir`, `temp_dir`, `consts` | Arguments and environment |
| `std::process` | `Command`, `exit`, `ExitCode`, `Child` | Running programs, exit codes |
| `std::net` | `TcpListener`, `TcpStream`, `UdpSocket`, `IpAddr`, `SocketAddr` | Networking without async |
| `std::time` | `Instant`, `Duration`, `SystemTime` | Measuring time, timeouts |
| `std::thread` | `spawn`, `scope`, `sleep`, `available_parallelism`, `JoinHandle` | Threads |
| `std::os` | `unix`, `windows`, `fd`, `raw` | Features of a specific OS |
| `std::ffi` | `CString`, `CStr`, `OsString`, `OsStr`, `c_int` | Strings for C and for the OS |

## Everything else

| Module | Main items | When |
|---|---|---|
| `std::error` | `Error` | Your own error types |
| `std::panic` | `catch_unwind`, `set_hook`, `Location` | Handling panics at boundaries |
| `std::future`, `std::task` | `Future`, `Poll`, `Context`, `Waker` | A custom executor or a hand-written future |
| `std::hint` | `black_box`, `unreachable_unchecked` | Benchmarks, hints to the optimizer |
| `std::arch` | SIMD intrinsics (`x86_64`, `aarch64`) | Manual vectorization |
| `std::backtrace` | `Backtrace` | Stack traces in error messages |

## Example: several modules together

```rust
use std::collections::BTreeMap;
use std::fmt::Write as _;
use std::time::Instant;

let start = Instant::now();
let text = "the quick brown fox jumps over the lazy dog the end";

let mut freq: BTreeMap<&str, u32> = BTreeMap::new();
for word in text.split_whitespace() {
    *freq.entry(word).or_default() += 1;
}

let mut report = String::new();
for (word, n) in freq.iter().filter(|&(_, &n)| n > 1) {
    writeln!(report, "{word}: {n}").unwrap(); // fmt::Write for String
}
print!("{report}");
println!("слов: {}, уникальных: {}", text.split_whitespace().count(), freq.len());
let _elapsed = start.elapsed();
```

```output
the: 3
слов: 11, уникальных: 9
```

`BTreeMap` keeps keys sorted, so the output order is stable. `fmt::Write` lets you write into a `String` with the same `writeln!` you'd use for a file.

## What std doesn't have

The standard library is deliberately small. Random numbers, regular expressions, serialization, HTTP, an async runtime, and dates and times with time zones live in crates: `rand`, `regex`, `serde`, `reqwest`, `tokio`, `chrono` or `jiff`. There's an overview in the lesson ["A tour of essential crates"](../../12-CARGO-AND-ECOSYSTEM/09-essential-crates.en.md).

## Sources

- [The Rust Standard Library](https://doc.rust-lang.org/std/)
- [std::prelude](https://doc.rust-lang.org/std/prelude/index.html)
