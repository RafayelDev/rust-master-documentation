---
id: polars
type: lesson
title: "Data frames with Polars"
level: intermediate
status: review
prerequisites: [iterators, closures, hashmap-and-btreemap, data-oriented-design]
edition: 2024
source_hash: "fae5a2156b63"
---

# Data frames with Polars

Polars is a data frame library written in Rust. In Python it's known as a pandas replacement, but it also has a full Rust API. Data is stored by column in the Apache Arrow format, queries run in parallel, and lazy mode optimizes the whole query first and only then reads the data. If you process CSV or Parquet with millions of rows, Polars does it faster than hand-written loops and with less memory.

## What you will learn

- Create tables and read them from files.
- Build queries from expressions: filter, group, aggregate, sort.
- Understand the difference between eager and lazy modes.
- Know when you don't need Polars.

## Adding the dependency

```toml
[dependencies]
polars = { version = "0.50", features = ["lazy", "csv", "parquet"] }
```

Polars is split into many Cargo features. Without `lazy` there's no lazy API, and without `csv` and `parquet` you can't read those formats. A full build compiles slowly, so turn on only what you need.

## A query from expressions

The task: from an orders table, compute for each city the total and the number of orders over 50, sorted by total.

<!-- editorial: ignore-reason needs the polars crate with the lazy feature; the Polars Rust API changes between versions, so check names against the documentation for your version -->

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

`col("amount").gt(lit(50.0))` computes nothing. This expression is a description of a computation over a column. Expressions build up a query plan, and `collect()` executes it. Before execution the optimizer rearranges steps: the filter is pushed down to the data read (predicate pushdown), and only the needed columns are read from the file (projection pushdown). For `LazyCsvReader` or `scan_parquet` this means extra rows and columns never reach memory at all.

`println!("{summary}")` prints a table with a border, column types and the shape. The same query in plain Rust looks like this:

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

For five rows the hand-written code is simpler. Polars starts winning when there are millions of rows and the query has a dozen steps. It spreads the work across cores, works on dense columns without a `HashMap` per row, and you don't have to write each step by hand.

## Eager and lazy modes

`DataFrame` has eager methods: `df.filter(...)`, `df.group_by(...)`. Each step runs immediately and creates an intermediate table. Lazy mode (`df.lazy()`, `LazyFrame`) builds the plan first and executes it as a whole. Prefer lazy mode: it's almost always faster and lets you process files larger than RAM in streaming mode.

You can see the optimized plan with the `explain` method on a `LazyFrame` before calling `collect`.

## Reading and writing files

<!-- editorial: ignore-reason needs the polars crate with the lazy, csv and parquet features and an input file; method names depend on the Polars version -->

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

Parquet stores column types and compresses data. For repeated processing it beats CSV: it reads many times faster, and the schema doesn't have to be guessed.

## Common mistakes

Walking table rows in a loop (`for i in 0..df.height()`) and fetching values one by one. That kills everything Polars is for. Express the computation through expressions over columns.

Turning on every Polars feature "just in case". Compile time and program size grow noticeably.

Copying Python examples. The APIs are similar, but names and signatures differ in Rust, and some Python API features are unavailable in Rust or named differently.

## Exercises

1. Add the average order per city (`mean`) and the city's share of the overall total to the query.
2. Generate a CSV with a million rows and compare the time of the hand-written `HashMap` code with the Polars query in the `release` profile.
3. Print the query plan with `explain` and find where the optimizer moved the filter.

## Sources

- [Polars User Guide](https://docs.pola.rs/)
- [polars crate documentation](https://docs.rs/polars)
- [Apache Arrow: columnar format](https://arrow.apache.org/docs/format/Columnar.html)
