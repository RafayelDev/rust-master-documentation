---
id: allocators
type: lesson
title: "Аллокаторы"
level: advanced
status: review
prerequisites: [stack-and-heap, vec, unsafe-superpowers]
edition: 2024
---

# Аллокаторы

Когда `Vec` растёт или создаётся `Box`, память запрашивается у глобального аллокатора. По умолчанию это системный аллокатор: `malloc` на Linux и macOS, `HeapAlloc` на Windows. Его можно заменить на другой одной строкой, а можно написать свой, например чтобы посчитать, сколько раз программа выделяет память.

## Что вы узнаете

- Как устроен трейт `GlobalAlloc` и атрибут `#[global_allocator]`.
- Написать аллокатор-обёртку, который считает выделения памяти.
- Когда замена аллокатора даёт выигрыш и как подключить `mimalloc` или `jemalloc`.
- Что такое арены и почему они быстрее для множества мелких объектов.

## Считающий аллокатор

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
}

#[global_allocator]
static GLOBAL: Counting = Counting;

fn count<T>(f: impl FnOnce() -> T) -> usize {
    let before = ALLOCS.load(Ordering::Relaxed);
    let value = f();
    let after = ALLOCS.load(Ordering::Relaxed);
    drop(value);
    after - before
}

fn main() {
    println!("collect: {}", count(|| (0..1000).collect::<Vec<i32>>()));
    println!("push: {}", count(|| {
        let mut v = Vec::new();
        for i in 0..1000 {
            v.push(i);
        }
        v
    }));
    println!("with_capacity: {}", count(|| {
        let mut v = Vec::with_capacity(1000);
        for i in 0..1000 {
            v.push(i);
        }
        v
    }));
    println!("format: {}", count(|| format!("{}-{}", 1, 2)));
}
```

```output
collect: 1
push: 9
with_capacity: 1
format: 1
```

`collect` знает точный размер диапазона и выделяет память один раз. Цикл с `push` начинает с ёмкости 4 и удваивает её: 4, 8, 16 … 1024 — девять выделений, при каждом из которых старые данные копируются. `with_capacity` снова даёт одно выделение. Такой счётчик полезен в тестах: можно проверить, что горячая функция не выделяет память вовсе.

Методы `GlobalAlloc` небезопасны: аллокатор обязан вернуть память нужного размера и выравнивания, а вызывающий — освободить её с тем же `Layout`. Метод `realloc` здесь не переопределён; его реализация по умолчанию вызывает `alloc`, копирует данные и вызывает `dealloc`, поэтому каждое расширение попадает в счётчик.

## Замена аллокатора

Альтернативные аллокаторы подключаются как зависимость:

<!-- editorial: ignore-reason пример использует внешний крейт mimalloc, проверка компилирует блоки без зависимостей -->
```rust,ignore
use mimalloc::MiMalloc;

#[global_allocator]
static GLOBAL: MiMalloc = MiMalloc;
```

`mimalloc` и `tikv-jemallocator` спроектированы для многопоточных программ с большим числом мелких выделений. Даст ли замена выигрыш, зависит от нагрузки и платформы, поэтому измеряйте на своём приложении, прежде чем менять аллокатор.

## Арены

Арена выделяет большой блок и раздаёт из него память простым сдвигом указателя. Освобождать отдельные объекты нельзя, зато вся арена освобождается разом. Это подходит, когда много мелких объектов живут одинаково долго: узлы синтаксического дерева при разборе файла, данные одного HTTP-запроса. Готовые реализации — крейты `bumpalo` и `typed-arena`. Простейшая арена без зависимостей — это `Vec<T>` и индексы вместо указателей.

## Аллокаторы для отдельных коллекций

API `Allocator`, позволяющий передать свой аллокатор в конкретный `Vec` или `Box` (`Vec::new_in(alloc)`), пока нестабилен и доступен только в ночной сборке. В стабильной версии для этого используют `bumpalo` с его собственными коллекциями.

## Типичные ошибки

Выделять память внутри `GlobalAlloc::alloc`, например через `println!` или `format!`. Аллокатор вызовет сам себя, и программа зависнет или упадёт. Для отладки внутри аллокатора используют только атомарные счётчики.

Менять аллокатор, не измерив. Для однопоточной утилиты, которая выделяет память редко, разницы не будет.

Считать, что `Vec::new()` выделяет память. Пустой вектор не обращается к аллокатору до первой вставки.

## Упражнения

1. Добавьте в `Counting` счётчик байт и выведите пиковое использование памяти.
2. Посчитайте выделения при `String::new()` с десятью `push_str` и с `String::with_capacity`.
3. Напишите тест, который проверяет, что функция разбора не выделяет память на уже подготовленном буфере.

## Источники

- [`std::alloc`](https://doc.rust-lang.org/std/alloc/index.html)
- [`std::alloc::GlobalAlloc`](https://doc.rust-lang.org/std/alloc/trait.GlobalAlloc.html)
- [The Rust Reference: The global_allocator attribute](https://doc.rust-lang.org/reference/runtime.html#the-global_allocator-attribute)
- [`Vec`: Capacity and reallocation](https://doc.rust-lang.org/std/vec/struct.Vec.html#capacity-and-reallocation)
