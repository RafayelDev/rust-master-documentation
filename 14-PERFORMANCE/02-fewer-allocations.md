---
id: fewer-allocations
type: lesson
title: "Меньше выделений памяти"
level: intermediate
status: review
prerequisites: [measure-first, strings, vec]
edition: 2024
---

# Меньше выделений памяти

Выделение памяти в куче — вызов аллокатора, который ищет свободный блок, иногда берёт блокировку и иногда обращается к ОС. По отдельности это недорого, но миллион выделений в цикле разбора заметен в профиле как `malloc`, `free` и `memcpy`. Чаще всего их можно убрать, не усложняя код: заимствовать вместо копирования, выделять память заранее и переиспользовать буферы.

## Что вы узнаете

- Считать выделения памяти, а не гадать о них.
- Заменять `String` на `&str` там, где данные уже есть.
- Использовать `with_capacity`, `clear` и переиспользование буферов.
- Применять `Cow` и коллекции со встроенным хранением.

## Пример: разбор CSV

Чтобы не гадать, посчитаем выделения памяти. Глобальный аллокатор-обёртка увеличивает счётчик при каждом `alloc` и `realloc`, как в уроке про аллокаторы:

```rust
use std::alloc::{GlobalAlloc, Layout, System};
use std::sync::atomic::{AtomicUsize, Ordering};

struct Counting;

static ALLOCS: AtomicUsize = AtomicUsize::new(0);

unsafe impl GlobalAlloc for Counting {
    unsafe fn alloc(&self, layout: Layout) -> *mut u8 {
        ALLOCS.fetch_add(1, Ordering::Relaxed);
        unsafe { System.alloc(layout) }
    }
    unsafe fn dealloc(&self, ptr: *mut u8, layout: Layout) {
        unsafe { System.dealloc(ptr, layout) }
    }
    unsafe fn realloc(&self, ptr: *mut u8, layout: Layout, new_size: usize) -> *mut u8 {
        ALLOCS.fetch_add(1, Ordering::Relaxed);
        unsafe { System.realloc(ptr, layout, new_size) }
    }
}

#[global_allocator]
static GLOBAL: Counting = Counting;

fn count<R>(f: impl FnOnce() -> R) -> (R, usize) {
    let before = ALLOCS.load(Ordering::Relaxed);
    let r = f();
    (r, ALLOCS.load(Ordering::Relaxed) - before)
}

// Наивно: новая String и новый Vec на каждой строке.
fn parse_naive(input: &str) -> Vec<Vec<String>> {
    input
        .lines()
        .map(|line| line.split(',').map(|f| f.trim().to_string()).collect())
        .collect()
}

// Без выделений на поля: срезы ссылаются на исходный текст.
fn parse_borrowed(input: &str) -> Vec<Vec<&str>> {
    input.lines().map(|line| line.split(',').map(str::trim).collect()).collect()
}

// Сумма по столбцу с переиспользуемым буфером.
fn column_sum(input: &str, col: usize) -> f64 {
    let mut fields: Vec<&str> = Vec::with_capacity(8);
    let mut sum = 0.0;
    for line in input.lines() {
        fields.clear();
        fields.extend(line.split(',').map(str::trim));
        if let Some(v) = fields.get(col).and_then(|f| f.parse::<f64>().ok()) {
            sum += v;
        }
    }
    sum
}

fn main() {
    let mut csv = String::new();
    for i in 0..1000 {
        csv.push_str(&format!("item{i}, {}.5, склад-{}\n", i % 100, i % 7));
    }

    let (rows, n) = count(|| parse_naive(&csv));
    println!("наивный разбор: {} строк, {n} выделений", rows.len());
    let (rows, n) = count(|| parse_borrowed(&csv));
    println!("срезы: {} строк, {n} выделений", rows.len());
    let (sum, n) = count(|| column_sum(&csv, 1));
    println!("сумма столбца: {sum}, {n} выделений");
}
```

