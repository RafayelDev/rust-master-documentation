---
id: procedural-macros
type: lesson
title: "Процедурные макросы"
level: advanced
status: review
prerequisites: [declarative-macros, traits]
edition: 2024
---

# Процедурные макросы

`#[derive(Serialize)]`, `#[tokio::main]`, `sqlx::query!` — процедурные макросы. Это функции на Rust, которые компилятор вызывает во время сборки: они получают поток токенов и возвращают новый. В отличие от `macro_rules!`, внутри доступна вся мощь языка: можно разобрать структуру, обойти поля, прочитать атрибуты, выдать понятную ошибку компиляции.

## Что вы узнаете

- Различать три вида процедурных макросов: derive, атрибутные и функциональные.
- Создать крейт с процедурным макросом и написать простой derive на `syn` и `quote`.
- Выдавать ошибки компиляции с указанием места в коде пользователя.

## Три вида

| Вид | Как вызывается | Что получает | Пример |
|---|---|---|---|
| Derive | `#[derive(Name)]` над структурой или перечислением | Определение типа; добавляет код, не меняя исходный | `serde::Serialize` |
| Атрибутный | `#[name(args)]` над элементом | Аргументы и сам элемент; заменяет элемент | `#[tokio::main]` |
| Функциональный | `name!(...)` | Токены внутри скобок | `sqlx::query!` |

## Отдельный крейт

Процедурный макрос живёт в собственном крейте с особым типом:

```toml
# describe-derive/Cargo.toml
[package]
name = "describe-derive"
version = "0.1.0"
edition = "2024"

[lib]
proc-macro = true

[dependencies]
syn = "2"
quote = "1"
proc-macro2 = "1"
```

Такой крейт может экспортировать только макросы. Сам трейт, который генерирует derive, обычно объявляют в обычном крейте рядом и реэкспортируют макрос оттуда.

## Derive-макрос

Напишем `#[derive(Describe)]`, который генерирует метод со списком имён полей:

<!-- editorial: ignore-reason код процедурного макроса требует крейта с proc-macro = true и зависимостей syn и quote, проверка компилирует блоки без зависимостей -->
```rust,ignore
use proc_macro::TokenStream;
use quote::quote;
use syn::{parse_macro_input, Data, DeriveInput, Fields};

#[proc_macro_derive(Describe)]
pub fn derive_describe(input: TokenStream) -> TokenStream {
    let ast = parse_macro_input!(input as DeriveInput);
    let name = &ast.ident;

    let fields = match &ast.data {
        Data::Struct(s) => match &s.fields {
            Fields::Named(named) => named.named.iter().map(|f| f.ident.as_ref().unwrap().to_string()).collect::<Vec<_>>(),
            _ => Vec::new(),
        },
        _ => {
            return syn::Error::new_spanned(&ast.ident, "Describe поддерживает только структуры")
                .to_compile_error()
                .into();
        }
    };

    let expanded = quote! {
        impl #name {
            pub fn describe() -> String {
                format!("{} {{ {} }}", stringify!(#name), [#(#fields),*].join(", "))
            }
        }
    };
    expanded.into()
}
```

- `syn` разбирает токены в синтаксическое дерево: `DeriveInput` содержит имя типа, обобщённые параметры, атрибуты и поля.
- `quote!` строит токены из шаблона. `#name` подставляет переменную, `#(#fields),*` — повторяет элементы через запятую, как `$(...),*` в `macro_rules!`.
- `syn::Error::new_spanned` создаёт ошибку, привязанную к месту в коде пользователя. Компилятор подчеркнёт имя перечисления, а не строку внутри макроса.

Использование в другом крейте:

<!-- editorial: ignore-reason пример зависит от крейта describe-derive из этого урока -->
```rust,ignore
use describe_derive::Describe;

#[derive(Describe)]
struct User {
    id: u64,
    email: String,
}

fn main() {
    println!("{}", User::describe()); // User { id, email }
}
```

## Атрибутные и функциональные макросы

Сигнатуры отличаются только числом входов:

<!-- editorial: ignore-reason код процедурного макроса требует крейта с proc-macro = true -->
```rust,ignore
#[proc_macro_attribute]
pub fn timed(args: TokenStream, item: TokenStream) -> TokenStream {
    // args — содержимое скобок #[timed(...)], item — функция под атрибутом
    item
}

#[proc_macro]
pub fn sql(input: TokenStream) -> TokenStream {
    // input — всё, что внутри sql!(...)
    input
}
```

Атрибутный макрос заменяет элемент целиком: если вернуть пустой поток, функция исчезнет. Поэтому обычно макрос разбирает `item` через `syn::ItemFn`, оборачивает тело и возвращает изменённую функцию.

## Цена

Процедурные макросы замедляют сборку: крейт с макросом и `syn` компилируются до основного кода, а сам макрос выполняется при каждой компиляции. Ошибки в сгенерированном коде трудно читать. Отлаживать удобно через `cargo expand` или тесты с крейтом `trybuild`, который проверяет, какие ошибки выдаёт макрос на неверном входе.

## Типичные ошибки

Паниковать внутри макроса при неверном входе. Пользователь увидит «proc macro panicked» без указания места. Возвращайте `syn::Error` с привязкой к токенам.

Генерировать код с короткими путями (`Vec`, `Result`). У пользователя они могут быть переопределены; пишите `::std::vec::Vec`, `::core::result::Result`.

Писать процедурный макрос там, где хватит `macro_rules!` или обобщённой функции.

## Упражнения

1. Создайте рабочее пространство из двух крейтов, `describe` и `describe-derive`, и соберите пример из урока.
2. Добавьте в `Describe` поддержку атрибута `#[describe(skip)]` на поле.
3. Напишите тест на `trybuild`, который проверяет сообщение об ошибке для перечисления.

## Источники

- [The Rust Programming Language, 20.5. Procedural Macros for Generating Code from Attributes](https://doc.rust-lang.org/book/ch20-05-macros.html#procedural-macros-for-generating-code-from-attributes)
- [The Rust Reference: Procedural Macros](https://doc.rust-lang.org/reference/procedural-macros.html)
- [Документация syn](https://docs.rs/syn)
- [Документация quote](https://docs.rs/quote)
- [proc-macro-workshop](https://github.com/dtolnay/proc-macro-workshop)
