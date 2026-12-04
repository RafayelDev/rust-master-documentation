---
id: exercises-ownership
type: exercise
title: "Упражнения: владение и заимствование"
level: beginner
status: review
edition: 2024
---

# Упражнения: владение и заимствование

Задачи к урокам [«Правила владения»](../../04-OWNERSHIP-SYSTEM/02-ownership-rules.md) и [«Ссылки и заимствование»](../../04-OWNERSHIP-SYSTEM/04-references-and-borrowing.md). Решайте по порядку: каждая следующая опирается на предыдущие. Код вставляйте в функцию `main` нового проекта Cargo. Решения с объяснениями — в [наборе решений](../solutions/02-solutions-ownership.md).

## Задачи

### 1. Строка после вызова

Этот код не компилируется с ошибкой E0382:

```rust,compile_fail,E0382
fn print_len(s: String) {
    println!("{}", s.len());
}

let s = String::from("ownership");
print_len(s);
print_len(s);
```

Измените только сигнатуру `print_len` и места вызова так, чтобы программа напечатала `9` дважды. `clone` не используйте.

Готово, когда: код компилируется, печатает две строки `9`, и вы можете объяснить, почему первый вариант перемещал строку.

### 2. Первый элемент и `push`

```rust,compile_fail,E0502
let mut v = vec![1, 2, 3];
let first = &v[0];
v.push(4);
println!("{first} {v:?}");
```

Исправьте код так, чтобы он напечатал `1 [1, 2, 3, 4]`. Порядок операций `push` и `println!` сохраните.

Готово, когда: программа печатает нужную строку, и вы можете сказать, что случилось бы со ссылкой `first`, если бы компилятор пропустил исходный код.

### 3. Поменять концы местами

Допишите функцию, которая меняет местами первый и последний элементы вектора:

```rust
fn swap_ends(v: &mut Vec<i32>) {
    todo!()
}
```

Для `vec![1, 2, 3, 4]` после вызова должно получиться `[4, 2, 3, 1]`. Пустой вектор и вектор из одного элемента функция оставляет без изменений и не паникует.

Готово, когда: все три случая работают, а функция не возвращает вектор, а меняет его через ссылку.

### 4. Порядок уничтожения

Не запуская код, запишите, что он напечатает:

```rust
struct Noisy(&'static str);

impl Drop for Noisy {
    fn drop(&mut self) {
        println!("drop {}", self.0);
    }
}

fn take(n: Noisy) {
    println!("take {}", n.0);
}

let a = Noisy("a");
let _b = Noisy("b");
take(a);
println!("after take");
```

Готово, когда: вы записали четыре строки вывода, сверили их с настоящим выводом и объяснили, почему `drop a` стоит раньше `after take`.

## Источники

- [The Rust Programming Language, глава 4](https://doc.rust-lang.org/book/ch04-00-understanding-ownership.html)
- [Документация `Vec::swap`](https://doc.rust-lang.org/std/vec/struct.Vec.html#method.swap)
