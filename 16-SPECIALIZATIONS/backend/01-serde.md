---
id: serde
type: lesson
title: "Сериализация с serde"
level: intermediate
status: review
prerequisites: [structs, enums, procedural-macros, error-trait-and-conversion]
edition: 2024
---

# Сериализация с serde

`serde` превращает типы Rust в JSON, TOML, YAML, MessagePack и десятки других форматов и обратно. Сам крейт не знает ни одного формата: он описывает модель данных, а формат реализует отдельный крейт (`serde_json`, `toml`, `rmp-serde`). Вы пишете `#[derive(Serialize, Deserialize)]` один раз, и тип работает со всеми форматами. Почти каждый серверный проект на Rust использует serde для запросов, ответов и конфигурации.

## Что вы узнаете

- Выводить `Serialize` и `Deserialize` и подключать формат.
- Управлять именами полей, значениями по умолчанию и необязательными полями атрибутами.
- Выбирать представление перечислений в JSON.
- Читать ошибки разбора и обрабатывать неизвестные поля.

## Пример

```toml
[dependencies]
serde = { version = "1", features = ["derive"] }
serde_json = "1"
```

<!-- editorial: ignore-reason нужны крейты serde и serde_json; вывод ниже получен при запуске с serde 1.0.229 и serde_json 1.0.154 -->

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

Вывод программы:

```text
Order { order_id: 42, customer: "Анна", items: [Item { sku: "BK-1", qty: 2, price_cents: 45000 }], promo_code: None, status: Shipped { tracking: "RU123" }, extra: {"source": String("mobile")} }
{"orderId":42,"customer":"Анна","items":[{"sku":"BK-1","qty":2,"price":45000}],"status":{"type":"shipped","tracking":"RU123"},"source":"mobile"}
ошибка: invalid type: string "сорок два", expected u64 at line 1 column 31
```

## Атрибуты

| Атрибут | Действие |
|---|---|
| `#[serde(rename_all = "camelCase")]` | Поля `order_id` в JSON называются `orderId` |
| `#[serde(rename = "price")]` | Имя одного поля в формате |
| `#[serde(default)]` | Если поля нет во входе, взять `Default::default()` |
| `#[serde(skip_serializing_if = "Option::is_none")]` | Не писать поле, если значение `None` |
| `#[serde(flatten)]` | Поля вложенной структуры или карты на том же уровне |
| `#[serde(deny_unknown_fields)]` | Ошибка при лишнем поле во входе |
| `#[serde(with = "module")]` | Свой способ сериализации поля, например даты в формате RFC 3339 |

`Option<T>` при разборе принимает и `null`, и отсутствующее поле. По умолчанию лишние поля во входе молча игнорируются; в примере их собирает `extra` с `flatten`, поэтому `"source": "mobile"` не потерялся и вернулся при сериализации.

## Перечисления

У перечисления в JSON нет единственного естественного вида, поэтому serde даёт выбор:

| Атрибут | Как выглядит `Shipped { tracking }` |
|---|---|
| по умолчанию (внешний тег) | `{"Shipped": {"tracking": "RU123"}}` |
| `#[serde(tag = "type")]` (внутренний тег) | `{"type": "Shipped", "tracking": "RU123"}` |
| `#[serde(tag = "t", content = "c")]` (соседний тег) | `{"t": "Shipped", "c": {"tracking": "RU123"}}` |
| `#[serde(untagged)]` | `{"tracking": "RU123"}` |

Внутренний тег, как в примере, удобен для API: так выглядят события и сообщения во многих системах. `untagged` пробует варианты по очереди и выдаёт невнятные ошибки; используйте его, только когда формат навязан извне.

## Ошибки и производительность

Ошибка `serde_json` содержит строку и столбец и описание ожидаемого типа, как в выводе выше. Для API её можно вернуть клиенту почти как есть. Если нужен путь до поля (`items[3].qty`), подключите `serde_path_to_error`.

Для разбора без копирования строк поле объявляют как `&'a str` или `Cow<'a, str>` с `#[serde(borrow)]`: строки ссылаются на входной буфер. Это работает только когда в строке нет экранированных символов; `Cow` справляется с обоими случаями.

`serde_json::Value` подходит для данных неизвестной структуры, но типизированная структура и быстрее, и проверяет данные при разборе. Держите `Value` на границах, где формат действительно свободный.

## Типичные ошибки

Хранить деньги в `f64` и сериализовать как число с плавающей точкой. Используйте целые копейки или десятичный тип (`rust_decimal`) с сериализацией в строку.

Менять имя поля в структуре и ломать совместимость API. Фиксируйте внешнее имя через `rename`, тогда внутреннее можно менять свободно.

Использовать `deny_unknown_fields` для данных от внешних сервисов. Партнёр добавит поле, и ваш сервис перестанет принимать его запросы. Для конфигурации, наоборот, этот атрибут полезен: он ловит опечатки в именах параметров.

## Упражнения

1. Добавьте в `Order` поле `created_at` с датой в формате RFC 3339, используя `chrono` или `time` с поддержкой serde.
2. Поменяйте представление `Status` на внешний тег и посмотрите, как изменился JSON.
3. Добавьте `#[serde(deny_unknown_fields)]` к `Item` и разберите JSON с лишним полем. Прочитайте сообщение об ошибке.

## Источники

- [serde.rs](https://serde.rs/)
- [serde: Attributes](https://serde.rs/attributes.html)
- [serde: Enum representations](https://serde.rs/enum-representations.html)
- [Документация крейта serde_json](https://docs.rs/serde_json)
