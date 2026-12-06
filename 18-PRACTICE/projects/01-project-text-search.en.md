---
id: project-text-search
type: project
title: "Project: a file search tool"
level: beginner
status: review
prerequisites: [strings, iterators, result-and-question-mark, files-and-processes]
edition: 2024
source_hash: "a54c7dc638b7"
---

# Project: a file search tool

You'll write `seek`, a utility that searches for a string in the files of a directory and prints matches with line numbers, like a simplified `grep -rn`. The task is small, but it has everything real command-line programs are made of: arguments, file system traversal, error handling, exit codes and tests. It's the first project of the common route, after which Rust stops being a set of separate lessons.

## What you will build

The program takes a pattern and a path (a file or a directory, the current one by default), walks directories recursively, and prints the matching lines:

```text
$ seek -i todo src
src/main.rs:12:    // TODO: обработать пустой ввод
src/search.rs:40:    // todo: убрать clone
$ echo $?
0
$ seek нет-такого src
$ echo $?
1
```

Flags:

- `-i`: case-insensitive;
- `-c`: print the number of matches in each file instead of the lines;
- `--`: treat everything after it as the pattern and path, even if it starts with `-`.

Exit codes as in `grep`: `0` means found, `1` not found, `2` an error (no file, bad arguments). Binary files (with a null byte in the first 8 KiB) are skipped. Read errors for individual files are printed to stderr, and the search goes on.

## Requirements

Lessons: ["Strings: String, &str and UTF-8"](../../05-DATA-STRUCTURES/06-strings.en.md), ["Iterators"](../../05-DATA-STRUCTURES/10-iterators.en.md), ["Result and the ? operator"](../../06-ERROR-HANDLING/02-result-and-question-mark.en.md), ["Files, directories and processes"](../../16-SPECIALIZATIONS/systems/02-files-and-processes.en.md), ["Unit tests"](../../13-TESTING-AND-QUALITY/01-unit-tests.en.md), ["Integration tests"](../../13-TESTING-AND-QUALITY/02-integration-tests.en.md).

Crates are optional: everything can be done with `std`. If you want to parse arguments with `clap`, read ["A command-line tool with clap"](../../16-SPECIALIZATIONS/systems/01-cli-with-clap.en.md). But it makes sense to write the first version by hand with `std::env::args` to see what `clap` does for you.

## Milestones

### 1. Searching one text

Write a function `fn search<'a>(pattern: &str, text: &'a str, ignore_case: bool) -> Vec<(usize, &'a str)>` that returns line numbers (starting at one) and the lines themselves. Cover it with unit tests: a match on the first and last line, no matches, case, Cyrillic.

Done when: `cargo test` passes, and the function allocates no memory for copies of lines, only for the result vector.

### 2. Arguments and configuration

Describe `struct Config { pattern: String, path: PathBuf, ignore_case: bool, count_only: bool }` and a function `Config::from_args(args: impl Iterator<Item = String>) -> Result<Config, String>`. Taking an iterator rather than reading `env::args` inside is what makes the function testable.

Done when: an unknown flag and a missing pattern give a clear error and code `2`, and tests check the parsing without running the program.

### 3. One file

Read a file, find matches, print them in the `path:number:line` format. Handle a file that isn't UTF-8 with `String::from_utf8_lossy` or skip it with a warning. Decide for yourself and explain the choice in a comment.

Done when: `seek fn src/main.rs` prints the same lines as `grep -n fn src/main.rs`.

### 4. Recursive traversal

Walk a directory recursively with `std::fs::read_dir`. Skip hidden directories (`.git`, `target`) and binary files. Print an access error for a single file to stderr and continue.

Done when: searching the project directory doesn't go into `target` and `.git`, and a directory without read permission doesn't stop the program.

### 5. Exit codes and `-c`

Return a `std::process::ExitCode` from `main`. Add `-c`.

Done when: `seek pattern path; echo $?` (in PowerShell, `$LASTEXITCODE`) gives 0, 1 and 2 in the corresponding cases.

### 6. Extras

- Parallel search across files with `std::thread::scope` or Rayon. Compare the time on a large directory.
- Traversal with the `ignore` crate, which respects `.gitignore`.
- Highlighting the match in color, only when the output goes to a terminal (`std::io::IsTerminal`).

## How to check the result

- `cargo test` passes: unit tests for `search` and `Config`, and integration tests in `tests/` that run the built program (`env!("CARGO_BIN_EXE_seek")`) on a prepared directory in `tests/fixtures`.
- On your project's directory the output of `seek -i todo .` matches `grep -rni todo . --exclude-dir=target --exclude-dir=.git` up to the order of files.
- `cargo clippy -- -D warnings` gives no warnings.
- For a 100 MB file memory use doesn't grow with the file size if you read line by line through a `BufReader`. Check with the task manager or `/usr/bin/time -v`.

## Sources

- [The Rust Programming Language, chapter 12: An I/O Project](https://doc.rust-lang.org/book/ch12-00-an-io-project.html)
- [`std::fs::read_dir` documentation](https://doc.rust-lang.org/std/fs/fn.read_dir.html)
- [`std::process::ExitCode` documentation](https://doc.rust-lang.org/std/process/struct.ExitCode.html)
- [ignore crate documentation](https://docs.rs/ignore)
