---
id: std-map
type: reference
title: "Карта стандартной библиотеки"
status: review
---

# Карта стандартной библиотеки

Где в `std` искать нужное. Модули сгруппированы по задачам. В каждой строке — модуль, главные типы и функции и когда к ним обращаться. Полное описание всегда в [документации std](https://doc.rust-lang.org/std/), которая открывается локально командой `rustup doc --std`.

## Прелюдия

Без `use` доступны:

- типы и варианты: `Option`, `Some`, `None`, `Result`, `Ok`, `Err`, `Vec`, `String`, `Box`;
- трейты преобразований и копирования: `ToString`, `ToOwned`, `Clone`, `Copy`, `Default`, `Drop`, `AsRef`, `AsMut`, `Into`, `From`, `TryFrom`, `TryInto`;
- трейты итераторов и сравнения: `Iterator`, `IntoIterator`, `Extend`, `FromIterator`, `PartialEq`, `Eq`, `PartialOrd`, `Ord`;
- трейты замыканий и маркеры: `Fn`, `FnMut`, `FnOnce`, `Send`, `Sync`, `Sized`, `Unpin`;
- функция `drop`.

С редакции 2024 в прелюдию входят и `Future` и `IntoFuture`.

## Данные и коллекции

| Модуль | Главное | Когда |
|---|---|---|
| `std::vec` | `Vec<T>` | Последовательность по умолчанию |
| `std::string` | `String` | Изменяемая строка UTF-8 |
| `std::collections` | `HashMap`, `HashSet`, `BTreeMap`, `BTreeSet`, `VecDeque`, `BinaryHeap`, `LinkedList` | Словари, множества, очереди, приоритетная очередь |
| `std::slice`, `std::array` | Методы срезов и массивов: `sort`, `binary_search`, `chunks`, `windows` | Обработка последовательностей без владения |
| `std::str` | `from_utf8`, `FromStr`, методы `&str` | Разбор и анализ строк |
| `std::char` | Методы `char`, `from_u32` | Классификация символов |
| `std::num` | `NonZeroU32`, `Wrapping`, `Saturating`, `ParseIntError` | Числа без нуля, арифметика по модулю |
| `std::option`, `std::result` | `Option`, `Result` и их методы | Отсутствие значения и ошибки |
| `std::borrow` | `Cow`, `Borrow` | Заимствованное или собственное значение по ситуации |

## Трейты и операторы

| Модуль | Главное | Когда |
|---|---|---|
| `std::fmt` | `Display`, `Debug`, `Formatter`, `Write` | Вывод значений, своё форматирование |
| `std::cmp` | `Ordering`, `Reverse`, `min`, `max` | Сравнение, сортировка по убыванию |
| `std::ops` | `Add`, `Index`, `Deref`, `Range`, `ControlFlow` | Перегрузка операторов, диапазоны |
| `std::convert` | `From`, `TryFrom`, `AsRef`, `Infallible` | Преобразования типов |
| `std::hash` | `Hash`, `Hasher`, `BuildHasher` | Свои ключи для `HashMap` |
| `std::iter` | `Iterator`, `once`, `repeat`, `from_fn`, `successors`, `zip` | Создание и сочетание итераторов |
| `std::any` | `Any`, `TypeId`, `type_name` | Проверка типа во время выполнения |
| `std::default`, `std::clone`, `std::marker` | `Default`, `Clone`, `PhantomData`, `Send`, `Sync` | Маркеры и базовые трейты |

## Память и указатели

| Модуль | Главное | Когда |
|---|---|---|
| `std::boxed` | `Box<T>` | Значение в куче, рекурсивные типы, `dyn Trait` |
| `std::rc` | `Rc`, `Weak` | Общее владение в одном потоке |
| `std::sync` | `Arc`, `Mutex`, `RwLock`, `OnceLock`, `LazyLock`, `Condvar`, `Barrier`, `mpsc` | Общие данные и синхронизация между потоками |
| `std::sync::atomic` | `AtomicUsize`, `AtomicBool`, `Ordering` | Счётчики и флаги без блокировок |
| `std::cell` | `Cell`, `RefCell`, `OnceCell`, `LazyCell` | Внутренняя изменяемость в одном потоке |
| `std::mem` | `size_of`, `swap`, `replace`, `take`, `forget`, `MaybeUninit` | Перестановки значений, размеры типов |
| `std::ptr` | `NonNull`, `null`, `copy`, `read`, `write` | Сырые указатели в `unsafe` |
| `std::alloc` | `GlobalAlloc`, `Layout`, `System` | Свой аллокатор |
| `std::pin` | `Pin`, `pin!` | Самоссылающиеся типы, ручная работа с `Future` |

## Ввод-вывод и система

| Модуль | Главное | Когда |
|---|---|---|
| `std::io` | `Read`, `Write`, `BufRead`, `BufReader`, `BufWriter`, `stdin`, `stdout`, `Error`, `Cursor` | Потоки байтов, консоль |
| `std::fs` | `File`, `read_to_string`, `write`, `read_dir`, `create_dir_all`, `metadata` | Файлы и каталоги |
| `std::path` | `Path`, `PathBuf`, `Component` | Пути, переносимые между ОС |
| `std::env` | `args`, `var`, `current_dir`, `temp_dir`, `consts` | Аргументы и окружение |
| `std::process` | `Command`, `exit`, `ExitCode`, `Child` | Запуск программ, код завершения |
| `std::net` | `TcpListener`, `TcpStream`, `UdpSocket`, `IpAddr`, `SocketAddr` | Сеть без async |
| `std::time` | `Instant`, `Duration`, `SystemTime` | Измерение времени, таймауты |
| `std::thread` | `spawn`, `scope`, `sleep`, `available_parallelism`, `JoinHandle` | Потоки |
| `std::os` | `unix`, `windows`, `fd`, `raw` | Возможности конкретной ОС |
| `std::ffi` | `CString`, `CStr`, `OsString`, `OsStr`, `c_int` | Строки для C и для ОС |

## Прочее

| Модуль | Главное | Когда |
|---|---|---|
| `std::error` | `Error` | Собственные типы ошибок |
| `std::panic` | `catch_unwind`, `set_hook`, `Location` | Обработка паник на границах |
| `std::future`, `std::task` | `Future`, `Poll`, `Context`, `Waker` | Свой исполнитель или future вручную |
| `std::hint` | `black_box`, `unreachable_unchecked` | Бенчмарки, подсказки оптимизатору |
| `std::arch` | Интринсики SIMD (`x86_64`, `aarch64`) | Ручная векторизация |
| `std::backtrace` | `Backtrace` | Трассировка стека в сообщениях об ошибках |

## Пример: несколько модулей вместе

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
    writeln!(report, "{word}: {n}").unwrap(); // fmt::Write для String
}
print!("{report}");
println!("слов: {}, уникальных: {}", text.split_whitespace().count(), freq.len());
let _elapsed = start.elapsed();
```

```output
the: 3
слов: 11, уникальных: 9
```

`BTreeMap` хранит ключи отсортированными, поэтому порядок вывода стабилен. `fmt::Write` позволяет писать в `String` тем же `writeln!`, что и в файл.

## Чего нет в std

Стандартная библиотека намеренно небольшая. Случайные числа, регулярные выражения, сериализация, HTTP, асинхронная среда выполнения, дата и время с часовыми поясами живут в крейтах: `rand`, `regex`, `serde`, `reqwest`, `tokio`, `chrono` или `jiff`. Обзор — в уроке [«Обзор основных крейтов»](../../12-CARGO-AND-ECOSYSTEM/09-essential-crates.md).

## Источники

- [The Rust Standard Library](https://doc.rust-lang.org/std/)
- [std::prelude](https://doc.rust-lang.org/std/prelude/index.html)
