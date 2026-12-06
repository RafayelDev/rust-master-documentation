---
id: build-scripts
type: lesson
title: "Build scripts: build.rs"
level: advanced
status: review
prerequisites: [profiles-and-build-config, ffi-calling-c]
edition: 2024
source_hash: "445dde770533"
---

# Build scripts: build.rs

A `build.rs` file at the package root is an ordinary Rust program that Cargo compiles and runs before building the crate. It can compile C code, generate Rust code from a schema, find a system library, or embed the commit hash into the program. The script talks to Cargo through lines in standard output of the form `cargo::directive=value`.

## What you will learn

- Understand when `build.rs` runs and what it has access to.
- Generate code into `OUT_DIR` and include it with `include!`.
- Control rebuilds with `rerun-if-changed`.
- Compile C code with the `cc` crate.

## A minimal script

```rust,no_run
// build.rs
use std::env;
use std::fs;
use std::path::Path;

fn main() {
    let out_dir = env::var("OUT_DIR").expect("Cargo задаёт OUT_DIR");
    let target = env::var("TARGET").unwrap_or_default();

    let code = format!("pub const BUILD_TARGET: &str = {target:?};\n");
    fs::write(Path::new(&out_dir).join("build_info.rs"), code).unwrap();

    // Rerun only when the script itself changes.
    println!("cargo::rerun-if-changed=build.rs");
}
```

In the crate code, the generated file is included like this:

<!-- editorial: ignore-reason OUT_DIR exists only when building through Cargo with a build.rs script -->

```rust,ignore
include!(concat!(env!("OUT_DIR"), "/build_info.rs"));

fn main() {
    println!("собрано для {BUILD_TARGET}");
}
```

What to know about the script's environment:

- Cargo passes data through environment variables: `OUT_DIR`, `TARGET`, `HOST`, `PROFILE`, `CARGO_CFG_TARGET_OS`, `CARGO_FEATURE_<NAME>` for every enabled feature.
- You may write only into `OUT_DIR`. Changing files in `src/` from the script breaks reproducibility and can cause endless rebuilds.
- The script's dependencies go in `[build-dependencies]`. When cross-compiling, the script is built for the build machine (`HOST`), not for the target.

## Main directives

| Directive | Effect |
|---|---|
| `cargo::rerun-if-changed=PATH` | Rerun the script only when the file or folder changes |
| `cargo::rerun-if-env-changed=VAR` | ...or the environment variable |
| `cargo::rustc-link-lib=ssl` | Link against a library |
| `cargo::rustc-link-search=native=/opt/lib` | Where to look for libraries |
| `cargo::rustc-cfg=has_avx2` | Enable `#[cfg(has_avx2)]` in the crate |
| `cargo::rustc-check-cfg=cfg(has_avx2)` | Declare this cfg so there's no `unexpected_cfgs` warning |
| `cargo::rustc-env=GIT_HASH=abc123` | Set a variable for `env!` in the crate |
| `cargo::warning=text` | Show a warning during the build |

Without a single `rerun-if-changed`, Cargo reruns the script when any file in the package changes. With one, only when the listed paths change.

The `cargo::` syntax with two colons requires Rust 1.77 or newer. Older crates use `cargo:` with one colon; it still works.

## Compiling C code

<!-- editorial: ignore-reason needs the cc crate from build-dependencies and a C compiler -->

```rust,ignore
// build.rs
fn main() {
    cc::Build::new()
        .file("csrc/checksum.c")
        .flag_if_supported("-O2")
        .compile("checksum");
    println!("cargo::rerun-if-changed=csrc/checksum.c");
}
```

The `cc` crate picks the compiler (MSVC, gcc, clang) for the target platform itself, builds a static library into `OUT_DIR`, and prints the needed `rustc-link-lib` and `rustc-link-search`. All that's left is to declare the function in `unsafe extern "C"`, as in the FFI lesson.

To find system libraries, use `pkg-config` (Linux, macOS) or `vcpkg` (Windows). Wrapper crates of the `*-sys` kind usually try to find the library on the system, and build it from source if they don't.

## Common mistakes

Making network requests in `build.rs`. The build breaks without internet and in sandboxes like docs.rs. Download the data in advance and put it in the repository.

Forgetting `rerun-if-changed` for files generated from a schema. You changed `schema.proto`, but the code didn't update: the script didn't rerun.

Generating code with `format!` and placing brackets by hand. For large amounts, `quote` and `prettyplease` are more convenient, and errors are immediately visible in `OUT_DIR`.

## Exercises

1. Write a `build.rs` that embeds the output of `git rev-parse --short HEAD` into the program through `rustc-env`. Think about what to do if git isn't available.
2. Generate a table of constants from a CSV file into `OUT_DIR` and include it with `include!`.
3. Compile a small C function with the `cc` crate and call it from Rust.

## Sources

- [The Cargo Book: Build Scripts](https://doc.rust-lang.org/cargo/reference/build-scripts.html)
- [The Cargo Book: Build Script Examples](https://doc.rust-lang.org/cargo/reference/build-script-examples.html)
- [cc crate documentation](https://docs.rs/cc)
