---
id: from-python
type: guide
title: "Rust для программистов на Python"
status: review
---

# Rust для программистов на Python

Если вы пишете на Python, вы уже знаете большую часть того, что нужно: итераторы, замыкания, сопоставление с образцом (`match` появился в Python 3.10), аннотации типов. В Rust типы обязательны и проверяются до запуска, а вместо сборщика мусора действует владение. Эти два отличия объясняют почти все ошибки компилятора, которые вы увидите в первую неделю.

## Соответствие понятий

| Python | Rust | Где читать |
|---|---|---|
| `list` | `Vec<T>` | [«Вектор Vec<T>»](../../05-DATA-STRUCTURES/07-vec.md) |
| `dict`, `set` | `HashMap<K, V>`, `HashSet<T>` | [«HashMap и BTreeMap»](../../05-DATA-STRUCTURES/08-hashmap-and-btreemap.md) |
| `tuple` | кортеж `(A, B)` | [«Кортежи и массивы»](../../03-RUST-FUNDAMENTALS/03-compound-types.md) |
| `str` | `String` (владеет) и `&str` (заимствует) | [«Строки: String, &str и UTF-8»](../../05-DATA-STRUCTURES/06-strings.md) |
| `None` | `Option<T>` | [«Option вместо null»](../../05-DATA-STRUCTURES/04-option.md) |
| `raise` / `try` / `except` | `Result<T, E>` и оператор `?` | [«Result и оператор ?»](../../06-ERROR-HANDLING/02-result-and-question-mark.md) |
| `class` с полями и методами | `struct` и `impl` | [«Структуры»](../../05-DATA-STRUCTURES/01-structs.md), [«Методы и блоки impl»](../../05-DATA-STRUCTURES/02-methods-and-impl.md) |
| протоколы, утиная типизация | трейты | [«Трейты»](../../07-GENERICS-AND-TRAITS/02-traits.md) |
| `with open(...) as f:` | значение закрывается при выходе из области видимости (`Drop`) | [«Drop и RAII»](../../04-OWNERSHIP-SYSTEM/09-drop-and-raii.md) |
| `@dataclass` | `#[derive(Debug, Clone, PartialEq)]` | [«Стандартные трейты: Debug, Clone, PartialEq, Ord, Hash, Default»](../../07-GENERICS-AND-TRAITS/04-standard-traits.md) |
| генераторы, `itertools` | итераторы и их адаптеры | [«Итераторы»](../../05-DATA-STRUCTURES/10-iterators.md) |
| `pip`, `venv`, `requirements.txt` | Cargo, `Cargo.toml`, `Cargo.lock` | [«Пакеты, крейты и модули»](../../12-CARGO-AND-ECOSYSTEM/01-packages-and-crates.md) |
| `pytest` | `cargo test` | [«Модульные тесты»](../../13-TESTING-AND-QUALITY/01-unit-tests.md) |
| `mypy` | компилятор | — |
| `black`, `ruff` | `rustfmt`, `clippy` | [«Линты Clippy и собственные правила проекта»](../../13-TESTING-AND-QUALITY/07-clippy-lints.md) |

## Одна задача на двух языках

Подсчёт слов в тексте. На Python:

```python
from collections import Counter

def top_words(text: str, n: int) -> list[tuple[str, int]]:
    counts = Counter(w.lower() for w in text.split())
    return counts.most_common(n)
```

На Rust то же самое занимает больше строк, потому что сортировку нужно описать явно:

```rust
use std::collections::HashMap;

fn top_words(text: &str, n: usize) -> Vec<(String, usize)> {
    let mut counts: HashMap<String, usize> = HashMap::new();
    for w in text.split_whitespace() {
        *counts.entry(w.to_lowercase()).or_insert(0) += 1;
    }
    let mut pairs: Vec<(String, usize)> = counts.into_iter().collect();
    pairs.sort_by(|a, b| b.1.cmp(&a.1).then(a.0.cmp(&b.0)));
    pairs.truncate(n);
    pairs
}

fn main() {
    let text = "the cat and the dog and the bird";
    println!("{:?}", top_words(text, 2));
}
```

```output
[("the", 3), ("and", 2)]
```

Обратите внимание на три вещи. Функция принимает `&str`: ей не нужно владеть текстом, только читать его. `entry(...).or_insert(0)` — аналог `defaultdict(int)`. Порядок при равных частотах задан явно (`then`), потому что порядок обхода `HashMap` в Rust не определён, в отличие от `dict` в Python 3.7+.

