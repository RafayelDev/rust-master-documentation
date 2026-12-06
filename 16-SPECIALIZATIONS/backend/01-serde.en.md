---
id: serde
type: lesson
title: "Serialization with serde"
level: intermediate
status: review
prerequisites: [structs, enums, procedural-macros, error-trait-and-conversion]
edition: 2024
source_hash: "b4c6476107f3"
---

# Serialization with serde

`serde` converts Rust types to JSON, TOML, YAML, MessagePack and dozens of other formats and back. The crate itself knows no format: it describes a data model, and a separate crate implements each format (`serde_json`, `toml`, `rmp-serde`). You write `#[derive(Serialize, Deserialize)]` once, and the type works with all formats. Almost every Rust backend project uses serde for requests, responses and configuration.

## What you will learn

- Derive `Serialize` and `Deserialize` and plug in a format.
- Control field names, defaults and optional fields with attributes.
- Choose how enums are represented in JSON.
- Read parse errors and handle unknown fields.

## Example

```toml
[dependencies]
serde = { version = "1", features = ["derive"] }
serde_json = "1"
```

<!-- editorial: ignore-reason needs the serde and serde_json crates; the output below was obtained by running with serde 1.0.229 and serde_json 1.0.154 -->

```rust,ignore
use serde::{Deserialize, Serialize};
use std::collections::BTreeMap;

#[derive(Debug, Serialize, Deserialize)]
#[serde(rename_all = "camelCase")]
struct Order {
    order_id: u64,
    customer: String,
    #[serde(default)]
    items: Vec<Item>,
    #[serde(skip_serializing_if = "Option::is_none")]
    promo_code: Option<String>,
    status: Status,
    #[serde(flatten)]
    extra: BTreeMap<String, serde_json::Value>,
}

#[derive(Debug, Serialize, Deserialize)]
struct Item {
    sku: String,
    qty: u32,
    #[serde(rename = "price")]
    price_cents: u64,
}

#[derive(Debug, Serialize, Deserialize, PartialEq)]
#[serde(tag = "type", rename_all = "snake_case")]
enum Status {
    Pending,
    Shipped { tracking: String },
    Cancelled { reason: String },
}

fn main() -> Result<(), serde_json::Error> {
    let input = r#"{
        "orderId": 42,
        "customer": "Анна",
        "items": [{"sku": "BK-1", "qty": 2, "price": 45000}],
        "status": {"type": "shipped", "tracking": "RU123"},
        "source": "mobile"
    }"#;

    let order: Order = serde_json::from_str(input)?;
    println!("{order:?}");
    println!("{}", serde_json::to_string(&order)?);

    let bad = r#"{"orderId": "сорок два", "customer": "Анна", "status": {"type": "pending"}}"#;
    match serde_json::from_str::<Order>(bad) {
        Ok(_) => println!("неожиданно разобралось"),
        Err(e) => println!("ошибка: {e}"),
    }
    Ok(())
}
```

The program's output:

```text
Order { order_id: 42, customer: "Анна", items: [Item { sku: "BK-1", qty: 2, price_cents: 45000 }], promo_code: None, status: Shipped { tracking: "RU123" }, extra: {"source": String("mobile")} }
{"orderId":42,"customer":"Анна","items":[{"sku":"BK-1","qty":2,"price":45000}],"status":{"type":"shipped","tracking":"RU123"},"source":"mobile"}
ошибка: invalid type: string "сорок два", expected u64 at line 1 column 31
```

## Attributes

| Attribute | Effect |
|---|---|
| `#[serde(rename_all = "camelCase")]` | `order_id` fields are named `orderId` in JSON |
| `#[serde(rename = "price")]` | The name of one field in the format |
| `#[serde(default)]` | If the field is missing in the input, use `Default::default()` |
| `#[serde(skip_serializing_if = "Option::is_none")]` | Don't write the field if the value is `None` |
| `#[serde(flatten)]` | Fields of a nested struct or map at the same level |
| `#[serde(deny_unknown_fields)]` | An error on an extra field in the input |
| `#[serde(with = "module")]` | A custom way to serialize a field, for example a date in RFC 3339 format |

When parsing, `Option<T>` accepts both `null` and a missing field. By default, extra fields in the input are silently ignored; in the example, `extra` with `flatten` collects them, so `"source": "mobile"` wasn't lost and came back on serialization.

## Enums

An enum has no single natural shape in JSON, so serde gives you a choice:

| Attribute | What `Shipped { tracking }` looks like |
|---|---|
| default (externally tagged) | `{"Shipped": {"tracking": "RU123"}}` |
| `#[serde(tag = "type")]` (internally tagged) | `{"type": "Shipped", "tracking": "RU123"}` |
| `#[serde(tag = "t", content = "c")]` (adjacently tagged) | `{"t": "Shipped", "c": {"tracking": "RU123"}}` |
| `#[serde(untagged)]` | `{"tracking": "RU123"}` |

An internal tag, as in the example, is convenient for APIs: events and messages in many systems look like this. `untagged` tries the variants in turn and produces unclear errors; use it only when the format is imposed from outside.

## Errors and performance

A `serde_json` error contains the line, the column and a description of the expected type, as in the output above. For an API you can return it to the client almost as is. If you need the path to the field (`items[3].qty`), add `serde_path_to_error`.

To parse without copying strings, declare the field as `&'a str` or `Cow<'a, str>` with `#[serde(borrow)]`: the strings refer to the input buffer. This works only when the string has no escaped characters; `Cow` handles both cases.

`serde_json::Value` suits data of unknown structure, but a typed struct is both faster and validates the data during parsing. Keep `Value` at the boundaries where the format is genuinely free-form.

## Common mistakes

Storing money in `f64` and serializing it as a floating-point number. Use integer cents or a decimal type (`rust_decimal`) serialized as a string.

Renaming a field in the struct and breaking API compatibility. Pin the external name with `rename`, and then the internal one can change freely.

Using `deny_unknown_fields` for data from external services. A partner adds a field, and your service stops accepting their requests. For configuration, on the other hand, this attribute is useful: it catches typos in parameter names.

## Exercises

1. Add a `created_at` field to `Order` with a date in RFC 3339 format, using `chrono` or `time` with serde support.
2. Switch the representation of `Status` to an external tag and see how the JSON changes.
3. Add `#[serde(deny_unknown_fields)]` to `Item` and parse JSON with an extra field. Read the error message.

## Sources

- [serde.rs](https://serde.rs/)
- [serde: Attributes](https://serde.rs/attributes.html)
- [serde: Enum representations](https://serde.rs/enum-representations.html)
- [serde_json crate documentation](https://docs.rs/serde_json)
