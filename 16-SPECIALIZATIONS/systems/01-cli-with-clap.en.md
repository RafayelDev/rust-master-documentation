---
id: cli-with-clap
type: lesson
title: "A command-line tool with clap"
level: intermediate
status: review
prerequisites: [structs, enums, application-errors-and-config]
edition: 2024
source_hash: "f12c2db9ef35"
---

# A command-line tool with clap

`std::env::args()` gives you arguments as strings, and everything else is up to you: flags, defaults, subcommands, help, error messages. The `clap` crate with the `derive` feature builds all of that from a struct description: fields become arguments, `///` comments become help, and field types determine how values are parsed. This lesson builds a small utility and shows how to organize its code.

## What you will learn

- Describe arguments with a `#[derive(Parser)]` struct.
- Add subcommands with an enum.
- Take values from environment variables and set defaults.
- Make a script-friendly utility: exit codes, stdout for data, stderr for messages.

## Arguments as a struct

```toml
[dependencies]
clap = { version = "4", features = ["derive", "env"] }
anyhow = "1"
```

<!-- editorial: ignore-reason needs the clap crate from dependencies, and the count and top functions live in the rest of the utility's code -->

```rust,ignore
use std::path::PathBuf;

use clap::{Parser, Subcommand, ValueEnum};

/// Counts lines, words and bytes in files.
#[derive(Parser, Debug)]
#[command(version, about)]
struct Cli {
    /// Verbose output (can be repeated: -vv)
    #[arg(short, long, action = clap::ArgAction::Count, global = true)]
    verbose: u8,

    #[command(subcommand)]
    command: Command,
}

#[derive(Subcommand, Debug)]
enum Command {
    /// Count statistics for files
    Count {
        /// Files to process; `-` means standard input
        #[arg(required = true)]
        files: Vec<PathBuf>,

        /// Output format
        #[arg(short, long, value_enum, default_value_t = Format::Text, env = "WC_FORMAT")]
        format: Format,
    },
    /// Show the most frequent words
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

From this description clap derives `--help`, `--version` from `Cargo.toml`, type checking (`-n abc` gives an error with a hint), allowed values `--format text|json`, and the `WC_FORMAT` environment variable option. On a parse error, `Cli::parse()` prints a message to stderr and exits with code 2.

## A core without clap

The `Cli` struct is only the input. Keep the logic in functions that take ordinary types, not `Cli`: they can be tested without argument parsing and called from another program.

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

`count_reader` takes any `BufRead`, so one function works with a file (`BufReader::new(File::open(path)?)`), with standard input (`io::stdin().lock()`), and with bytes in a test. `print_counts` writes to `impl Write`: in the program that's `stdout`, in a test a `Vec<u8>`.

## Rules for a good utility

- Data goes to stdout, messages and errors to stderr. Then `wc count *.txt > stats.txt` won't mix statistics with warnings.
- Exit code: 0 for success, 1 for a runtime error, 2 for bad arguments (that's what clap does). Scripts check exactly this.
- Lock stdout once (`stdout().lock()`) and use a `BufWriter` for large output. Otherwise every line is a separate system call.
- Handle a closed pipe: with `wc ... | head -1`, writing to stdout returns a `BrokenPipe` error. The program should exit quietly rather than print a panic.
- Colored output only to a terminal: check `std::io::IsTerminal` and the `NO_COLOR` variable.

## Common mistakes

Calling `println!` in a loop over a million lines. Each call locks stdout again; lock it once and wrap it in a `BufWriter`.

Calling `unwrap()` on I/O errors. The user sees a panic with a source line number instead of "file not found: data.csv".

Passing `Cli` deep into the program. The logic becomes tied to clap and can't be called without a command line.

## Exercises

1. Build the utility from the lesson, adding the `count` and `top` functions, and check `--help` for the root command and the subcommands.
2. Add a `--total` flag that prints a summary line for several files.
3. Make `wc count big.txt | head -1` exit without an error message.

## Sources

- [clap crate documentation](https://docs.rs/clap)
- [clap: Derive Tutorial](https://docs.rs/clap/latest/clap/_derive/_tutorial/index.html)
- [Command Line Applications in Rust](https://rust-cli.github.io/book/)
- [std::io::IsTerminal](https://doc.rust-lang.org/std/io/trait.IsTerminal.html)
