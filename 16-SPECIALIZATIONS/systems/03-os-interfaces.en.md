---
id: os-interfaces
type: lesson
title: "Signals, environment and platform-specific code"
level: advanced
status: review
prerequisites: [files-and-processes, cross-compilation, atomics-and-memory-ordering]
edition: 2024
source_hash: "1be02b4f282d"
---

# Signals, environment and platform-specific code

A system program talks to the OS not only through files. It receives signals (Ctrl+C, `SIGTERM` from systemd or Kubernetes), reads environment variables, returns an exit code, and sometimes uses capabilities that exist on only one platform. This lesson covers these interfaces and shows how to write code that behaves correctly on Linux, macOS and Windows.

## What you will learn

- Shut a program down cleanly on Ctrl+C and `SIGTERM`.
- Read environment variables and understand why changing them became `unsafe`.
- Return exit codes with `ExitCode`.
- Use platform extensions from `std::os` under `#[cfg]`.

## Environment variables and exit codes

```rust
use std::env;
use std::process::ExitCode;

fn main() -> ExitCode {
    // var returns Err if the variable is missing or isn't UTF-8.
    let level = env::var("APP_LOG").unwrap_or_else(|_| "info".to_string());
    println!("уровень журнала: {level}");

    // var_os doesn't require UTF-8: suitable for paths.
    match env::var_os("APP_DATA_DIR") {
        Some(dir) => println!("каталог данных: {}", dir.to_string_lossy()),
        None => println!("каталог данных не задан"),
    }

    // SAFETY: the program is still single-threaded, and nobody reads the environment concurrently.
    unsafe { env::set_var("APP_MODE", "test") };
    println!("APP_MODE={}", env::var("APP_MODE").unwrap());

    if level == "trace" { ExitCode::from(2) } else { ExitCode::SUCCESS }
}
```

```output
уровень журнала: info
каталог данных не задан
APP_MODE=test
```

Since the 2024 edition, `env::set_var` and `env::remove_var` are unsafe functions. The reason is the C library: on most Unix systems, reading the environment through `getenv` from another thread (and third-party C libraries call it too, for example when resolving DNS names) while it's being changed is a data race. Changing the environment is safe only before threads start; for child processes, use `Command::env`, which doesn't touch the current process's environment.

`ExitCode` as the return type of `main` sets the exit code without calling `std::process::exit`. That matters: `exit` terminates the process immediately and doesn't run destructors, so `BufWriter` buffers and temporary files are left behind.

## Ctrl+C and SIGTERM

The standard library has no API for signals. The usual options: the `ctrlc` crate for the simple case, `signal-hook` for Unix signals, `tokio::signal` in an async program. A common technique: the signal handler only raises a flag, and the main loop checks it and shuts down normally.

<!-- editorial: ignore-reason needs the ctrlc and anyhow crates, and the processing functions live in the application code -->

```rust,ignore
use std::sync::Arc;
use std::sync::atomic::{AtomicBool, Ordering};

fn main() -> anyhow::Result<()> {
    let stop = Arc::new(AtomicBool::new(false));
    let flag = Arc::clone(&stop);
    ctrlc::set_handler(move || flag.store(true, Ordering::Relaxed))?;

    while !stop.load(Ordering::Relaxed) {
        process_next_batch()?;
    }
    flush_and_close()?;
    eprintln!("остановлено по сигналу");
    Ok(())
}
```

A signal handler runs in a special context: it can't allocate memory, take locks, or call most functions. So `ctrlc` and `signal-hook` run your closure in a separate thread, and inside it's best to limit yourself to an atomic flag or sending to a channel.

In an async server the same thing looks like this: `tokio::select!` waits for either `tokio::signal::ctrl_c()` or the server to finish, and axum accepts a shutdown future through `with_graceful_shutdown`. Kubernetes sends `SIGTERM` and waits 30 seconds by default, then sends `SIGKILL`; in that time the server must stop accepting new connections and finish the current requests.

## Platform-specific code

```rust
use std::fs::File;
use std::io;

#[cfg(unix)]
fn make_private(file: &File) -> io::Result<()> {
    use std::os::unix::fs::PermissionsExt;
    let mut perms = file.metadata()?.permissions();
    perms.set_mode(0o600); // read and write for the owner only
    file.set_permissions(perms)
}

#[cfg(windows)]
fn make_private(_file: &File) -> io::Result<()> {
    // On Windows, permissions are set with access control lists (ACLs); files in the
    // user's profile are not accessible to other regular users by default.
    Ok(())
}

fn main() -> io::Result<()> {
    let path = std::env::temp_dir().join(format!("rmd-secret-{}", std::process::id()));
    let file = File::create(&path)?;
    make_private(&file)?;
    drop(file);
    std::fs::remove_file(&path)?;
    println!("готово");
    Ok(())
}
```

```output
готово
```

The `std::os::unix`, `std::os::linux` and `std::os::windows` modules contain extension traits: `PermissionsExt::set_mode`, `MetadataExt::uid`, `OsStrExt::as_bytes` on Unix, `OsStrExt::encode_wide` on Windows, and others. They're available only under the matching `#[cfg]`, so platform code is collected into separate functions or modules with a common interface, like `make_private` above. For broader access to system calls there are the `rustix` and `nix` crates for Unix and `windows` or `windows-sys` for Windows.

## Common mistakes

Calling `std::process::exit` in the middle of a program. Destructors don't run, and buffered data is lost. Return `ExitCode` or `Result` from `main`.

Changing environment variables after threads have started, to "pass a setting" to a library. Pass configuration explicitly, and to child processes through `Command::env`.

Handling Ctrl+C but not `SIGTERM`. In containers and under systemd, programs are stopped with exactly `SIGTERM`, and without handling it the program is killed in the middle of a write.

## Exercises

1. Write a program that processes lines from stdin and, on Ctrl+C, writes a summary and exits with code 130.
2. Print a file's permissions as `rw-r--r--` on Unix and a "read-only" flag on Windows, using `#[cfg]`.
3. Run a child process with a modified `PATH` variable through `Command::env`, without changing the current process's environment.

## Sources

- [std::env](https://doc.rust-lang.org/std/env/index.html)
- [std::env::set_var](https://doc.rust-lang.org/std/env/fn.set_var.html)
- [std::process::ExitCode](https://doc.rust-lang.org/std/process/struct.ExitCode.html)
- [std::os](https://doc.rust-lang.org/std/os/index.html)
- [Rust Edition Guide: Unsafe functions in std::env](https://doc.rust-lang.org/edition-guide/rust-2024/newly-unsafe-functions.html)
- [signal-hook crate documentation](https://docs.rs/signal-hook)
