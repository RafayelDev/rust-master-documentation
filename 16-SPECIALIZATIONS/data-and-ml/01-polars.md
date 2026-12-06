---
id: polars
type: lesson
title: "Обработка таблиц с Polars"
level: intermediate
status: review
prerequisites: [iterators, closures, hashmap-and-btreemap, data-oriented-design]
edition: 2024
---

# Обработка таблиц с Polars

Polars — библиотека таблиц данных (data frames), написанная на Rust. В Python её знают как замену pandas, но у неё есть и полноценный Rust API. Данные хранятся по столбцам в формате Apache Arrow, запросы выполняются параллельно, а ленивый режим сначала оптимизирует весь запрос и только потом читает данные. Если вы обрабатываете CSV или Parquet на миллионы строк, Polars делает это быстрее ручных циклов и экономнее по памяти.

## Что вы узнаете

- Создавать таблицы и читать их из файлов.
- Строить запросы из выражений: фильтр, группировка, агрегация, сортировка.
- Понимать разницу между немедленным и ленивым режимами.
- Знать, когда Polars не нужен.

## Подключение

```toml
[dependencies]
polars = { version = "0.50", features = ["lazy", "csv", "parquet"] }
```

Polars разбит на множество возможностей Cargo. Без `lazy` нет ленивого API, без `csv` и `parquet` — чтения соответствующих форматов. Полная сборка компилируется долго, поэтому включайте только нужное.

## Запрос из выражений

Задача: по таблице заказов посчитать для каждого города сумму и число заказов дороже 50, отсортировав по сумме.

<!-- editorial: ignore-reason нужен крейт polars с возможностью lazy; Rust API Polars меняется между версиями, сверяйте имена с документацией своей версии -->

```rust,ignore
use polars::prelude::*;

fn main() -> PolarsResult<()> {
    let orders = df!(
        "city" => ["Москва", "Казань", "Москва", "Казань", "Сочи"],
        "amount" => [120.0, 80.0, 200.0, 40.0, 90.0],
    )?;

    let summary = orders
        .lazy()
        .filter(col("amount").gt(lit(50.0)))
        .group_by([col("city")])
        .agg([
            col("amount").sum().alias("total"),
            len().alias("orders"),
        ])
        .sort(["total"], SortMultipleOptions::default().with_order_descending(true))
        .collect()?;

    println!("{summary}");
    Ok(())
}
```

`col("amount").gt(lit(50.0))` ничего не вычисляет. Это выражение — описание вычисления над столбцом. Из выражений собирается план запроса, а `collect()` его выполняет. До выполнения оптимизатор переставляет шаги: фильтр опускается к чтению данных (predicate pushdown), из файла читаются только нужные столбцы (projection pushdown). Для `LazyCsvReader` или `scan_parquet` это означает, что лишние строки и столбцы вообще не попадают в память.

`println!("{summary}")` печатает таблицу с рамкой, типами столбцов и размером. Тот же запрос на обычном Rust выглядит так:

```rust
use std::collections::HashMap;

let cities = ["Москва", "Казань", "Москва", "Казань", "Сочи"];
let amounts = [120.0, 80.0, 200.0, 40.0, 90.0];

let mut groups: HashMap<&str, (f64, u32)> = HashMap::new();
for (city, &amount) in cities.iter().zip(&amounts) {
    if amount > 50.0 {
        let entry = groups.entry(city).or_default();
        entry.0 += amount;
        entry.1 += 1;
    }
}
let mut rows: Vec<_> = groups.into_iter().collect();
rows.sort_by(|a, b| b.1.0.total_cmp(&a.1.0));
for (city, (total, orders)) in rows {
    println!("{city:<7} {total:>6} {orders}");
}
```

```output
Москва     320 2
Сочи        90 1
Казань      80 1
```

Для пяти строк ручной код проще. Polars начинает выигрывать, когда строк миллионы, а запрос состоит из десятка шагов. Он раскладывает работу по ядрам, работает с плотными столбцами без `HashMap` на каждую строку, и вам не нужно писать каждый шаг вручную.

## Немедленный и ленивый режимы

У `DataFrame` есть методы немедленного режима: `df.filter(...)`, `df.group_by(...)`. Каждый шаг выполняется сразу и создаёт промежуточную таблицу. Ленивый режим (`df.lazy()`, `LazyFrame`) сначала строит план и выполняет его целиком. Предпочитайте ленивый режим: он почти всегда быстрее и позволяет обрабатывать файлы больше оперативной памяти в потоковом режиме.

Посмотреть оптимизированный план можно методом `explain` у `LazyFrame` до вызова `collect`.

## Чтение и запись файлов

<!-- editorial: ignore-reason нужен крейт polars с возможностями lazy, csv и parquet и входной файл; имена методов зависят от версии Polars -->

```rust,ignore
let top = LazyCsvReader::new("orders.csv")
    .with_has_header(true)
    .finish()?
    .filter(col("amount").gt(lit(50.0)))
    .select([col("city"), col("amount")])
    .collect()?;

let mut file = std::fs::File::create("top.parquet")?;
ParquetWriter::new(&mut file).finish(&mut top.clone())?;
```

Parquet хранит типы столбцов и сжимает данные. Для повторной обработки он удобнее CSV: читается в разы быстрее, а схему не нужно угадывать.

## Типичные ошибки

Обходить строки таблицы в цикле (`for i in 0..df.height()`) и доставать значения по одному. Это убивает всё, ради чего нужен Polars. Выражайте вычисление через выражения над столбцами.

Включать все возможности Polars «на всякий случай». Время компиляции и размер программы растут заметно.

Копировать примеры для Python. API похожи, но имена и сигнатуры в Rust отличаются, и некоторые возможности Python API в Rust недоступны или называются иначе.

## Упражнения

1. Добавьте в запрос средний чек по городу (`mean`) и долю города в общей сумме.
2. Сгенерируйте CSV на миллион строк и сравните время ручного кода с `HashMap` и запроса Polars в профиле `release`.
3. Выведите план запроса через `explain` и найдите в нём, куда оптимизатор переместил фильтр.

## Источники

- [Polars User Guide](https://docs.pola.rs/)
- [Документация крейта polars](https://docs.rs/polars)
- [Apache Arrow: columnar format](https://arrow.apache.org/docs/format/Columnar.html)
