---
id: rust-from-other-languages
type: lesson
title: "Rust в Python (PyO3), Node.js и других языках"
level: intermediate
status: review
prerequisites: [ffi-exposing-rust, error-design]
edition: 2024
---

# Rust в Python (PyO3), Node.js и других языках

Частый путь Rust в компанию — не переписывание всего, а модуль для горячего места в программе на Python или JavaScript. Так устроены polars, pydantic-core, ruff в мире Python, и SWC, Rspack и Biome в мире JavaScript. Для каждой популярной среды есть инструменты, которые берут на себя C ABI, преобразование типов и сборку пакета.

## Что вы узнаете

- Написать модуль для Python на PyO3 и собрать его через maturin.
- Понимать, какие типы передаются между Python и Rust и чего стоит каждое пересечение границы.
- Знать аналогичные инструменты для Node.js, Ruby, Java и мобильных платформ.

## PyO3 и maturin

```text
pip install maturin
maturin new --bindings pyo3 fastcount
```

<!-- editorial: ignore-reason пример использует внешний крейт pyo3 и собирается через maturin -->
```rust,ignore
use pyo3::prelude::*;
use std::collections::HashMap;

/// Считает частоты слов. Работает без GIL.
#[pyfunction]
fn word_counts(py: Python<'_>, text: String) -> HashMap<String, usize> {
    py.allow_threads(|| {
        let mut counts = HashMap::new();
        for w in text.split_whitespace() {
            *counts.entry(w.to_lowercase()).or_insert(0) += 1;
        }
        counts
    })
}

#[pyfunction]
fn parse_port(s: &str) -> PyResult<u16> {
    s.parse().map_err(|e| pyo3::exceptions::PyValueError::new_err(format!("порт: {e}")))
}

#[pymodule]
fn fastcount(m: &Bound<'_, PyModule>) -> PyResult<()> {
    m.add_function(wrap_pyfunction!(word_counts, m)?)?;
    m.add_function(wrap_pyfunction!(parse_port, m)?)?;
    Ok(())
}
```

```text
maturin develop --release
python -c "import fastcount; print(fastcount.word_counts('a b a'))"
```

- `#[pyfunction]` создаёт обёртку, которая преобразует аргументы из объектов Python в типы Rust и обратно: `str` ↔ `String`/`&str`, `dict` ↔ `HashMap`, `list` ↔ `Vec`.
- `PyResult<T>` и `PyErr` превращаются в исключения Python. Ошибка из `parse_port` придёт в Python как `ValueError`.
- `py.allow_threads` отпускает глобальную блокировку интерпретатора (GIL) на время вычисления, и другие потоки Python продолжают работать.
- `maturin develop` собирает модуль и ставит его в текущее виртуальное окружение; `maturin build --release` собирает колёса (wheel) для публикации на PyPI.

## Стоимость границы

Каждый вызов из Python в Rust стоит преобразования аргументов. Для `String` это копирование всей строки, для `list` из миллиона чисел — создание `Vec` из миллиона элементов. Поэтому выигрыш дают функции, которые делают много работы за один вызов, а не функции, которые вызывают в цикле Python по одной на элемент. Для массивов чисел используйте крейт `numpy` для PyO3: он даёт доступ к буферу массива NumPy без копирования.

## Другие языки

| Среда | Инструмент | Сборка |
|---|---|---|
| Node.js | napi-rs (Node-API) | `@napi-rs/cli`, пакет npm с готовыми двоичными файлами |
| Браузер и Node.js | wasm-bindgen | `wasm-pack`, урок [«wasm-bindgen»](../16-SPECIALIZATIONS/webassembly/02-wasm-bindgen.md) |
| Ruby | magnus, rb-sys | gem с нативным расширением |
| Java, Kotlin | jni | JNI, нужна загрузка библиотеки через `System.loadLibrary` |
| Swift, Kotlin (мобильные) | UniFFI | Генерирует привязки по описанию интерфейса |
| C# | csbindgen, ручной C ABI | P/Invoke |
| Go | C ABI + cgo | `staticlib` и заголовок от cbindgen |

## Типичные ошибки

Вызывать функцию на Rust из Python в цикле по элементам. Накладные расходы на преобразование съедают выигрыш; передавайте весь массив за один вызов.

Держать GIL во время долгих вычислений. Остальные потоки Python будут ждать; используйте `allow_threads`.

Паниковать в функции модуля. PyO3 перехватывает панику и превращает её в `PanicException`, но это сигнал об ошибке в коде, а не способ сообщить о неверных данных. Возвращайте `PyErr`.

## Упражнения

1. Соберите `fastcount` через maturin и сравните время `word_counts` с `collections.Counter` на большом тексте.
2. Добавьте функцию, которая принимает `Vec<f64>` и возвращает среднее, и измерьте, сколько времени уходит на преобразование списка из миллиона чисел.
3. Сделайте то же самое для Node.js через napi-rs.

## Источники

- [The PyO3 user guide](https://pyo3.rs/)
- [Maturin User Guide](https://www.maturin.rs/)
- [NAPI-RS](https://napi.rs/)
- [The UniFFI user guide](https://mozilla.github.io/uniffi-rs/)
