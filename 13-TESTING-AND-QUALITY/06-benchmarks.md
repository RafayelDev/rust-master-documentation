---
id: benchmarks
type: lesson
title: "Бенчмарки с criterion"
level: intermediate
status: review
prerequisites: [unit-tests, profiles-and-build-config]
edition: 2024
---

# Бенчмарки с criterion

Замер `Instant::now()` вокруг одного вызова почти ничего не говорит. Результат зависит от прогрева кеша, частоты процессора и того, не выкинул ли оптимизатор весь вычисленный код. criterion решает эти задачи: прогревает код, повторяет замер много раз, считает доверительный интервал и сравнивает с прошлым запуском. Встроенный `#[bench]` до сих пор нестабилен, поэтому на стабильном Rust стандартом стал criterion.

## Что вы узнаете

- Писать бенчмарки с criterion и запускать их через `cargo bench`.
- Не давать оптимизатору удалить измеряемый код.
- Сравнивать варианты и параметризовать бенчмарк по размеру входа.
- Читать отчёт и понимать, когда разнице можно верить.

## Почему ручной замер обманывает

```rust
use std::hint::black_box;
use std::time::Instant;

fn sum_squares(v: &[u64]) -> u64 {
    v.iter().map(|x| x * x).sum()
}

let data: Vec<u64> = (0..10_000).collect();

let start = Instant::now();
for _ in 0..1_000 {
    // Без black_box компилятор вправе вычислить результат один раз или не вычислять вовсе.
    black_box(sum_squares(black_box(&data)));
}
let per_iter = start.elapsed() / 1_000;
println!("{per_iter:?} на итерацию");
```

`std::hint::black_box` — подсказка оптимизатору считать значение используемым неизвестным образом. Без неё в release-сборке цикл, результат которого никуда не идёт, может исчезнуть, и вы измерите пустоту. Но даже с `black_box` этот замер не говорит, насколько результат стабилен: одно число без разброса нельзя сравнивать с другим числом.

## Бенчмарк на criterion

```toml
[dev-dependencies]
criterion = "0.5"

[[bench]]
name = "sum"
harness = false
```

`harness = false` отключает встроенный тестовый каркас: `main` для бенчмарка сгенерирует criterion.

<!-- editorial: ignore-reason нужен крейт criterion из dev-dependencies и запуск через cargo bench -->

```rust,ignore
// benches/sum.rs
use criterion::{criterion_group, criterion_main, BenchmarkId, Criterion};
use std::hint::black_box;

fn sum_loop(v: &[u64]) -> u64 {
    let mut s = 0;
    for x in v {
        s += x * x;
    }
    s
}

fn sum_iter(v: &[u64]) -> u64 {
    v.iter().map(|x| x * x).sum()
}

fn bench_sum(c: &mut Criterion) {
    let mut group = c.benchmark_group("sum_squares");
    for size in [100, 10_000, 1_000_000] {
        let data: Vec<u64> = (0..size).collect();
        group.bench_with_input(BenchmarkId::new("loop", size), &data, |b, d| {
            b.iter(|| sum_loop(black_box(d)))
        });
        group.bench_with_input(BenchmarkId::new("iter", size), &data, |b, d| {
            b.iter(|| sum_iter(black_box(d)))
        });
    }
    group.finish();
}

criterion_group!(benches, bench_sum);
criterion_main!(benches);
```

```text
cargo bench                       # все бенчмарки
cargo bench -- sum_squares/iter   # по фильтру
cargo bench -- --save-baseline before
cargo bench -- --baseline before  # сравнить с сохранённым
```

Подготовка данных вынесена за пределы `b.iter`, поэтому в замер попадает только вызов. Если подготовка нужна на каждой итерации (например, функция сортирует вектор на месте), используйте `b.iter_batched`.

## Как читать результат

Для каждого бенчмарка criterion выводит три числа времени: нижнюю границу, оценку и верхнюю границу доверительного интервала. При повторном запуске он добавляет изменение относительно прошлого результата и вывод: улучшение, ухудшение или «нет значимых изменений». HTML-отчёт с графиками лежит в `target/criterion/report/index.html`.

Разнице можно верить, когда интервалы не пересекаются и результат повторяется. Разница в 2% на ноутбуке с браузером в фоне чаще всего шум. Для стабильных замеров закройте тяжёлые программы, подключите питание и не сравнивайте числа, полученные на разных машинах.

## Типичные ошибки

Измерять отладочную сборку. `cargo bench` собирает с профилем `bench`, который наследует `release`; ручные замеры делайте только с `--release`.

Измерять вместе с подготовкой данных. Генерация миллиона чисел занимает больше времени, чем их сумма, и бенчмарк измеряет генератор.

Доверять микробенчмарку больше, чем профилю реального приложения. Функция, которая в бенчмарке стала быстрее на 30%, может занимать 0,1% времени программы. Сначала профилируйте, потом оптимизируйте.

## Упражнения

1. Добавьте criterion в свой проект и сравните два варианта одной функции на трёх размерах входа.
2. Уберите `black_box` из бенчмарка и посмотрите, как изменился результат в release-сборке.
3. Сохраните базовую линию, внесите изменение и сравните с ней через `--baseline`.

## Источники

- [Criterion.rs User Guide](https://bheisler.github.io/criterion.rs/book/)
- [std::hint::black_box](https://doc.rust-lang.org/std/hint/fn.black_box.html)
- [The Cargo Book: `cargo bench`](https://doc.rust-lang.org/cargo/commands/cargo-bench.html)
- [The Rust Performance Book: Benchmarking](https://nnethercote.github.io/perf-book/benchmarking.html)
