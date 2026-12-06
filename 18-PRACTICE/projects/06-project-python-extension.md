---
id: project-python-extension
type: project
title: "Проект: ускорить модуль Python с PyO3"
level: intermediate
status: review
prerequisites: [measure-first, rewriting-hot-paths, rust-from-other-languages, rayon, benchmarks]
edition: 2024
---

# Проект: ускорить модуль Python с PyO3

Вы возьмёте медленную функцию из программы на Python, перепишете её на Rust и подключите обратно как обычный модуль, который ставится через `pip`. Код на Python вокруг неё не меняется. Это самый частый сценарий, ради которого Rust приходят изучать: не переписывать всё, а заменить одно горячее место и доказать замером, что замена того стоила.

## Что вы построите

Рабочий пример — подсчёт частоты слов в большом наборе текстов. На Python это выглядит невинно:

```python
import re
from collections import Counter

WORD = re.compile(r"\w+")

def word_counts(texts: list[str]) -> dict[str, int]:
    c = Counter()
    for t in texts:
        c.update(w.lower() for w in WORD.findall(t))
    return dict(c)
```

Вы сделаете пакет `fastwords` с функцией с той же сигнатурой и тем же результатом:

```text
$ maturin develop --release
$ python bench.py
python:   word_counts  N.NN s
fastwords.word_counts  N.NN s  (×K)
results equal: True
```

Вместо `N.NN` и `K` будут ваши числа, и именно их вы запишете в README. Насколько вырастет скорость, заранее сказать нельзя: это зависит от корпуса и машины. Если вы ускоряете собственный код, а не этот пример, подойдёт любая чистая функция, которая занимает заметную долю времени по профилировщику.

## Требования

Уроки: [«Сначала измерить: профилирование»](../../14-PERFORMANCE/01-measure-first.md), [«Переписать горячий участок на Rust: методика»](../../14-PERFORMANCE/07-rewriting-hot-paths.md), [«Rust в Python (PyO3), Node.js и других языках»](../../11-UNSAFE-AND-FFI/08-rust-from-other-languages.md), [«Строки: String, &str и UTF-8»](../../05-DATA-STRUCTURES/06-strings.md), [«HashMap и BTreeMap»](../../05-DATA-STRUCTURES/08-hashmap-and-btreemap.md), [«Параллельная обработка данных с Rayon»](../../10-CONCURRENCY-AND-ASYNC/07-rayon.md), [«Бенчмарки с criterion»](../../13-TESTING-AND-QUALITY/06-benchmarks.md).

Инструменты: Python 3.9+, `maturin` (`pip install maturin`), виртуальное окружение. Крейты: `pyo3` с функцией `extension-module`; `rayon` для этапа 5.

## Этапы

### 1. Измерьте до того, как писать на Rust

Соберите корпус: например, 50 000 абзацев из любого открытого набора текстов, сохранённых в файл. Напишите `bench.py`, который загружает корпус, вызывает функцию пять раз и печатает лучшее время. Запустите `python -m cProfile` или `py-spy` на всей программе, в которой живёт функция, и убедитесь, что она действительно горячая.

Готово, когда: у вас есть число «столько секунд из общего времени программы уходит на эту функцию». Если доля меньше 20%, ускорение функции в десять раз даст программе меньше 20% — решите, стоит ли продолжать.

### 2. Пустой модуль

`maturin new -b pyo3 fastwords`, функция `#[pyfunction] fn hello() -> &'static str`, `maturin develop`, вызов из Python.

Готово, когда: `python -c "import fastwords; print(fastwords.hello())"` работает в виртуальном окружении.

### 3. Прямой перенос

`fn word_counts(texts: Vec<String>) -> HashMap<String, usize>`. PyO3 сам преобразует `list[str]` и `dict`. Разбиение на слова повторите в точности: `\w` в Python — это буквы, цифры и `_` по Unicode, то есть `char::is_alphanumeric() || c == '_'` близко, но проверьте на тестах. `lower()` в Python и `to_lowercase()` в Rust совпадают не для всех символов (например, `İ`).

Готово, когда: тест на Python (`pytest`) сравнивает результаты двух реализаций на всём корпусе и на наборе краевых случаев: пустая строка, только знаки препинания, кириллица, `İstanbul`, эмодзи.

### 4. Уберите лишние копии

`Vec<String>` копирует каждую строку из Python в Rust. Принимайте `Vec<PyBackedStr>` или `&Bound<'_, PyList>` и читайте строки без копирования. Внутри функции не создавайте `String` на каждое слово: ищите в `HashMap<String, usize>` по `&str` через `entry_ref` из `hashbrown` или `get_mut` с откатом на вставку.

Готово, когда: замер показывает, сколько дал этот этап относительно прямого переноса. Запишите оба числа.

### 5. Параллельность и GIL

Отпустите GIL на время вычисления (`py.allow_threads(|| ...)`; в новых версиях PyO3 метод может называться иначе, сверьтесь с документацией вашей версии). Разбейте тексты на части, посчитайте в каждой через `rayon` свой `HashMap` и слейте их.

Готово, когда: на машине с 8 ядрами функция быстрее однопоточной версии, а Python-потоки, работающие параллельно с ней, не замирают.

### 6. Колёса и CI

`maturin build --release` даёт `.whl`. Настройте GitHub Actions через `maturin generate-ci github`: колёса для Linux, macOS и Windows.

Готово, когда: `pip install fastwords-*.whl` в чистом окружении на другой машине работает без установленного Rust.

### 7. Дополнительно

- Отдайте результат в виде `numpy`-массива через крейт `numpy`, если дальше он идёт в численный код.
- Сравните с той же функцией на Cython и на `numba`, если она числовая.

## Как проверить результат

- `pytest` сравнивает результаты Python и Rust на корпусе и краевых случаях: они равны.
- `bench.py` печатает время обеих реализаций на одном корпусе; README содержит таблицу по этапам 3–5 с описанием машины.
- `cargo test` для чистой Rust-логики, вынесенной в функции без `pyo3`, и `cargo clippy -- -D warnings`.
- Время всей программы, а не только функции, уменьшилось. Запишите и это число: оно и есть результат проекта.

## Источники

- [Руководство PyO3](https://pyo3.rs/)
- [Документация maturin](https://www.maturin.rs/)
- [Документация модуля `re` в Python: синтаксис `\w`](https://docs.python.org/3/library/re.html#regular-expression-syntax)
- [Документация `char::to_lowercase`](https://doc.rust-lang.org/std/primitive.char.html#method.to_lowercase)
