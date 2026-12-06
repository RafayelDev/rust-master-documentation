---
id: declarative-macros
type: lesson
title: "Declarative macros with macro_rules!"
level: intermediate
status: review
prerequisites: [functions, pattern-matching]
edition: 2024
source_hash: "cd1b2af843bb"
---

# Declarative macros with macro_rules!

`vec![1, 2, 3]`, `println!("{x}")`, `assert_eq!(a, b)` are macros. They work not with values but with code: they take a sequence of tokens and expand into other code before type checking. This allows what a function can't do: take a variable number of arguments of different types, create declarations, check a format string at compile time.

## What you will learn

- Write a macro with several rules and fragments like `$x:expr`, `$name:ident`.
- Accept repeated arguments with `$(...),*`.
- Understand macro hygiene and how to export a macro from a crate.
- Decide when a macro is justified and when a function or generics will do.

## A first macro

```rust
macro_rules! square {
    ($x:expr) => {
        $x * $x
    };
}

println!("{}", square!(7));
println!("{}", square!(2 + 3));
```

```output
49
25
```

`$x:expr` captures a whole expression. That's why `square!(2 + 3)` expands into `(2 + 3) * (2 + 3)`, not `2 + 3 * 2 + 3` as textual substitution in the C preprocessor would give. A macro works with a token tree, and expression boundaries are preserved.

The main fragment kinds: `expr` (expression), `ident` (name), `ty` (type), `pat` (pattern), `tt` (a single token tree), `literal`, `block`, `item`.

## Repetitions

```rust
macro_rules! hashmap {
    () => {
        std::collections::HashMap::new()
    };
    ($($key:expr => $value:expr),+ $(,)?) => {{
        let mut map = std::collections::HashMap::new();
        $(map.insert($key, $value);)+
        map
    }};
}

let empty: std::collections::HashMap<&str, i32> = hashmap!();
let ports = hashmap! {
    "http" => 80,
    "https" => 443,
};
let mut keys: Vec<_> = ports.keys().collect();
keys.sort();
println!("{} {:?} {}", empty.len(), keys, ports["https"]);
```

```output
0 ["http", "https"] 443
```

`$( ... ),+` means "one or more repetitions separated by commas", `*` means "zero or more", `?` means "zero or one". `$(,)?` allows a trailing comma after the last element. In the body, `$( ... )+` repeats the code as many times as there were matches.

Rules are tried top to bottom, and the first matching one wins. The double braces `{{ ... }}` make the result a block expression so a variable can be declared inside.

## Generating declarations

A macro can create functions, structs and implementations. That's how repetitive boilerplate goes away:

```rust
trait Unit {
    fn symbol() -> &'static str;
}

macro_rules! units {
    ($($name:ident => $sym:literal),* $(,)?) => {
        $(
            struct $name;
            impl Unit for $name {
                fn symbol() -> &'static str {
                    $sym
                }
            }
        )*
    };
}

units! {
    Meter => "м",
    Second => "с",
    Kilogram => "кг",
}

println!("{} {} {}", Meter::symbol(), Second::symbol(), Kilogram::symbol());
```

```output
м с кг
```

## Hygiene and export

Variables declared inside a macro don't clash with variables at the call site: if the macro declares `let map` and the caller already has a `map`, those are two different names. Hygiene covers local variables and labels but not paths to items. That's why macros use full paths inside: `std::collections::HashMap`, and in exported macros `$crate::module::item`, so the path points to the macro's crate rather than the user's crate.

To make a macro available from other crates, mark it with `#[macro_export]`; it will appear at the crate root and is imported as `use my_crate::hashmap;`.

## When you don't need a macro

Macros are harder to read, work worse with editor hints, and errors inside them look confusing. Before writing a macro, check whether a function with a generic parameter, `impl Trait` or `IntoIterator` would do. A macro is justified for a variable number of differently typed arguments, generating declarations, and syntax a function can't express.

You can see what a macro expanded into with `cargo expand` from the external tool of the same name; it requires a nightly compiler.

## Common mistakes

Forgetting that a `$x:expr` argument is evaluated as many times as it appears in the body. `square!(next_id())` calls the function twice. Store the argument in a variable: `{ let v = $x; v * v }`.

Misplacing the `;` after the last rule or omitting it between rules. Rules are separated by semicolons, and the compiler reports a missing or extra separator.

Using short paths like `HashMap::new()` in a macro body. The user may not have the needed `use`, and the macro won't compile in their code.

## Exercises

1. Write `max!(a, b, c, ...)` that returns the largest of any number of arguments.
2. Fix `square!` so the argument is evaluated once, and check it with a function that prints.
3. Write a macro `newtype!(UserId, u64)` that declares a wrapper with `derive(Debug, Clone, Copy, PartialEq)` and a `From<u64>` implementation.

## Sources

- [The Rust Programming Language, 20.5. Macros](https://doc.rust-lang.org/book/ch20-05-macros.html)
- [The Rust Reference: Macros By Example](https://doc.rust-lang.org/reference/macros-by-example.html)
- [The Little Book of Rust Macros](https://veykril.github.io/tlborm/)
- [Rust by Example: macro_rules!](https://doc.rust-lang.org/rust-by-example/macros.html)
