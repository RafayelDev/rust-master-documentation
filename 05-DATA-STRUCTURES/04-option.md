---
id: option
type: lesson
title: "Option вместо null"
level: beginner
status: review
prerequisites: [enums]
edition: 2024
---

# Option вместо null

В Rust нет `null`. Если значения может не быть, тип говорит об этом явно: `Option<T>`. Это обычное перечисление из стандартной библиотеки с двумя вариантами, `Some(T)` и `None`. Пока значение не извлечено из `Option`, использовать его как `T` нельзя, и ошибка вида «обращение к null» становится ошибкой компиляции.

## Что вы узнаете

- Возвращать `Option` из функций и разбирать его через `match` и `if let`.
- Пользоваться методами `map`, `and_then`, `unwrap_or`, `ok_or` и оператором `?`.
- Выбирать между `unwrap`, `expect` и обработкой `None`.

## Option в стандартной библиотеке

Многие методы возвращают `Option`, когда результата может не быть:

```rust
let v = vec![10, 20, 30];
println!("{:?} {:?}", v.first(), v.get(10));
println!("{:?}", "hello".find('l'));
println!("{:?}", "42".parse::<i32>().ok());
```

```output
Some(10) None
Some(2)
Some(42)
```

Определение самого типа предельно простое:

```rust
enum MyOption<T> {
    Some(T),
    None,
}
let x: MyOption<i32> = MyOption::Some(1);
if let MyOption::Some(n) = x {
    println!("{n}");
}
```

```output
1
```

`Option`, `Some` и `None` импортированы автоматически, поэтому их пишут без префикса.

## Извлечение значения

```rust
fn find_user(id: u32) -> Option<&'static str> {
    match id {
        1 => Some("ann"),
        2 => Some("bob"),
        _ => None,
    }
}

match find_user(1) {
    Some(name) => println!("найден {name}"),
    None => println!("нет такого"),
}

if let Some(name) = find_user(3) {
    println!("найден {name}");
} else {
    println!("3: нет такого");
}

let name = find_user(2).unwrap_or("guest");
println!("{name}");
```

```output
найден ann
3: нет такого
bob
```

`if let` удобен, когда интересен только вариант `Some`. `unwrap_or(значение)` подставляет значение по умолчанию; `unwrap_or_else(|| ...)` вычисляет его, только если нужно; `unwrap_or_default()` берёт `Default::default()`.

## Комбинаторы

Методы `Option` позволяют преобразовать значение, не разбирая его вручную:

```rust
fn parse_port(s: Option<&str>) -> u16 {
    s.map(str::trim)
        .and_then(|t| t.parse::<u16>().ok())
        .filter(|&p| p != 0)
        .unwrap_or(8080)
}

println!("{}", parse_port(Some(" 3000 ")));
println!("{}", parse_port(Some("abc")));
println!("{}", parse_port(Some("0")));
println!("{}", parse_port(None));
```

```output
3000
8080
8080
8080
```

- `map(f)` применяет `f` к значению внутри `Some`, `None` остаётся `None`.
- `and_then(f)` — то же, но `f` сама возвращает `Option`; так цепочка не превращается в `Option<Option<T>>`.
- `filter(p)` превращает `Some` в `None`, если условие не выполнено.
- `ok_or(err)` превращает `Option` в `Result`, чтобы передать причину ошибки дальше.

## Оператор ?

В функции, которая сама возвращает `Option`, оператор `?` извлекает значение из `Some` или сразу возвращает `None`:

```rust
struct Order {
    customer: Option<String>,
}

fn customer_initial(order: Option<&Order>) -> Option<char> {
    let name = order?.customer.as_ref()?;
    name.chars().next()
}

let o = Order { customer: Some("Zoe".into()) };
println!("{:?}", customer_initial(Some(&o)));
println!("{:?}", customer_initial(None));
```

```output
Some('Z')
None
```

`as_ref()` превращает `&Option<String>` в `Option<&String>`, чтобы не перемещать строку из заказа.

## unwrap и expect

`unwrap()` извлекает значение или паникует при `None`. `expect("сообщение")` делает то же с понятным сообщением. Их уместно использовать в тестах, в примерах и там, где `None` означает ошибку в самой программе, а не во входных данных. В последнем случае `expect` с объяснением, почему значение обязано быть, лучше `unwrap`: при панике сообщение покажет, какое предположение нарушилось.

## Типичные ошибки

Писать `if opt.is_some() { let v = opt.unwrap(); ... }`. Это две проверки вместо одной и лишний `unwrap`. Пишите `if let Some(v) = opt`.

Передавать `Option<String>` по значению туда, где нужно только прочитать, и терять исходное значение. Используйте `opt.as_deref()`, чтобы получить `Option<&str>`.

Использовать особые значения-заглушки вместо `Option`: `-1` для «не найдено», пустую строку для «нет имени». Такие значения компилятор не отличает от настоящих.

## Упражнения

1. Напишите `fn last_char(s: &str) -> Option<char>` и примените к ней `map(|c| c.to_ascii_uppercase())`.
2. Перепишите функцию со вложенными `match` по двум `Option` через оператор `?`.
3. Дан `Vec<Option<i32>>`. Посчитайте сумму значений, пропуская `None`, с помощью `iter().flatten()`.

## Источники

- [The Rust Programming Language, 6.1. Defining an Enum: The Option Enum](https://doc.rust-lang.org/book/ch06-01-defining-an-enum.html#the-option-enum-and-its-advantages-over-null-values)
- [`std::option`](https://doc.rust-lang.org/std/option/index.html)
