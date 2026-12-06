---
id: files-and-processes
type: lesson
title: "Файлы, каталоги и процессы"
level: intermediate
status: review
prerequisites: [result-and-question-mark, cli-with-clap]
edition: 2024
---

# Файлы, каталоги и процессы

Модули `std::fs`, `std::io` и `std::process` покрывают большую часть того, что нужно системной утилите: читать и писать файлы, обходить каталоги, запускать другие программы. Их API устроено одинаково на Linux, macOS и Windows, но различия платформ проступают в путях, правах доступа и поведении при одновременной записи. Этот урок показывает типичные операции и места, где часто ошибаются.

## Что вы узнаете

- Читать и писать файлы целиком и потоком, с буферизацией.
- Работать с путями через `Path` и `PathBuf`, а не строки.
- Обходить каталог и записывать файлы атомарно.
- Запускать процессы, передавать им ввод и читать вывод.

## Файлы и каталоги

```rust
use std::fs::{self, File};
use std::io::{self, BufRead, BufReader, BufWriter, Write};
use std::path::{Path, PathBuf};

fn write_atomically(path: &Path, contents: &str) -> io::Result<()> {
    // Пишем во временный файл рядом и переименовываем: читатель увидит
    // либо старое содержимое, либо новое, но не половину.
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

Что здесь стоит запомнить:

- `fs::read_to_string` и `fs::write` удобны для небольших файлов. Для больших используйте `BufReader` и `BufWriter`: без буфера каждое чтение или запись — системный вызов.
- `read_dir` возвращает записи в порядке, который зависит от файловой системы. Если порядок важен, сортируйте.
- Атомарная запись через временный файл и `rename` защищает от наполовину записанного файла при сбое. На одной файловой системе `rename` атомарен на Linux и macOS; на Windows `fs::rename` заменяет существующий файл, но гарантии атомарности слабее.
- Ошибки ввода-вывода различают по `e.kind()`, а не по тексту сообщения: текст зависит от ОС и языка системы.

## Пути

`Path` и `PathBuf` — то же, что `&str` и `String`, но для путей. Они хранят `OsStr`: имя файла на Linux может не быть корректным UTF-8, а на Windows — содержать непарные суррогаты UTF-16. Поэтому `to_str()` возвращает `Option`, а `to_string_lossy()` заменяет некорректные символы на `�`.

Собирайте пути через `join`, а не форматированием строк с `/`: `Path::new("logs").join("app.log")` даст правильный разделитель на каждой платформе. `extension()`, `file_stem()` и `parent()` разбирают путь без ручной работы со строками.

## Процессы

```rust
use std::io::Write;
use std::process::{Command, Stdio};

fn main() -> std::io::Result<()> {
    let status = Command::new("rustc").arg("--version").stdout(Stdio::null()).status()?;
    println!("rustc доступен: {}", status.success());

    // Передать данные на stdin и прочитать stdout.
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

`Command` не запускает оболочку: аргументы передаются программе как есть, и подстановка вроде `*.txt` или `$HOME` не работает. Это безопаснее, чем собирать строку для `sh -c`, потому что пользовательские данные в аргументах не могут превратиться в команду.

`output()` и `wait_with_output()` читают весь вывод в память. Если процесс пишет гигабайты, читайте `child.stdout` потоком через `BufReader`. Если и stdout, и stderr перенаправлены в каналы, читайте их одновременно (в двух потоках или через `wait_with_output`), иначе процесс может зависнуть, заполнив буфер одного канала.

## Типичные ошибки

Строить пути через `format!("{dir}/{name}")`. На Windows получится смесь разделителей, а имя с `..` выйдет за пределы каталога. Используйте `join` и проверяйте, что результат внутри ожидаемого каталога.

Запускать `Command::new("sh").arg("-c").arg(format!("grep {pattern} file"))` с пользовательским вводом. Это внедрение команд; передавайте аргументы через `.arg()` напрямую программе.

Забывать `flush` у `BufWriter`. При удалении объекта буфер сбрасывается, но ошибка записи при этом теряется; явный `flush()?` её покажет.

## Упражнения

1. Напишите функцию, которая рекурсивно обходит каталог и возвращает пять самых больших файлов.
2. Запустите `git log --oneline -5` через `Command` и выведите строки с номерами. Обработайте случай, когда git не установлен.
3. Сделайте утилиту, которая читает большой файл построчно и пишет в другой только строки, содержащие слово из аргументов, с `BufReader` и `BufWriter`.

## Источники

- [std::fs](https://doc.rust-lang.org/std/fs/index.html)
- [std::path](https://doc.rust-lang.org/std/path/index.html)
- [std::process::Command](https://doc.rust-lang.org/std/process/struct.Command.html)
- [std::io::ErrorKind](https://doc.rust-lang.org/std/io/enum.ErrorKind.html)
