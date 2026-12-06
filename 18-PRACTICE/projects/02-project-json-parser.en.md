---
id: project-json-parser
type: project
title: "Project: a JSON parser"
level: intermediate
status: review
prerequisites: [enums, pattern-matching, strings, custom-error-types, unit-tests]
edition: 2024
source_hash: "acaa79eb884d"
---

# Project: a JSON parser

You'll write a JSON parser with no external crates: from a string to a tree of values and back. In a real project you'd reach for `serde_json`, but your own parser is the best way to get a feel for enums, pattern matching, string slices and errors with positions. The JSON grammar fits on one page of RFC 8259, so you'll be busy with Rust, not formal languages.

## What you will build

A library crate `minijson` with two functions: `parse(&str) -> Result<Value, ParseError>` and `to_string(&Value) -> String`. Plus a small program `jsonfmt` that reads JSON from stdin and prints it indented, or reports an error with a line and column number:

```text
$ echo '{"name": "Ferris", "tags": ["crab", "rust"], "age": 9}' | jsonfmt
{
  "name": "Ferris",
  "tags": [
    "crab",
    "rust"
  ],
  "age": 9
}
$ echo '{"name": "Ferris",}' | jsonfmt
error at line 1, column 19: expected a string (object key), found '}'
```

The central type is the value tree:

```rust
use std::collections::BTreeMap;

#[derive(Debug, Clone, PartialEq)]
pub enum Value {
    Null,
    Bool(bool),
    Number(f64),
    String(String),
    Array(Vec<Value>),
    Object(BTreeMap<String, Value>),
}
```

`BTreeMap` gives a stable key order on output. If you need the original order, that's a separate milestone (see below).

## Requirements

Lessons: ["Enums"](../../05-DATA-STRUCTURES/03-enums.en.md), ["Pattern matching: match, if let, let else"](../../05-DATA-STRUCTURES/05-pattern-matching.en.md), ["Strings: String, &str and UTF-8"](../../05-DATA-STRUCTURES/06-strings.en.md), ["Slices"](../../04-OWNERSHIP-SYSTEM/05-slices.en.md), ["Custom error types"](../../06-ERROR-HANDLING/03-custom-error-types.en.md), ["Unit tests"](../../13-TESTING-AND-QUALITY/01-unit-tests.en.md), ["Property testing with proptest"](../../13-TESTING-AND-QUALITY/04-property-testing.en.md).

Crates: none for the parser; `proptest` in `dev-dependencies` for the last milestone. Specification: RFC 8259, sections 2–7.

## Milestones

### 1. Lexer

Turn a string into a stream of tokens: `{`, `}`, `[`, `]`, `:`, `,`, string, number, `true`, `false`, `null`. The lexer holds a `&str` and the current byte position, and each token holds its start position so an error can point at the spot. Whitespace between tokens is skipped.

Done when: `"[1, true]"` gives five tokens with correct positions, and `"[1, tru]"` gives an error at position `4`.

### 2. Strings and numbers

This is the fiddliest part. Strings need escape handling: `\"`, `\\`, `\/`, `\b`, `\f`, `\n`, `\r`, `\t` and `\uXXXX`, including surrogate pairs (`\ud83e\udd80` is 🦀). Unescaped control characters are forbidden. A JSON number doesn't allow leading zeros (`01`), a leading `+`, or `.5`. Check the shape by hand and get the value with `str::parse::<f64>`.

Done when: tests cover every kind of escape, a lone surrogate is an error, and `-0.5e10`, `0` and `1E-2` parse, but `01`, `+1` and `1.` don't.

### 3. Recursive descent

The `parse_value` function looks at the current token and calls `parse_object` or `parse_array`, or returns a simple value. A comma after the last element is an error. After the root value nothing but whitespace may remain in the string.

Done when: all the examples from RFC 8259 parse, and `[1,]`, `{"a" 1}` and `[1] 2` give errors.

### 4. Errors with a position

`ParseError` holds the kind of error (an enum) and a byte position. Implement `Display` and `std::error::Error`. Convert the byte position into a line and column only when printing: count the `\n` before the position and the characters (not bytes) after the last one.

Done when: the message for input with Cyrillic text points at the right column, and a `ParseError` can be returned with `?` from a function returning `Box<dyn Error>`.

### 5. Serialization and `jsonfmt`

`to_string` prints compactly, `to_string_pretty` with a two-space indent. Strings are escaped back; leave non-ASCII characters as they are. Print an `f64` with no fractional part without `.0`: `9`, not `9.0`. `NaN` and infinity can't be represented in JSON; decide what to do and document the decision.

Done when: `jsonfmt` formats the `package.json` file of any project, and `parse(to_string(v)) == v` holds for all test values.

### 6. Defending against bad input

A string of a million `[` will overflow the stack in recursive descent. Limit the nesting depth (say, 128) and return an error. Write a test.

Done when: such input gives a `ParseError`, not a stack overflow crash.

### 7. Extras

- A property test with `proptest`: generate a random `Value`, serialize it, parse it, compare.
- Fuzzing with `cargo fuzz`: the parser must not panic on any input.
- Zero-copy: `Value<'a>` with `Cow<'a, str>` for strings without escapes.
- Preserving key order: `Vec<(String, Value)>` instead of `BTreeMap`.

## How to check the result

- `cargo test` passes, including tests for every error from milestones 2–4 and 6.
- The JSONTestSuite set (github.com/nst/JSONTestSuite): `y_*.json` files parse, `n_*.json` are rejected. For `i_*.json` any behavior is fine as long as there's no panic.
- `cargo fuzz run parse` runs for 10 minutes without crashes, if you did that milestone.
- The parse result matches `serde_json::from_str::<serde_json::Value>` on your test files. That's a handy check in an integration test with `serde_json` in `dev-dependencies`.

## Sources

- [RFC 8259: The JavaScript Object Notation (JSON) Data Interchange Format](https://www.rfc-editor.org/rfc/rfc8259)
- [JSONTestSuite](https://github.com/nst/JSONTestSuite)
- [`str::parse` documentation](https://doc.rust-lang.org/std/primitive.str.html#method.parse)
- [`char::from_u32` documentation](https://doc.rust-lang.org/std/primitive.char.html#method.from_u32)
