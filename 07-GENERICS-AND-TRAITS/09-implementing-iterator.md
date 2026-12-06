---
id: implementing-iterator
type: lesson
title: "Реализация Iterator"
level: intermediate
status: review
prerequisites: [iterators, associated-items]
edition: 2024
---

# Реализация Iterator

Чтобы ваш тип работал с `for`, `map`, `filter`, `collect` и десятками других адаптеров, достаточно реализовать один метод: `next`. Всё остальное `Iterator` даёт реализациями по умолчанию.

## Что вы узнаете

- Реализовать `Iterator` для собственного типа.
- Реализовать `IntoIterator`, чтобы коллекция работала в `for` по значению и по ссылке.
- Создавать простые итераторы без нового типа через `std::iter::from_fn` и `successors`.

## Один метод

```rust
struct Fibonacci {
    curr: u64,
    next: u64,
}

impl Iterator for Fibonacci {
    type Item = u64;

    fn next(&mut self) -> Option<u64> {
        let value = self.curr;
        let new_next = self.curr.checked_add(self.next)?;
        self.curr = self.next;
        self.next = new_next;
        Some(value)
    }
}

fn fibonacci() -> Fibonacci {
    Fibonacci { curr: 0, next: 1 }
}

let first: Vec<u64> = fibonacci().take(10).collect();
println!("{first:?}");

let even_sum: u64 = fibonacci().take_while(|&x| x < 4_000_000).filter(|x| x % 2 == 0).sum();
println!("{even_sum}");
println!("{}", fibonacci().count());
```

```output
[0, 1, 1, 2, 3, 5, 8, 13, 21, 34]
4613732
92
```

`next` возвращает `Some(значение)`, пока элементы есть, и `None`, когда они кончились. Здесь последовательность заканчивается, когда следующее число не помещается в `u64`: `checked_add` вернёт `None`, и `?` завершит итерацию. Поэтому `count()` возвращает 92, а не зависает.

Итератор, который никогда не возвращает `None`, тоже допустим. Тогда пользователь ограничивает его сам через `take`, `take_while` или `find`.

## IntoIterator для коллекции

`for x in collection` вызывает `IntoIterator::into_iter(collection)`. Чтобы своя коллекция работала в `for`, реализуйте `IntoIterator`, обычно для значения и для ссылки:

```rust
struct Playlist {
    tracks: Vec<String>,
}

impl IntoIterator for Playlist {
    type Item = String;
    type IntoIter = std::vec::IntoIter<String>;
    fn into_iter(self) -> Self::IntoIter {
        self.tracks.into_iter()
    }
}

impl<'a> IntoIterator for &'a Playlist {
    type Item = &'a String;
    type IntoIter = std::slice::Iter<'a, String>;
    fn into_iter(self) -> Self::IntoIter {
        self.tracks.iter()
    }
}

let list = Playlist { tracks: vec!["Intro".into(), "Outro".into()] };
for t in &list {
    print!("{t} ");
}
println!();
let owned: Vec<String> = list.into_iter().map(|t| t.to_uppercase()).collect();
println!("{owned:?}");
```

```output
Intro Outro 
["INTRO", "OUTRO"]
```

Здесь итератор берётся у внутреннего `Vec`, и писать свой тип не нужно. Реализация для `&'a Playlist` позволяет писать `for t in &list` и не забирать коллекцию.

## Итератор без нового типа

Для разовых последовательностей можно обойтись замыканием:

```rust
use std::iter;

let mut n = 0;
let squares: Vec<u32> = iter::from_fn(|| {
    n += 1;
    if n <= 5 { Some(n * n) } else { None }
})
.collect();
println!("{squares:?}");

let powers: Vec<u32> = iter::successors(Some(1u32), |&x| x.checked_mul(10)).collect();
println!("{powers:?}");
```

```output
[1, 4, 9, 16, 25]
[1, 10, 100, 1000, 10000, 100000, 1000000, 10000000, 100000000, 1000000000]
```

`from_fn` вызывает замыкание на каждом шаге. `successors` строит следующий элемент из предыдущего и останавливается на первом `None`.

## Что ещё можно переопределить

Методы по умолчанию работают через `next`, и для большинства типов этого достаточно. Иногда стоит переопределить `size_hint`: тогда `collect` в `Vec` сразу выделит память нужного объёма. Если точное число элементов известно, реализуйте также `ExactSizeIterator`, и у итератора появится `len()`. Для итераторов, которые умеют идти с конца, есть `DoubleEndedIterator` с методом `next_back`, он даёт `rev()`.

## Типичные ошибки

Хранить в итераторе ссылку на коллекцию и одновременно пытаться её менять. Это нарушает правила заимствования; итератору нужно либо владеть данными, либо только читать их.

Возвращать `Some` после `None`. Большинство адаптеров считают, что после `None` итератор закончился, но не все проверяют это. Если такое поведение возможно, вызывающий код должен использовать `.fuse()`.

Писать свой итератор там, где хватит адаптеров. `(1..).map(|n| n * n).take_while(...)` часто короче отдельного типа.

## Упражнения

1. Напишите итератор `Countdown(u32)`, который выдаёт числа от n до 1.
2. Реализуйте для него `DoubleEndedIterator` и проверьте `rev()`.
3. Реализуйте `IntoIterator for &mut Playlist` с `Item = &mut String` и сделайте все названия заглавными в цикле `for`.

## Источники

- [The Rust Programming Language, 13.2. Processing a Series of Items with Iterators](https://doc.rust-lang.org/book/ch13-02-iterators.html)
- [`std::iter`](https://doc.rust-lang.org/std/iter/index.html)
- [`std::iter::Iterator`](https://doc.rust-lang.org/std/iter/trait.Iterator.html)
- [`std::iter::IntoIterator`](https://doc.rust-lang.org/std/iter/trait.IntoIterator.html)
