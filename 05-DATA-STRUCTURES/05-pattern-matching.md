---
id: pattern-matching
type: lesson
title: "Сопоставление с образцом: match, if let, let else"
level: beginner
status: review
prerequisites: [enums, option]
edition: 2024
---

# Сопоставление с образцом: match, if let, let else

Сопоставление с образцом (pattern matching) одновременно проверяет форму значения и достаёт из него части. Образец (pattern) может описывать вариант перечисления, кортеж, структуру, диапазон чисел или срез. В Rust образцы встречаются не только в `match`: в `let`, `if let`, `while let`, `for` и в параметрах функций.

## Что вы узнаете

- Писать образцы для перечислений, структур, кортежей, диапазонов и срезов.
- Добавлять к веткам условия-охранники и привязывать значения через `@`.
- Выбирать между `match`, `if let`, `let else` и `matches!`.

## match

```rust
enum Command {
    Move { x: i32, y: i32 },
    Say(String),
    Quit,
}

fn run(cmd: &Command) -> String {
    match cmd {
        Command::Move { x: 0, y: 0 } => "стоим на месте".to_string(),
        Command::Move { x, y: 0 } => format!("по горизонтали на {x}"),
        Command::Move { x, y } => format!("в ({x}, {y})"),
        Command::Say(text) if text.is_empty() => "молчим".to_string(),
        Command::Say(text) => format!("говорим: {text}"),
        Command::Quit => "выход".to_string(),
    }
}

for c in [
    Command::Move { x: 0, y: 0 },
    Command::Move { x: 5, y: 0 },
    Command::Move { x: 1, y: 2 },
    Command::Say(String::new()),
    Command::Say("hi".into()),
    Command::Quit,
] {
    println!("{}", run(&c));
}
```

```output
стоим на месте
по горизонтали на 5
в (1, 2)
молчим
говорим: hi
выход
```

Ветки проверяются сверху вниз, срабатывает первая подходящая. Литерал в образце (`x: 0`) требует точного значения, имя (`x`) связывает любое. `if text.is_empty()` после образца — охранник: ветка срабатывает, только если условие истинно.

`match` проверяет полноту: каждое возможное значение должно попасть в какую-то ветку. Охранники компилятор при этом не анализирует, поэтому без последней ветки `Command::Say(text)` код не скомпилируется, даже если условия на вид покрывают всё.

## Образцы для чисел, кортежей и срезов

```rust
fn classify(n: i32) -> &'static str {
    match n {
        i32::MIN..=-1 => "отрицательное",
        0 => "ноль",
        1 | 2 | 3 => "маленькое",
        big @ 4.. if big % 2 == 0 => "большое чётное",
        _ => "большое нечётное",
    }
}

fn head(args: &[&str]) -> String {
    match args {
        [] => "пусто".into(),
        [one] => format!("один: {one}"),
        [first, .., last] => format!("от {first} до {last}"),
    }
}

println!("{} {} {}", classify(-7), classify(2), classify(10));
println!("{}", head(&["a", "b", "c"]));
let point = (3, -3);
match point {
    (x, y) if x == -y => println!("на диагонали"),
    _ => println!("не на диагонали"),
}
```

```output
отрицательное маленькое большое чётное
от a до c
на диагонали
```

- `a..=b` — диапазон включительно, `4..` — от 4 и выше.
- `1 | 2 | 3` — любой из вариантов.
- `big @ 4..` проверяет диапазон и одновременно связывает значение с именем.
- `[first, .., last]` — образец среза: `..` пропускает любое количество элементов.
- `_` подходит ко всему и ничего не связывает.

## if let, while let и let else

Когда интересен один вариант, `match` с пустой веткой `_ => {}` избыточен:

```rust
let config_port: Option<u16> = Some(9000);
if let Some(port) = config_port {
    println!("порт {port}");
}

let mut stack = vec![1, 2, 3];
while let Some(top) = stack.pop() {
    print!("{top} ");
}
println!();

fn parse_kv(line: &str) -> Option<(&str, &str)> {
    let Some((key, value)) = line.split_once('=') else {
        return None;
    };
    Some((key.trim(), value.trim()))
}
println!("{:?} {:?}", parse_kv("a = 1"), parse_kv("broken"));
```

```output
порт 9000
3 2 1 
Some(("a", "1")) None
```

`let else` связывает переменные, если образец подошёл, а иначе выполняет блок `else`, который обязан выйти из функции или цикла (`return`, `break`, `continue`, паника). Переменные `key` и `value` после этого доступны до конца функции без лишнего уровня вложенности.

`matches!(значение, образец)` возвращает `bool`: `matches!(c, 'a'..='z' | 'A'..='Z')`.

## Образцы в let и параметрах

Образцы работают везде, где связываются переменные:

```rust
struct Point {
    x: f64,
    y: f64,
}

fn distance(&Point { x, y }: &Point) -> f64 {
    (x * x + y * y).sqrt()
}

let Point { x, .. } = Point { x: 3.0, y: 4.0 };
println!("{x} {}", distance(&Point { x: 3.0, y: 4.0 }));
for (i, ch) in "ab".chars().enumerate() {
    println!("{i}{ch}");
}
```

```output
3 5
0a
1b
```

В `let` и параметрах образец должен подходить всегда (быть неопровержимым). `let Some(x) = opt;` не скомпилируется: значение может оказаться `None`. Для таких случаев есть `let else`.

## Типичные ошибки

Забыть вариант в `match`. Ошибка E0004 `non-exhaustive patterns` перечислит пропущенные варианты. Это не помеха, а подсказка: решите, что делать в каждом случае.

Ставить общую ветку выше частных. В `match n { _ => ..., 0 => ... }` вторая ветка недостижима, и компилятор предупредит `unreachable pattern`.

Ожидать, что имя в образце сравнивается с переменной. В `match x { limit => ... }` имя `limit` — новая переменная, которая подходит к любому значению, а не сравнение с внешней `limit`. Для сравнения используйте охранник: `v if v == limit`, или константу в верхнем регистре.

## Упражнения

1. Напишите функцию, которая по кортежу `(u8, u8, u8)` цвета возвращает «чёрный», «белый», «серый» (все компоненты равны) или «цветной».
2. Перепишите цикл чтения строк вида `key=value` с `match` на `let else`, пропуская некорректные строки через `continue`.
3. Напишите функцию для `&[i32]`, которая с помощью образцов срезов возвращает сумму первых двух элементов или `None`, если их меньше двух.

## Источники

- [The Rust Programming Language, 6.2. The match Control Flow Construct](https://doc.rust-lang.org/book/ch06-02-match.html)
- [The Rust Programming Language, 19. Patterns and Matching](https://doc.rust-lang.org/book/ch19-00-patterns.html)
- [The Rust Reference: Patterns](https://doc.rust-lang.org/reference/patterns.html)
