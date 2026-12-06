---
id: exercises-data-structures
type: exercise
title: "Упражнения: данные и коллекции"
level: beginner
status: review
edition: 2024
---

# Упражнения: данные и коллекции

Задачи к главе [«Данные и коллекции»](../../05-DATA-STRUCTURES/README.md): структуры, перечисления, `Option`, сопоставление с образцом, строки, `Vec`, `HashMap`, итераторы. Каждая задача — маленький кусок настоящей программы, а не головоломка.

## Задачи

### 1. Корзина покупок

```rust
#[derive(Debug, Clone, PartialEq)]
struct Item {
    name: String,
    price_cents: u32,
    quantity: u32,
}

struct Cart {
    items: Vec<Item>,
}

impl Cart {
    fn total_cents(&self) -> u32 {
        todo!()
    }

    fn add(&mut self, item: Item) {
        todo!()
    }
}
```

Реализуйте `total_cents` и `add`. Если товар с тем же именем уже есть, `add` увеличивает его количество, а не добавляет вторую строку.

Готово, когда: две добавленные «чай × 2» и «чай × 3» дают одну строку с количеством 5, а `total_cents` написан одной цепочкой итераторов без `mut`.

### 2. Команды из строки

Опишите перечисление `Command` с вариантами `Move { dx: i32, dy: i32 }`, `Say(String)` и `Quit`. Напишите `fn parse(line: &str) -> Option<Command>`, которая понимает строки `move 3 -1`, `say привет мир` и `quit`, а на всё остальное возвращает `None`.

Готово, когда: `parse("move 3 x")` и `parse("")` возвращают `None` без паники, а разбор сделан одним `match` по первому слову.

### 3. Частотный словарь

Для текста `"the cat and the hat and the bat"` постройте `HashMap<&str, usize>` с частотами слов. Выведите три самых частых слова по убыванию частоты, при равной частоте — по алфавиту.

Готово, когда: вывод одинаков при каждом запуске (порядок обхода `HashMap` не определён, сортировка обязательна), а словарь заполняется через `entry().or_insert(0)` или `or_default()`.

### 4. Группировка по ключу

Даны пары «отдел — сотрудник»:

```rust
let staff = [("dev", "Аня"), ("ops", "Борис"), ("dev", "Вера"), ("qa", "Глеб"), ("ops", "Дина")];
```

Соберите `BTreeMap<&str, Vec<&str>>` и напечатайте отделы по алфавиту с сотрудниками через запятую.

Готово, когда: вывод начинается со строки `dev: Аня, Вера`, а вы можете объяснить, почему здесь удобнее `BTreeMap`, чем `HashMap`.

### 5. Окно максимумов

Напишите `fn max_in_windows(data: &[i32], k: usize) -> Vec<i32>`, которая для каждого окна из `k` подряд идущих элементов возвращает его максимум. Для `[1, 3, 2, 5, 4]` и `k = 2` результат — `[3, 3, 5, 5]`.

Готово, когда: решение использует `windows`, а для `k = 0` и для `k` больше длины среза функция возвращает пустой вектор, не паникуя.

## Источники

- [The Rust Programming Language, главы 5, 6 и 8](https://doc.rust-lang.org/book/ch08-00-common-collections.html)
- [Документация `HashMap::entry`](https://doc.rust-lang.org/std/collections/struct.HashMap.html#method.entry)
- [Документация `slice::windows`](https://doc.rust-lang.org/std/primitive.slice.html#method.windows)
