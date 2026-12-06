---
id: safe-abstractions
type: lesson
title: "Безопасные абстракции над unsafe"
level: advanced
status: review
prerequisites: [raw-pointers]
edition: 2024
---

# Безопасные абстракции над unsafe

`Vec`, `String`, `HashMap`, `Mutex` внутри написаны с `unsafe`, но пользоваться ими можно без единого `unsafe` блока. Так устроена вся экосистема: небезопасный код сосредоточен в небольших модулях, которые поддерживают инвариант и наружу дают безопасный интерфейс. Правило простое и строгое: никакая последовательность вызовов безопасных функций модуля не должна приводить к неопределённому поведению.

## Что вы узнаете

- Что такое инвариант типа и почему его охраняет граница модуля.
- Написать безопасную обёртку над небезопасной операцией на примере `split_at_mut`.
- Реализовать небольшую коллекцию на `MaybeUninit` с безопасным API.
- Проверять свою абстракцию на неожиданные входы и панику.

## split_at_mut

Безопасный Rust не позволяет взять две изменяемые ссылки на один срез, даже если они на разные части:

```rust,compile_fail,E0499
fn split(v: &mut [i32], mid: usize) -> (&mut [i32], &mut [i32]) {
    (&mut v[..mid], &mut v[mid..])
}
```

Компилятор не понимает, что диапазоны не пересекаются. Мы понимаем, и можем это обещать:

```rust
fn split_halves(v: &mut [i32], mid: usize) -> (&mut [i32], &mut [i32]) {
    assert!(mid <= v.len(), "mid за пределами среза");
    let len = v.len();
    let ptr = v.as_mut_ptr();
    // SAFETY: mid <= len проверено выше, поэтому оба диапазона лежат внутри v
    // и не пересекаются; время жизни результатов связано с заимствованием v.
    unsafe {
        (
            std::slice::from_raw_parts_mut(ptr, mid),
            std::slice::from_raw_parts_mut(ptr.add(mid), len - mid),
        )
    }
}

let mut data = [1, 2, 3, 4, 5];
let (left, right) = split_halves(&mut data, 2);
left[0] = 10;
right[0] = 30;
println!("{data:?}");
```

```output
[10, 2, 30, 4, 5]
```

Функция безопасна для любых аргументов: неверный `mid` вызовет панику, а не выход за границы. Именно `assert!` делает её безопасной; без него `split_halves(&mut data, 100)` создал бы срез за пределами памяти. В стандартной библиотеке так и реализован `slice::split_at_mut`.

## Коллекция с инвариантом

```rust
use std::mem::MaybeUninit;

pub struct StackVec<T, const N: usize> {
    items: [MaybeUninit<T>; N],
    len: usize,
}

impl<T, const N: usize> StackVec<T, N> {
    pub fn new() -> Self {
        StackVec { items: [const { MaybeUninit::uninit() }; N], len: 0 }
    }

    pub fn push(&mut self, value: T) -> Result<(), T> {
        if self.len == N {
            return Err(value);
        }
        self.items[self.len].write(value);
        self.len += 1;
        Ok(())
    }

    pub fn pop(&mut self) -> Option<T> {
        if self.len == 0 {
            return None;
        }
        self.len -= 1;
        // SAFETY: элементы с индексом < старого len инициализированы,
        // а после уменьшения len этот элемент больше не считается живым.
        Some(unsafe { self.items[self.len].assume_init_read() })
    }

    pub fn as_slice(&self) -> &[T] {
        // SAFETY: первые len элементов инициализированы, а MaybeUninit<T>
        // имеет то же представление в памяти, что и T.
        unsafe { std::slice::from_raw_parts(self.items.as_ptr().cast::<T>(), self.len) }
    }
}

impl<T, const N: usize> Drop for StackVec<T, N> {
    fn drop(&mut self) {
        while self.pop().is_some() {}
    }
}

let mut s: StackVec<String, 2> = StackVec::new();
s.push("a".into()).unwrap();
s.push("b".into()).unwrap();
println!("{:?}", s.push("c".into()));
println!("{:?}", s.as_slice());
println!("{:?} {}", s.pop(), s.as_slice().len());
```

```output
Err("c")
["a", "b"]
Some("b") 1
```

Инвариант: элементы `items[0..len]` инициализированы, остальные — нет. Все `unsafe` блоки опираются на него, а поддерживают его только методы этого модуля. Поэтому поля приватные: если бы `len` был публичным, внешний код мог бы записать `s.len = 2` на пустой коллекции, и `as_slice` прочитал бы неинициализированную память без всякого `unsafe` со стороны пользователя.

`Drop` нужен, чтобы уничтожить живые элементы: `MaybeUninit` сам ничего не уничтожает, и без него строки утекли бы.

## Проверка абстракции

- Перебирайте граничные случаи: пустая коллекция, полная, ёмкость 0.
- Подумайте о панике посреди метода: если `T::clone` или пользовательское замыкание запаникуют, останется ли инвариант верным? Обновляйте `len` так, чтобы паника в любой точке оставляла согласованное состояние.
- Запускайте тесты под Miri (урок [«Неопределённое поведение и Miri»](04-undefined-behavior-and-miri.md)): он обнаруживает чтение неинициализированной памяти и нарушение правил псевдонимов.

## Типичные ошибки

Делать поля, от которых зависит инвариант, публичными или давать к ним `&mut`-доступ.

Проверять предусловие только через `debug_assert!`. В релизной сборке проверки не будет, и безопасная функция станет небезопасной.

Забыть, что пользовательский код (замыкания, реализации трейтов вроде `Ord` или `Hash`) может паниковать или вести себя некорректно. Безопасная абстракция не должна допускать неопределённого поведения даже при «неправильной» реализации `Ord`.

## Упражнения

1. Добавьте в `StackVec` метод `fn clear(&mut self)` и проверьте, что `Drop` вызывается для каждого элемента.
2. Реализуйте `split_halves` для обобщённого `&mut [T]`.
3. Напишите тест с типом, у которого `Drop` считает вызовы, и проверьте, что `StackVec` уничтожает каждый элемент ровно один раз.

## Источники

- [The Rust Programming Language, 20.1. Creating a Safe Abstraction over Unsafe Code](https://doc.rust-lang.org/book/ch20-01-unsafe-rust.html#creating-a-safe-abstraction-over-unsafe-code)
- [The Rustonomicon: Working with Unsafe](https://doc.rust-lang.org/nomicon/working-with-unsafe.html)
- [The Rustonomicon: Implementing Vec](https://doc.rust-lang.org/nomicon/vec/vec.html)
- [`slice::split_at_mut`](https://doc.rust-lang.org/std/primitive.slice.html#method.split_at_mut)