```output
наивный разбор: 1000 строк, 4009 выделений
срезы: 1000 строк, 1009 выделений
сумма столбца: 50000, 1 выделений
```

Наивная версия создаёт по `String` на каждое из трёх полей и `Vec` на каждую строку, то есть четыре выделения памяти на строку. Версия со срезами оставляет только `Vec` на строку: поля ссылаются на исходный текст. Сумма столбца вообще не хранит строки, а один буфер `fields` переиспользует через `clear()`: память, выделенная один раз, остаётся у вектора.

## Приёмы

Заимствуйте вместо копирования. Функция, которая только читает строку, принимает `&str`, а не `String`. Структура, живущая не дольше входных данных, хранит `&'a str`.

Выделяйте память заранее, если размер известен или его можно оценить:

```rust
let words = ["мир", "труд", "май"];
let mut out = String::with_capacity(words.iter().map(|w| w.len() + 1).sum());
for w in words {
    out.push_str(w);
    out.push(' ');
}
println!("{} байт, ёмкость {}", out.len(), out.capacity());
```

```output
23 байт, ёмкость 23
```

Без `with_capacity` строка несколько раз перевыделяла бы память по мере роста. То же для `Vec::with_capacity` и `HashMap::with_capacity`, а `collect()` из итератора с известной длиной выделяет память сам.

Переиспользуйте буферы в цикле: `buf.clear()` вместо `let buf = Vec::new()` на каждой итерации. Для чтения строк из файла — `reader.read_line(&mut line)` с одной `String` вместо итератора `lines()`, который создаёт новую строку каждый раз.

Используйте `Cow<str>`, когда изменение нужно редко:

```rust
use std::borrow::Cow;

fn normalize(s: &str) -> Cow<'_, str> {
    if s.contains('\t') {
        Cow::Owned(s.replace('\t', "    "))
    } else {
        Cow::Borrowed(s)
    }
}

for s in ["без табуляции", "с\tтабуляцией"] {
    let n = normalize(s);
    let kind = if matches!(n, Cow::Borrowed(_)) { "заимствовано" } else { "скопировано" };
    println!("{kind}: {n}");
}
```

```output
заимствовано: без табуляции
скопировано: с    табуляцией
```

Для маленьких коллекций, которые обычно помещаются в несколько элементов, крейты `smallvec` и `arrayvec` хранят первые N элементов прямо в структуре, без кучи. Для множества коротких строк есть `compact_str` и интернирование (одна копия каждой уникальной строки).

## Чего не делать

Не переписывайте всё на ссылки и время жизни ради принципа. `String` в структуре конфигурации, которая создаётся один раз, ничего не стоит. Оптимизируйте участки, которые профилировщик показал горячими.

## Типичные ошибки

`.clone()` для того, чтобы «успокоить» анализатор заимствований в горячем цикле. Часто достаточно изменить порядок операций или сузить область видимости ссылки.

`format!` в цикле, чтобы собрать ключ для `HashMap`. Используйте кортеж `(a, b)` в качестве ключа или `write!` в переиспользуемую строку.

`to_string()` у аргументов только ради передачи в функцию, которая принимает `&str`.

## Упражнения

1. Подключите счётчик выделений к своей программе и найдите функцию, которая выделяет память чаще всего.
2. Перепишите чтение файла построчно с `lines()` на `read_line` с одним буфером и сравните число выделений.
3. Напишите функцию `escape_html(&str) -> Cow<str>`, которая копирует строку, только если в ней есть `<`, `>` или `&`.

## Источники

- [The Rust Performance Book: Heap Allocations](https://nnethercote.github.io/perf-book/heap-allocations.html)
- [std::borrow::Cow](https://doc.rust-lang.org/std/borrow/enum.Cow.html)
- [std::alloc::GlobalAlloc](https://doc.rust-lang.org/std/alloc/trait.GlobalAlloc.html)
- [Vec: Capacity and reallocation](https://doc.rust-lang.org/std/vec/struct.Vec.html#capacity-and-reallocation)
