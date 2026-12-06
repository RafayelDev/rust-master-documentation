---
id: cli-with-clap
type: lesson
title: "Утилита командной строки с clap"
level: intermediate
status: review
prerequisites: [structs, enums, application-errors-and-config]
edition: 2024
---

# Утилита командной строки с clap

`std::env::args()` отдаёт аргументы как строки, а дальше всё приходится делать самому: флаги, значения по умолчанию, подкоманды, справку, сообщения об ошибках. Крейт `clap` с атрибутом `derive` строит всё это по описанию структуры: поля становятся аргументами, комментарии `///` — справкой, а типы полей определяют, как разбирать значения. Этот урок собирает небольшую утилиту и показывает, как устроить её код.

## Что вы узнаете

- Описывать аргументы структурой с `#[derive(Parser)]`.
- Добавлять подкоманды через перечисление.
- Брать значения из переменных окружения и задавать значения по умолчанию.
- Делать удобную для скриптов утилиту: коды возврата, stdout для данных, stderr для сообщений.

## Аргументы как структура

```toml
[dependencies]
clap = { version = "4", features = ["derive", "env"] }
anyhow = "1"
```

<!-- editorial: ignore-reason нужен крейт clap из зависимостей, а функции count и top находятся в остальном коде утилиты -->

```rust,ignore
use std::path::PathBuf;

use clap::{Parser, Subcommand, ValueEnum};

/// Подсчёт строк, слов и байтов в файлах.
#[derive(Parser, Debug)]
#[command(version, about)]
struct Cli {
    /// Подробный вывод (можно повторить: -vv)
    #[arg(short, long, action = clap::ArgAction::Count, global = true)]
    verbose: u8,

    #[command(subcommand)]
    command: Command,
}

#[derive(Subcommand, Debug)]
enum Command {
    /// Посчитать статистику для файлов
    Count {
        /// Файлы для обработки; `-` означает стандартный ввод
        #[arg(required = true)]
        files: Vec<PathBuf>,

        /// Формат вывода
        #[arg(short, long, value_enum, default_value_t = Format::Text, env = "WC_FORMAT")]
        format: Format,
    },
    /// Показать самые частые слова
    Top {
        file: PathBuf,
        #[arg(short = 'n', long, default_value_t = 10)]
        limit: usize,
    },
}

#[derive(ValueEnum, Clone, Copy, Debug)]
enum Format {
    Text,
    Json,
}

fn main() -> anyhow::Result<()> {
    let cli = Cli::parse();
    match cli.command {
        Command::Count { files, format } => count(&files, format, cli.verbose),
        Command::Top { file, limit } => top(&file, limit),
    }
}
```

Из этого описания clap выводит справку `--help`, версию `--version` из `Cargo.toml`, проверку типов (`-n abc` даст ошибку с подсказкой), допустимые значения `--format text|json` и вариант с переменной окружения `WC_FORMAT`. При ошибке разбора `Cli::parse()` печатает сообщение в stderr и завершает программу с кодом 2.

## Ядро без clap

Структура `Cli` — только вход. Логику держите в функциях, которые принимают обычные типы, а не `Cli`: их можно тестировать без разбора аргументов и вызывать из другой программы.

```rust
use std::io::{self, BufRead, Write};

#[derive(Debug, Default, PartialEq)]
struct Counts {
    lines: usize,
    words: usize,
    bytes: usize,
}

fn count_reader(mut r: impl BufRead) -> io::Result<Counts> {
    let mut c = Counts::default();
    let mut line = String::new();
    while r.read_line(&mut line)? != 0 {
        c.lines += 1;
        c.words += line.split_whitespace().count();
        c.bytes += line.len();
        line.clear();
    }
    Ok(c)
}

fn print_counts(out: &mut impl Write, name: &str, c: &Counts, json: bool) -> io::Result<()> {
    if json {
        writeln!(out, r#"{{"file":{name:?},"lines":{},"words":{},"bytes":{}}}"#, c.lines, c.words, c.bytes)
    } else {
        writeln!(out, "{:>6} {:>6} {:>6} {name}", c.lines, c.words, c.bytes)
    }
}

let input = "первая строка\nвторая\n";
let c = count_reader(input.as_bytes()).unwrap();
let mut out = io::stdout().lock();
print_counts(&mut out, "пример.txt", &c, false).unwrap();
print_counts(&mut out, "пример.txt", &c, true).unwrap();
```

```output
     2      3     39 пример.txt
{"file":"пример.txt","lines":2,"words":3,"bytes":39}
```

`count_reader` принимает любой `BufRead`, поэтому одна функция работает с файлом (`BufReader::new(File::open(path)?)`), со стандартным вводом (`io::stdin().lock()`) и с байтами в тесте. `print_counts` пишет в `impl Write`: в программе это `stdout`, в тесте — `Vec<u8>`.

## Правила хорошей утилиты

- Данные в stdout, сообщения и ошибки в stderr. Тогда `wc count *.txt > stats.txt` не смешает статистику с предупреждениями.
- Код возврата: 0 — успех, 1 — ошибка работы, 2 — неправильные аргументы (так делает clap). Скрипты проверяют именно его.
- Блокировка stdout один раз (`stdout().lock()`) и `BufWriter` при большом выводе. Иначе каждая строка — отдельный системный вызов.
- Обработка закрытого канала: при `wc ... | head -1` запись в stdout вернёт ошибку `BrokenPipe`. Программа должна завершиться тихо, а не печатать панику.
- Цветной вывод только в терминал: проверяйте `std::io::IsTerminal` и переменную `NO_COLOR`.

## Типичные ошибки

Вызывать `println!` в цикле с миллионом строк. Каждый вызов блокирует stdout заново; заблокируйте один раз и оберните в `BufWriter`.

Делать `unwrap()` на ошибках ввода-вывода. Пользователь видит панику с номером строки исходника вместо «файл не найден: data.csv».

Передавать `Cli` вглубь программы. Логика оказывается привязанной к clap, и её нельзя вызвать без командной строки.

## Упражнения

1. Соберите утилиту из урока, добавив функции `count` и `top`, и проверьте `--help` для корневой команды и подкоманд.
2. Добавьте флаг `--total`, который печатает итоговую строку для нескольких файлов.
3. Сделайте так, чтобы `wc count big.txt | head -1` завершалась без сообщения об ошибке.

## Источники

- [Документация крейта clap](https://docs.rs/clap)
- [clap: Derive Tutorial](https://docs.rs/clap/latest/clap/_derive/_tutorial/index.html)
- [Command Line Applications in Rust](https://rust-cli.github.io/book/)
- [std::io::IsTerminal](https://doc.rust-lang.org/std/io/trait.IsTerminal.html)
