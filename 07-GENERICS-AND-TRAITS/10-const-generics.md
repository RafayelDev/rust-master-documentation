---
id: const-generics
type: lesson
title: "Константные параметры"
level: intermediate
status: review
prerequisites: [generics]
edition: 2024
---

# Константные параметры

`[f32; 3]` и `[f32; 4]` — разные типы. Константный параметр `const N: usize` позволяет написать код один раз для массивов любой длины, а длину проверить при компиляции. Так в типе можно закодировать размерность вектора, размер буфера или число каналов.

## Что вы узнаете

- Объявлять функции и структуры с параметром `const N: usize`.
- Использовать длину как часть типа, чтобы компилятор ловил несовпадение размеров.
- Знать текущие ограничения константных параметров в стабильной версии.

## Функция для массивов любой длины

```rust
fn dot<const N: usize>(a: [f64; N], b: [f64; N]) -> f64 {
    let mut sum = 0.0;
    for i in 0..N {
        sum += a[i] * b[i];
    }
    sum
}

println!("{}", dot([1.0, 2.0, 3.0], [4.0, 5.0, 6.0]));
println!("{}", dot([1.0, 0.0], [0.0, 1.0]));
```

```output
32
0
```

`N` выводится из типа аргументов. Попытка вызвать `dot([1.0, 2.0], [1.0, 2.0, 3.0])` не скомпилируется: длины разные, а функция требует одну и ту же `N` (ошибка E0308). Со срезами `&[f64]` такая ошибка всплыла бы только во время выполнения.

## Структура с константным параметром

```rust
#[derive(Debug, Clone, Copy, PartialEq)]
struct Vector<const N: usize>([f64; N]);

impl<const N: usize> Vector<N> {
    fn zero() -> Self {
        Vector([0.0; N])
    }

    fn add(self, other: Self) -> Self {
        let mut out = self.0;
        for (o, x) in out.iter_mut().zip(other.0) {
            *o += x;
        }
        Vector(out)
    }

    fn dim(&self) -> usize {
        N
    }
}

type Vec3 = Vector<3>;

let a = Vec3::zero().add(Vector([1.0, 2.0, 3.0]));
println!("{:?} dim={}", a, a.dim());
let rgba = Vector([0.1, 0.2, 0.3, 1.0]);
println!("{}", rgba.dim());
```

```output
Vector([1.0, 2.0, 3.0]) dim=3
4
```

`Vector<3>` и `Vector<4>` — разные типы, сложить их нельзя. Внутри `impl` значение `N` доступно как обычная константа: его можно вернуть, использовать в длине массива или в цикле.

## Буфер фиксированного размера на стеке

```rust
struct RingBuffer<T: Copy + Default, const CAP: usize> {
    data: [T; CAP],
    start: usize,
    len: usize,
}

impl<T: Copy + Default, const CAP: usize> RingBuffer<T, CAP> {
    fn new() -> Self {
        RingBuffer { data: [T::default(); CAP], start: 0, len: 0 }
    }

    fn push(&mut self, value: T) {
        let idx = (self.start + self.len) % CAP;
        self.data[idx] = value;
        if self.len < CAP {
            self.len += 1;
        } else {
            self.start = (self.start + 1) % CAP;
        }
    }

    fn items(&self) -> impl Iterator<Item = T> + '_ {
        (0..self.len).map(move |i| self.data[(self.start + i) % CAP])
    }
}

let mut last3: RingBuffer<i32, 3> = RingBuffer::new();
for x in 1..=5 {
    last3.push(x);
}
println!("{:?}", last3.items().collect::<Vec<_>>());
println!("{}", size_of::<RingBuffer<i32, 3>>());
```

```output
[3, 4, 5]
32
```

Буфер не выделяет память в куче: три `i32` и два `usize` лежат прямо в структуре. На 64-битной платформе это 12 + 16 байт, и ещё 4 байта добавляет выравнивание по 8: всего 32. Такие структуры полезны во встраиваемых системах и в горячем коде, где выделение памяти нежелательно.

## Ограничения

В стабильном Rust константным параметром может быть целое число, `bool` или `char`. Значение по умолчанию допустимо (`const N: usize = 4`). Чего пока нет:

- выражений с обобщёнными параметрами в типах: `[T; N + 1]` или `[u8; N * 2]` внутри обобщённого кода не компилируются;
- параметров других типов, например `&str` или собственных структур;
- использования ассоциированных констант трейта в длине массива (`[u8; T::SIZE]`).

Эти возможности разрабатываются под флагами `generic_const_exprs` и `adt_const_params` и доступны только в ночной сборке.

## Типичные ошибки

Делать константным параметром размер, который известен только во время выполнения. Если длина приходит из файла или сети, нужен `Vec`.

Генерировать много экземпляров для разных `N`. Каждое значение `N` — отдельная копия кода; для сотни разных длин это заметно увеличит двоичный файл.

Создавать большие массивы на стеке: `RingBuffer<u8, 10_000_000>` переполнит стек потока.

## Упражнения

1. Напишите `fn transpose<const R: usize, const C: usize>(m: [[i32; C]; R]) -> [[i32; R]; C]`.
2. Добавьте в `Vector<N>` метод `dot` и проверьте, что `Vector<2>` нельзя умножить на `Vector<3>`.
3. Добавьте в `RingBuffer` метод `is_full` и реализуйте `Default`.

## Источники

- [The Rust Reference: Const generics](https://doc.rust-lang.org/reference/items/generics.html#const-generics)
- [Rust Blog: Const generics MVP hits beta](https://blog.rust-lang.org/2021/02/26/const-generics-mvp-beta.html)
- [Rust by Example: Arrays and Slices](https://doc.rust-lang.org/rust-by-example/primitives/array.html)
