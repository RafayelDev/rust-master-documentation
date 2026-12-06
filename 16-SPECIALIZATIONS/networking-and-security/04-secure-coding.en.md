---
id: secure-coding
type: lesson
title: "Secure coding in Rust"
level: advanced
status: review
prerequisites: [cryptography-crates, safe-abstractions, fuzzing, dependencies-and-semver]
edition: 2024
source_hash: "551d360bdbb6"
---

# Secure coding in Rust

Safe Rust rules out a whole class of vulnerabilities: buffer overruns, use after free, data races. By Microsoft's and Google's estimates, memory errors account for about 70% of serious vulnerabilities in their C and C++ codebases. But the rest hasn't gone anywhere. A Rust program is just as vulnerable to path traversal, command and SQL injection, denial of service and malicious dependencies. This lesson is about what Rust won't check for you.

## What you will learn

- Parse untrusted data without panics or unbounded memory allocation.
- Defend against path traversal and command injection.
- Check dependencies for known vulnerabilities and restrict them.
- Keep `unsafe` under control.

## Untrusted input: a panic is a vulnerability too

A network packet, an uploaded file, a request header: all of it is data from an attacker. Indexing `buf[i]`, `unwrap` and arithmetic on values from this data turn into a panic, and a panic in a request handler into a denial of service. Even more dangerous is a length from a header passed to `Vec::with_capacity`: four bytes `ff ff ff ff` make the program request 4 GiB of memory.

```rust
#[derive(Debug)]
enum ParseError {
    TooShort,
    TooLarge(u32),
    Truncated,
}

const MAX_LEN: u32 = 1 << 20; // 1 MiB: the protocol allows nothing larger

/// Parses a message: 4 length bytes (big-endian), then the body.
fn parse_message(input: &[u8]) -> Result<&[u8], ParseError> {
    let (len_bytes, rest) = input.split_first_chunk::<4>().ok_or(ParseError::TooShort)?;
    let len = u32::from_be_bytes(*len_bytes);
    if len > MAX_LEN {
        return Err(ParseError::TooLarge(len));
    }
    rest.get(..len as usize).ok_or(ParseError::Truncated)
}

fn main() {
    let inputs: [&[u8]; 4] = [
        &[0, 0, 0, 3, b'a', b'b', b'c', b'd'],
        &[0, 0],
        &[0xff, 0xff, 0xff, 0xff],
        &[0, 0, 0, 5, 1, 2],
    ];
    for input in inputs {
        println!("{:?}", parse_message(input));
    }
}
```

```output
Ok([97, 98, 99])
Err(TooShort)
Err(TooLarge(4294967295))
Err(Truncated)
```

The function doesn't index directly: `split_first_chunk` and `get` return `Option`. Length is validated before use. The body is returned as a slice of the original buffer, with no memory allocation. Functions like this are worth handing to a fuzzer (the fuzzing lesson): it quickly finds inputs on which parsing panics or hangs.

The same principle applies to recursive formats. JSON with ten thousand nested `[` overflows the stack of a recursive parser. `serde_json` limits depth to 128 levels by default. In your own parsers, limit depth yourself.

## Path traversal

A user sends a file name, and the server returns the file from a directory. If the name is `../../etc/passwd`, `Path::join` obediently steps outside the directory. And `root.join("/etc/passwd")` drops the root entirely: an absolute path replaces the base.

```rust
use std::path::{Component, Path, PathBuf};

/// Joins the root and a user path, allowing only normal components.
fn safe_join(root: &Path, user_path: &str) -> Option<PathBuf> {
    let mut out = root.to_path_buf();
    for part in Path::new(user_path).components() {
        match part {
            Component::Normal(name) => out.push(name),
            Component::CurDir => {}
            _ => return None, // "..", the root, a drive letter
        }
    }
    Some(out)
}

for p in ["reports/2026.pdf", "../../etc/passwd", "/etc/passwd", "./a/./b.txt"] {
    let joined = safe_join(Path::new("/srv/files"), p).map(|p| p.display().to_string().replace('\\', "/"));
    println!("{p:<18} -> {joined:?}");
}
```