## Что будет непривычно

### Присваивание перемещает значение

В Python `b = a` создаёт вторую ссылку на тот же объект. В Rust для `String`, `Vec` и большинства типов это перемещение: `a` после него использовать нельзя.

```rust,compile_fail,E0382
fn main() {
    let a = vec![1, 2, 3];
    let b = a;
    println!("{:?} {:?}", a, b);
}
```

Если нужны две независимые копии, пишите `a.clone()`. Если нужно, чтобы функция только читала значение, передавайте ссылку `&a`. Подробно — в [«Правила владения»](../../04-OWNERSHIP-SYSTEM/02-ownership-rules.md) и [«Ссылки и заимствование»](../../04-OWNERSHIP-SYSTEM/04-references-and-borrowing.md).

### Целые числа имеют размер

`int` в Python растёт без ограничений. В Rust у каждого целого типа есть диапазон, и переполнение в отладочной сборке вызывает панику, а в release-сборке значение по умолчанию заворачивается. Когда переполнение возможно, проверяйте его явно:

```rust
fn main() {
    let big: u8 = 250;
    println!("{:?}", big.checked_add(10));
    println!("{:?}", big.checked_add(5));
    println!("{}", big.saturating_add(10));
}
```

```output
None
Some(255)
255
```

Для действительно больших чисел есть крейт `num-bigint`. См. [«Арифметика, приведение типов и переполнение»](../../03-RUST-FUNDAMENTALS/08-arithmetic-and-overflow.md).

### Строку нельзя индексировать

`s[0]` в Rust не компилируется: `String` хранит UTF-8, и символ может занимать от одного до четырёх байтов. Используйте `s.chars()` для символов, `s.bytes()` для байтов и срезы по байтовым границам `&s[0..3]`, если границы точно на стыке символов.

### Нет исключений

Функция, которая может не справиться, возвращает `Result`. Оператор `?` пробрасывает ошибку вызывающему, как необработанное исключение поднимается по стеку, но это видно в сигнатуре. Паника (`panic!`) существует, но предназначена для ошибок программиста, а не для ожидаемых ситуаций вроде отсутствующего файла.

### Нет аргументов по умолчанию и именованных аргументов

Вместо `def connect(host, port=5432, timeout=None)` в Rust делают структуру настроек с `Default` или строитель (builder):

```rust
#[derive(Debug)]
struct ConnectOptions {
    host: String,
    port: u16,
    timeout_secs: Option<u64>,
}

impl Default for ConnectOptions {
    fn default() -> Self {
        ConnectOptions { host: "localhost".into(), port: 5432, timeout_secs: None }
    }
}

fn main() {
    let opts = ConnectOptions { port: 6543, ..Default::default() };
    println!("{opts:?}");
}
```

```output
ConnectOptions { host: "localhost", port: 6543, timeout_secs: None }
```

### Изменяемость объявляется

`let x = 5;` нельзя изменить. `let mut x = 5;` можно. То же для ссылок: `&T` только читает, `&mut T` может менять, и в каждый момент у значения есть либо много читателей, либо один писатель.

## Чего ждать по скорости

Код на Rust без особых усилий обычно работает в десятки раз быстрее чистого Python на задачах с циклами и структурами данных. Для кода, который уже проводит время в NumPy или другой библиотеке на C, разница бывает небольшой: горячая часть там уже не на Python. Прежде чем переписывать, измерьте — см. [«Сначала измерить: профилирование»](../../14-PERFORMANCE/01-measure-first.md).

## Куда дальше

- Маршрут «Ускорить существующую программу» в [дорожной карте](../../00-FOUNDATION/roadmap/README.md) и проект [«Проект: ускорить модуль Python с PyO3»](../../18-PRACTICE/projects/06-project-python-extension.md): как переписать одну функцию на Rust и подключить её через PyO3, не трогая остальной код.
- Для веб-сервисов: [«HTTP-сервис на axum»](../../16-SPECIALIZATIONS/backend/02-http-with-axum.md) и [«Сериализация с serde»](../../16-SPECIALIZATIONS/backend/01-serde.md).
- Для анализа данных: [«Обработка таблиц с Polars»](../../16-SPECIALIZATIONS/data-and-ml/01-polars.md) — библиотека таблиц на Rust, у которой есть и интерфейс для Python.
