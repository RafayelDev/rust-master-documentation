---
id: niche-optimization
type: lesson
title: "Оптимизация ниш и размер Option"
level: advanced
status: review
prerequisites: [memory-layout, option]
edition: 2024
---

# Оптимизация ниш и размер Option

`Option<&T>` занимает 8 байт, столько же, сколько `&T`. Компилятору не нужно отдельное поле, чтобы отличить `None` от `Some`: ссылка никогда не бывает нулевой, и нулевой адрес свободен для обозначения `None`. Такие недопустимые значения называют нишами, а использование их под дискриминант — оптимизацией ниш.

## Что вы узнаете

- Какие типы имеют ниши и почему.
- Как использовать `NonZeroU32` и подобные типы, чтобы `Option` ничего не стоил.
- Как ниши работают во вложенных перечислениях.

## Ниши в стандартных типах

```rust
use std::num::NonZeroU32;

println!("&u8: {} -> Option: {}", size_of::<&u8>(), size_of::<Option<&u8>>());
println!("Box: {} -> Option: {}", size_of::<Box<u8>>(), size_of::<Option<Box<u8>>>());
println!("u32: {} -> Option: {}", size_of::<u32>(), size_of::<Option<u32>>());
println!("NonZeroU32: {} -> Option: {}", size_of::<NonZeroU32>(), size_of::<Option<NonZeroU32>>());
println!("bool: {} -> Option: {}", size_of::<bool>(), size_of::<Option<bool>>());
println!("Vec: {} -> Option: {}", size_of::<Vec<u8>>(), size_of::<Option<Vec<u8>>>());
```

```output
&u8: 8 -> Option: 8
Box: 8 -> Option: 8
u32: 4 -> Option: 8
NonZeroU32: 4 -> Option: 4
bool: 1 -> Option: 1
Vec: 24 -> Option: 24
```

Вывод получен на 64-битной платформе.

- Ссылки, `Box`, `Rc`, `NonNull` не бывают нулевыми.
- `bool` использует только значения 0 и 1 из 256 возможных; у него 254 ниши.
- `char` не может превышать `0x10FFFF`.
- Перечисления без данных используют лишь несколько значений дискриминанта.
- `Vec` и `String` содержат ненулевой указатель, поэтому `Option<Vec<T>>` тоже ничего не стоит.

У `u32` все 2³² значений допустимы, ниши нет, и `Option<u32>` занимает 8 байт: 4 на значение, остальное — дискриминант с выравниванием.

## NonZero для идентификаторов

Если ноль не является допустимым значением по смыслу, `NonZeroU32` позволяет хранить `Option` без лишних байт:

```rust
use std::num::NonZeroU32;

#[derive(Debug, Clone, Copy, PartialEq)]
struct UserId(NonZeroU32);

impl UserId {
    fn new(raw: u32) -> Option<Self> {
        NonZeroU32::new(raw).map(UserId)
    }
}

struct Row {
    author: UserId,
    reviewer: Option<UserId>,
}

println!("{:?} {:?}", UserId::new(0), UserId::new(42));
println!("{}", size_of::<Row>());
```

```output
None Some(UserId(42))
8
```

`NonZeroU32::new(0)` возвращает `None`, так что недопустимое значение не попадёт в тип. Структура `Row` занимает 8 байт вместо 12: `Option<UserId>` использует ноль как `None`.

## Вложенные перечисления

Компилятор находит ниши и внутри полей, и в неиспользованных значениях дискриминанта:

```rust
#[allow(dead_code)]
enum Shape {
    Circle(f32),
    Square(f32),
    Empty,
}

println!("{} {}", size_of::<Shape>(), size_of::<Option<Shape>>());
println!("{}", size_of::<Option<Option<bool>>>());
println!("{}", size_of::<Result<Box<u8>, ()>>());
```

```output
8 8
1
8
```

У `Shape` дискриминант занимает отдельный байт и использует три значения из 256. `Option<Shape>` берёт четвёртое для `None` и не растёт. `Option<Option<bool>>` укладывается в один байт: значения 0 и 1 — `bool`, 2 — внутренний `None`, 3 — внешний.

## Что гарантировано

Документация гарантирует размер `Option<T>` равным размеру `T` для `&T`, `&mut T`, `Box<T>`, `NonNull<T>`, `NonZero*`, указателей на функции и некоторых других. Для перечислений и сложных случаев оптимизация выполняется, но формально не обещана: она может стать лучше или измениться в будущих версиях. Если раскладка важна для FFI, используйте только гарантированные случаи.

## Типичные ошибки

Хранить идентификатор в `Option<u64>`, когда ноль никогда не выдаётся базой данных. `Option<NonZeroU64>` экономит 8 байт на поле, что заметно в больших массивах.

Создавать `NonZeroU32` через `unsafe { NonZeroU32::new_unchecked(x) }`, не проверив `x`. Ноль внутри `NonZero` — неопределённое поведение.

Полагаться на конкретный размер `Option` от собственного перечисления в FFI. Гарантия распространяется только на перечисленные в документации типы.

## Упражнения

1. Сравните размер `Vec<Option<u64>>` и `Vec<Option<NonZeroU64>>` на миллион элементов.
2. Объявите перечисление из 255 вариантов без данных и выясните размер `Option` от него. Затем добавьте 256-й вариант.
3. Найдите в документации `Option` раздел о представлении и перечислите типы с гарантированной оптимизацией.

## Источники

- [`std::option`: Representation](https://doc.rust-lang.org/std/option/index.html#representation)
- [`std::num::NonZero`](https://doc.rust-lang.org/std/num/struct.NonZero.html)
- [The Rust Reference: Type layout](https://doc.rust-lang.org/reference/type-layout.html)
- [The Rustonomicon: Data Representation in Rust](https://doc.rust-lang.org/nomicon/repr-rust.html)
