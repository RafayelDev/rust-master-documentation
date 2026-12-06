---
id: plugin-architecture
type: lesson
title: "Extensibility and plugins"
level: advanced
status: review
prerequisites: [trait-objects, ffi-exposing-rust, api-design]
edition: 2024
source_hash: "46a9fe86236a"
---

# Extensibility and plugins

There are two ways to extend a program. The first is extensions compiled together with it: new commands, formats, handlers added through a trait and a registry. The second is real plugins loaded at run time and written separately from the main program, sometimes by third parties. In Rust the first way is simple and safe, while the second requires choosing a mechanism, because Rust has no stable ABI across compiler versions.

## What you will learn

- Build an extension registry on trait objects.
- Understand why dynamic libraries using the Rust ABI make a poor plugin format.
- Choose between the C ABI, WebAssembly, an embedded scripting language and a separate process.
- Design a plugin interface so it can evolve.

## An extension registry

```rust
use std::collections::BTreeMap;

trait Exporter {
    fn name(&self) -> &'static str;
    fn export(&self, rows: &[(&str, f64)]) -> String;
}

struct Csv;
impl Exporter for Csv {
    fn name(&self) -> &'static str {
        "csv"
    }
    fn export(&self, rows: &[(&str, f64)]) -> String {
        rows.iter().map(|(k, v)| format!("{k},{v}\n")).collect()
    }
}

struct Markdown;
impl Exporter for Markdown {
    fn name(&self) -> &'static str {
        "md"
    }
    fn export(&self, rows: &[(&str, f64)]) -> String {
        let mut out = String::from("| ключ | значение |\n|---|---|\n");
        for (k, v) in rows {
            out += &format!("| {k} | {v} |\n");
        }
        out
    }
}

#[derive(Default)]
struct Registry {
    exporters: BTreeMap<&'static str, Box<dyn Exporter>>,
}

impl Registry {
    fn register(&mut self, e: Box<dyn Exporter>) {
        self.exporters.insert(e.name(), e);
    }

    fn export(&self, format: &str, rows: &[(&str, f64)]) -> Result<String, String> {
        let e = self.exporters.get(format).ok_or_else(|| {
            let known: Vec<_> = self.exporters.keys().collect();
            format!("неизвестный формат {format:?}, доступны: {known:?}")
        })?;
        Ok(e.export(rows))
    }
}

let mut reg = Registry::default();
reg.register(Box::new(Csv));
reg.register(Box::new(Markdown));

let rows = [("выручка", 1250.5), ("расходы", 980.0)];
print!("{}", reg.export("md", &rows).unwrap());
println!("{}", reg.export("xml", &rows).unwrap_err());
```

```output
| ключ | значение |
|---|---|
| выручка | 1250.5 |
| расходы | 980 |
неизвестный формат "xml", доступны: ["csv", "md"]
```

A new format is a new type with `impl Exporter` and one `register` line. The code that calls the export doesn't change. If the extensions live in different crates, they can be enabled with features in `Cargo.toml`, and registration gathered in one `register_builtin(&mut Registry)` function. The `inventory` crate lets you register implementations right where they're declared, without a central list.

## Why not a dylib using the Rust ABI

It seems natural to build a plugin as a `cdylib` or `dylib` and load it with `libloading`, passing a `Box<dyn Exporter>`. The problem is that the layout of trait objects, `String`, `Vec` and even the field order of structs isn't fixed: a plugin and a program built with different rustc versions or settings disagree on data representation, and that's undefined behavior. On top of that, the plugin may have its own allocator, and memory allocated in it would be freed by someone else's.

This can work only if the program and plugins are always built together with one compiler, but then it's simpler to build them into one binary.

## Plugin mechanisms

| Mechanism | Pros | Cons |
|---|---|---|
| C ABI (`extern "C"`, `#[repr(C)]`) | Plugins in any language, high speed | Unsafe code at the boundary, manual memory management, a plugin can crash the process |
| `abi_stable` | Trait objects and collections over the C ABI with a compatibility check at load time | A third-party crate with its own types |
| WebAssembly (`wasmtime`, `extism`) | A sandbox: a plugin can't read files or crash the host; plugins in different languages | Data passes through linear memory, per-call overhead |
| An embedded language (`rhai`, `mlua`) | Users write scripts without compiling | Slower than native code, one more language in the project |
| A separate process (JSON-RPC over stdin/stdout) | Full isolation, any language; LSP servers work this way | Serialization on every call, process management |

For third-party plugins you don't fully trust, WebAssembly and a separate process provide isolation that dynamic libraries lack. For extensions within one development team, a trait and a registry are usually enough.

## The plugin interface as a public API

Plugins are written by people who can't rebuild them with every version of the program. So the plugin interface needs the same care as a library's public API, or even more:

- the interface version is passed at load time, and the program refuses to load a plugin with an incompatible version;
- new capabilities are added as optional: a method with a default implementation, a new field in a message that an old plugin ignores;
- data crosses the boundary as simple types or in serialized form (JSON, MessagePack), not as the program's internal structures.

## Common mistakes

Building a dynamic plugin system when all the extensions are written by one team and released together with the program. A trait and feature flags are simpler and safer.

Passing `String` or `Vec` through `extern "C"`. Use a pointer with a length and a free function exported by the same side that allocated the memory.

Running a third-party native plugin in a process with access to secrets. A plugin's native code can read the whole process memory; untrusted code needs a sandbox.

## Exercises

1. Add a `json` format to the registry and make `Markdown` available only with the `markdown` feature.
2. Add a `file_extension(&self) -> &str` method to the `Exporter` trait with a default implementation that returns `name()`. Why is this a compatible change?
3. Implement an exporter as a separate program that reads rows from stdin as JSON and writes the result to stdout, and call it from the main program via `std::process::Command`.

## Sources

- [The Rust Programming Language, 18.2. Using Trait Objects](https://doc.rust-lang.org/book/ch18-02-trait-objects.html)
- [The Rust Reference: Type layout](https://doc.rust-lang.org/reference/type-layout.html)
- [The Rustonomicon: FFI](https://doc.rust-lang.org/nomicon/ffi.html)
- [Wasmtime documentation](https://docs.wasmtime.dev/)
- [abi_stable crate documentation](https://docs.rs/abi_stable)
