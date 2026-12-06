---
id: files-and-processes
type: lesson
title: "Files, directories and processes"
level: intermediate
status: review
prerequisites: [result-and-question-mark, cli-with-clap]
edition: 2024
source_hash: "71bb1dcd75f2"
---

# Files, directories and processes

The `std::fs`, `std::io` and `std::process` modules cover most of what a system utility needs: reading and writing files, walking directories, running other programs. Their API works the same way on Linux, macOS and Windows, but platform differences show through in paths, permissions and behavior under concurrent writes. This lesson shows the typical operations and the places where mistakes are common.

## What you will learn

- Read and write files whole and as streams, with buffering.
- Work with paths through `Path` and `PathBuf`, not strings.
- Walk a directory and write files atomically.
- Run processes, feed them input and read their output.

## Files and directories

```rust
use std::fs::{self, File};
use std::io::{self, BufRead, BufReader, BufWriter, Write};
use std::path::{Path, PathBuf};

fn write_atomically(path: &Path, contents: &str) -> io::Result<()> {
    // Write to a temporary file next to it and rename: a reader sees
    // either the old contents or the new, never half of it.
    let tmp = path.with_extension("tmp");
    {
        let mut w = BufWriter::new(File::create(&tmp)?);
        w.write_all(contents.as_bytes())?;
        w.flush()?;
        w.get_ref().sync_all()?;
    }
    fs::rename(&tmp, path)
}

fn count_lines(path: &Path) -> io::Result<usize> {
    let reader = BufReader::new(File::open(path)?);
    let mut n = 0;
    for line in reader.lines() {
        line?;
        n += 1;
    }
    Ok(n)
}

fn main() -> io::Result<()> {
    let dir: PathBuf = std::env::temp_dir().join(format!("rmd-files-{}", std::process::id()));
    fs::create_dir_all(dir.join("logs"))?;

    write_atomically(&dir.join("config.toml"), "port = 8080\n")?;
    fs::write(dir.join("logs/app.log"), "старт\nзапрос\nстоп\n")?;

    let mut entries: Vec<String> = Vec::new();
    for entry in fs::read_dir(&dir)? {
        let entry = entry?;
        let kind = if entry.file_type()?.is_dir() { "каталог" } else { "файл" };
        entries.push(format!("{kind}: {}", entry.file_name().to_string_lossy()));
    }
    entries.sort();
    for e in &entries {
        println!("{e}");
    }

    println!("строк в логе: {}", count_lines(&dir.join("logs").join("app.log"))?);
    println!("размер config.toml: {} байт", fs::metadata(dir.join("config.toml"))?.len());

    match File::open(dir.join("нет-такого")) {
        Err(e) if e.kind() == io::ErrorKind::NotFound => println!("нет файла: {}", e.kind()),
        other => println!("неожиданно: {other:?}"),
    }

    fs::remove_dir_all(&dir)
}
```

```output
каталог: logs
файл: config.toml
строк в логе: 3
размер config.toml: 12 байт
нет файла: entity not found
```

What to remember here:

- `fs::read_to_string` and `fs::write` are convenient for small files. For large ones use `BufReader` and `BufWriter`: without a buffer, every read or write is a system call.
- `read_dir` returns entries in an order that depends on the file system. If order matters, sort.
- Atomic writing through a temporary file and `rename` protects against a half-written file on failure. On one file system `rename` is atomic on Linux and macOS; on Windows `fs::rename` replaces an existing file, but the atomicity guarantees are weaker.
- I/O errors are told apart by `e.kind()`, not by message text: the text depends on the OS and the system language.

## Paths

`Path` and `PathBuf` are like `&str` and `String`, but for paths. They hold an `OsStr`: a file name on Linux may not be valid UTF-8, and on Windows it may contain unpaired UTF-16 surrogates. That's why `to_str()` returns an `Option`, and `to_string_lossy()` replaces invalid characters with `�`.

Build paths with `join`, not by formatting strings with `/`: `Path::new("logs").join("app.log")` gives the right separator on every platform. `extension()`, `file_stem()` and `parent()` take a path apart without manual string work.

## Processes

```rust
use std::io::Write;
use std::process::{Command, Stdio};

fn main() -> std::io::Result<()> {
    let status = Command::new("rustc").arg("--version").stdout(Stdio::null()).status()?;
    println!("rustc доступен: {}", status.success());

    // Pass data to stdin and read the output.
    let mut child = Command::new("rustc")
        .args(["--edition", "2024", "--crate-type", "lib", "-", "-o"])
        .arg(std::env::temp_dir().join(format!("rmd-proc-{}.rlib", std::process::id())))
        .stdin(Stdio::piped())
        .stderr(Stdio::piped())
        .spawn()?;
    child.stdin.take().expect("stdin открыт").write_all(b"pub fn f() -> u32 { \"x\" }")?;
    let out = child.wait_with_output()?;
    let stderr = String::from_utf8_lossy(&out.stderr);
    println!("код: {:?}", out.status.code());
    println!("первая строка: {}", stderr.lines().next().unwrap_or(""));

    match Command::new("программа-которой-нет").status() {
        Err(e) => println!("ошибка запуска: {:?}", e.kind()),
        Ok(s) => println!("запустилась: {s}"),
    }
    Ok(())
}
```

```output
rustc доступен: true
код: Some(1)
первая строка: error[E0308]: mismatched types
ошибка запуска: NotFound
```

`Command` doesn't run a shell: arguments are passed to the program as is, and substitutions like `*.txt` or `$HOME` don't work. That's safer than building a string for `sh -c`, because user data in arguments can't turn into a command.

`output()` and `wait_with_output()` read all output into memory. If the process writes gigabytes, read `child.stdout` as a stream through a `BufReader`. If both stdout and stderr are redirected to pipes, read them at the same time (in two threads or via `wait_with_output`), otherwise the process may hang after filling one pipe's buffer.

## Common mistakes

Building paths with `format!("{dir}/{name}")`. On Windows you get a mix of separators, and a name with `..` escapes the directory. Use `join` and check that the result is inside the expected directory.

Running `Command::new("sh").arg("-c").arg(format!("grep {pattern} file"))` with user input. That's command injection; pass arguments with `.arg()` directly to the program.

Forgetting `flush` on a `BufWriter`. When the object is dropped, the buffer is flushed, but a write error is lost along the way; an explicit `flush()?` reports it.

## Exercises

1. Write a function that walks a directory recursively and returns the five largest files.
2. Run `git log --oneline -5` through `Command` and print the lines with numbers. Handle the case where git isn't installed.
3. Make a utility that reads a large file line by line and writes to another file only the lines containing a word from the arguments, using `BufReader` and `BufWriter`.

## Sources

- [std::fs](https://doc.rust-lang.org/std/fs/index.html)
- [std::path](https://doc.rust-lang.org/std/path/index.html)
- [std::process::Command](https://doc.rust-lang.org/std/process/struct.Command.html)
- [std::io::ErrorKind](https://doc.rust-lang.org/std/io/enum.ErrorKind.html)