```output
reports/2026.pdf   -> Some("/srv/files/reports/2026.pdf")
../../etc/passwd   -> None
/etc/passwd        -> None
./a/./b.txt        -> Some("/srv/files/a/b.txt")
```

Checking components doesn't protect against symbolic links inside the directory that point outside. If others can write to the directory, also call `canonicalize` on the result and check `starts_with(root)`. Remember that the file may be swapped between the check and the open.

## Command and SQL injection

`std::process::Command` doesn't invoke a shell. `Command::new("convert").arg(user_file)` passes the file name as a single argument, even if it contains `;`, spaces or `$(...)`. The vulnerability appears when a program builds a string and passes it to `sh -c` or `cmd /C`. Don't do that with user data. A separate case is an argument starting with `-`: the program takes it for a flag. Put `--` before the file list if the program supports it.

SQL is the same. Parameterized queries (`sqlx::query("... WHERE id = $1").bind(id)`) pass values separately from the query text, and injection is impossible. `format!` in SQL text with user data is a vulnerability, as in any other language. The `sqlx::query!` macro also checks the query at compile time.

## Dependencies

A typical Rust project pulls in a couple hundred crates, and each one runs code at build time (`build.rs`, procedural macros) and at run time.

```text
cargo install cargo-audit cargo-deny
cargo audit                  # known vulnerabilities from the RustSec Advisory Database
cargo deny check advisories  # the same plus yanked and unmaintained crates
cargo deny check licenses    # dependency licenses
cargo deny check bans        # banned crates and duplicate versions
```

Add `cargo audit` or `cargo deny` to CI (the CI lesson) so a new vulnerability in a dependency stops the build. Commit `Cargo.lock` for applications so the build uses vetted versions rather than fresh ones. Before adding a dependency, look at who maintains it and how much it pulls in (`cargo tree`). For strict requirements there's `cargo vet`: it records which dependency versions were reviewed by your team or by trusted organizations.

## unsafe under control

In a crate that doesn't need `unsafe`, forbid it with the `#![forbid(unsafe_code)]` attribute. In a crate that does, gather it in a small module with a safe interface (the safe abstractions lesson), write a `// SAFETY:` comment for each block, and run the tests under Miri. The `clippy::undocumented_unsafe_blocks` lint finds blocks without justification. `cargo geiger` shows `unsafe` statistics for dependencies.

## Leaks through logs and errors

`#[derive(Debug)]` on a struct with a password or token prints them to the log at the first `{:?}`. Error messages sent to a client must not contain paths, SQL queries or stack traces: write the details to the server log and give the client a neutral message and a request ID.

## Common mistakes

Thinking "Rust is safe" and not checking access logic. The compiler doesn't know that user A shouldn't read user B's orders.

Trusting lengths, counters and offsets from input data. Check every such number against an upper bound before allocating memory or doing arithmetic.

Catching a panic with `catch_unwind` instead of fixing the parser. A panic can still leave data in an inconsistent state, and with `panic = "abort"` catching doesn't work at all.

Updating dependencies only when something breaks. Vulnerabilities get fixed in new versions, and an old `Cargo.lock` keeps vulnerable ones for years.

## Exercises

1. Write a `cargo fuzz` target for `parse_message` and make sure it finds no panics in a few minutes. Then replace `rest.get(..)` with `&rest[..len as usize]` and see how quickly the fuzzer finds a crash.
2. Extend `safe_join`: reject hidden names (starting with `.`) and names with a null byte.
3. Run `cargo audit` and `cargo deny check` on one of your projects and work through every warning.

## Sources

- [Rust Security Advisory Database (RustSec)](https://rustsec.org/)
- [cargo-deny documentation](https://embarkstudios.github.io/cargo-deny/)
- [OWASP Top Ten](https://owasp.org/www-project-top-ten/)
- [std::path::Component documentation](https://doc.rust-lang.org/std/path/enum.Component.html)
- [Microsoft Security Response Center: a proactive approach to more secure code](https://msrc.microsoft.com/blog/2019/07/a-proactive-approach-to-more-secure-code/)
- [Chromium: memory safety](https://www.chromium.org/Home/chromium-security/memory-safety/)
