---
id: standard-traits
type: lesson
title: "Стандартные трейты: Debug, Clone, PartialEq, Ord, Hash, Default"
level: intermediate
status: review
prerequisites: [traits]
edition: 2024
---

# Стандартные трейты: Debug, Clone, PartialEq, Ord, Hash, Default

Шесть трейтов из этого урока встречаются почти у каждого типа в стандартной библиотеке и в крейтах. Они определяют, можно ли значение напечатать для отладки, скопировать, сравнить, отсортировать, положить в `HashMap` и создать без аргументов. Все они выводятся атрибутом `#[derive]`, но иногда реализацию нужно написать вручную.

## Что вы узнаете

- Что даёт каждый из трейтов и что требует `derive` от полей.
- Чем `PartialEq` отличается от `Eq`, а `PartialOrd` от `Ord`.
- Когда `derive` даёт неверное поведение и реализацию нужно писать вручную.
- Почему `Hash` и `Eq` должны быть согласованы.

## derive

```rust
use std::collections::HashSet;

#[derive(Debug, Clone, PartialEq, Eq, Hash, PartialOrd, Ord, Default)]
struct Version {
    major: u32,
    minor: u32,
    patch: u32,
}

let mut versions = vec![
    Version { major: 1, minor: 10, patch: 0 },
    Version { major: 1, minor: 2, patch: 7 },
    Version { major: 0, minor: 9, patch: 1 },
];
versions.sort();
println!("{:?}", versions.iter().map(|v| v.minor).collect::<Vec<_>>());

let unique: HashSet<Version> = versions.iter().cloned().collect();
println!("{}", unique.len());
println!("{:?}", Version::default());
println!("{}", versions[0] < versions[1]);
```

```output
[9, 2, 10]
3
Version { major: 0, minor: 0, patch: 0 }
true
```

`derive` генерирует реализацию, которая применяет тот же трейт к каждому полю. Поэтому все поля должны его реализовывать: `#[derive(Hash)]` на структуре с полем `f64` не скомпилируется, потому что `f64` не реализует `Hash`.

Выведенные `PartialOrd` и `Ord` сравнивают поля по порядку объявления, как слова в словаре. Для `Version` это ровно то, что нужно: сначала `major`, потом `minor`, потом `patch`. У перечислений раньше объявленный вариант меньше.

## Что означает каждый трейт

| Трейт | Что даёт | Замечание |
|---|---|---|
| `Debug` | `{:?}` и `{:#?}` | Нужен почти всем типам, хотя бы для `assert_eq!` и `dbg!` |
| `Clone` | `.clone()` | Явная копия; может быть дорогой |
| `Copy` | Неявное копирование при присваивании | Только для типов, которые не управляют ресурсами, требует `Clone` |
| `PartialEq` | `==` и `!=` | |
| `Eq` | Обещание, что `a == a` всегда | Методов нет, только маркер |
| `PartialOrd` | `<`, `>`, `<=`, `>=`, `partial_cmp` | Может вернуть `None` |
| `Ord` | `cmp`, `max`, `min`, сортировка | Полный порядок, требует `Eq` и `PartialOrd` |
| `Hash` | Ключ в `HashMap` и `HashSet` | Должен быть согласован с `Eq` |
| `Default` | `T::default()` | Значение «по умолчанию» |

## Частичное равенство и f64

`f64` реализует `PartialEq` и `PartialOrd`, но не `Eq` и `Ord`. Причина — `NaN`: оно не равно самому себе и не сравнимо ни с чем.

```rust
let nan = f64::NAN;
println!("{} {:?}", nan == nan, nan.partial_cmp(&1.0));

let mut xs: Vec<f64> = vec![2.5, -1.0, 0.0];
xs.sort_by(|a, b| a.total_cmp(b));
println!("{xs:?}");
```

```output
false None
[-1.0, 0.0, 2.5]
```

Поэтому `vec_of_f64.sort()` не компилируется (E0277: `f64: Ord` не выполнено). Сортировка идёт через `sort_by` с `total_cmp`, который задаёт полный порядок, включая `NaN`.

## Ручная реализация

`derive` сравнивает все поля. Если часть полей не относится к идентичности значения, реализация пишется вручную:

```rust
use std::collections::HashSet;
use std::hash::{Hash, Hasher};

#[derive(Debug, Clone)]
struct User {
    id: u64,
    name: String,
    last_seen: u64,
}

impl PartialEq for User {
    fn eq(&self, other: &Self) -> bool {
        self.id == other.id
    }
}

impl Eq for User {}

impl Hash for User {
    fn hash<H: Hasher>(&self, state: &mut H) {
        self.id.hash(state);
    }
}

let a = User { id: 1, name: "Аня".into(), last_seen: 100 };
let b = User { id: 1, name: "Аня".into(), last_seen: 250 };
println!("{}", a == b);

let set: HashSet<User> = [a, b].into_iter().collect();
println!("{}", set.len());
```

```output
true
1
```

Правило для `Hash`: если `a == b`, то хеши `a` и `b` обязаны совпадать. Здесь оба трейта смотрят только на `id`, и правило выполнено. Если бы `Eq` сравнивал `id`, а `Hash` хешировал `name`, `HashSet` мог бы хранить два «равных» пользователя или не находить существующего. Компилятор такое несоответствие не ловит.

## Default

```rust
#[derive(Debug, Default)]
struct Options {
    verbose: bool,
    retries: u32,
    name: String,
}

let o = Options { retries: 3, ..Default::default() };
println!("{o:?}");
```

```output
Options { verbose: false, retries: 3, name: "" }
```

Синтаксис `..Default::default()` заполняет оставшиеся поля значениями по умолчанию. Для перечислений `#[derive(Default)]` требует пометить один вариант атрибутом `#[default]`.

## Типичные ошибки

Выводить `Copy` для типа, который может получить поле с данными в куче (`String`, `Vec`). Когда поле появится, `Copy` придётся убрать, а это несовместимое изменение для пользователей.

Реализовать `PartialEq` вручную и оставить `#[derive(Hash)]`. Хеш будет учитывать все поля, равенство — только часть, и правило согласованности нарушится.

Опираться на выведенный `Ord` для перечисления, а потом переставить варианты. Порядок сравнения изменится вместе с порядком объявления.

## Упражнения

1. Добавьте в `Version` поле `pre: Option<String>` и выясните, как выведенный `Ord` упорядочит `None` и `Some`.
2. Реализуйте `Ord` для `Version` вручную так, чтобы версия с `pre` была меньше версии без него.
3. Объявите перечисление `Level { Low, Medium, High }` с `#[derive(Default)]` и сделайте значением по умолчанию `Medium`.

## Источники

- [The Rust Programming Language, Appendix C: Derivable Traits](https://doc.rust-lang.org/book/appendix-03-derivable-traits.html)
- [`std::cmp`](https://doc.rust-lang.org/std/cmp/index.html)
- [`std::hash::Hash`](https://doc.rust-lang.org/std/hash/trait.Hash.html)
- [`f64::total_cmp`](https://doc.rust-lang.org/std/primitive.f64.html#method.total_cmp)
