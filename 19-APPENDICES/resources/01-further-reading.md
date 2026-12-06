---
id: further-reading
type: guide
title: "Что читать дальше"
status: review
---

# Что читать дальше

Здесь собраны книги, курсы и сайты, которые стоит открыть после этой документации или параллельно с ней. Список короткий намеренно: по каждой теме одна-две проверенные книги лучше двадцати ссылок. Бесплатные материалы отмечены; у платных книг указан издатель, чтобы их было легко найти.

## Если вы только начали

- [The Rust Programming Language](https://doc.rust-lang.org/book/) («Книга»), бесплатно. Официальный учебник, на который ссылаются почти все уроки этой документации. Читайте его подряд, если вам удобнее одна линия изложения.
- [Rust by Example](https://doc.rust-lang.org/rust-by-example/), бесплатно. Те же темы в виде коротких запускаемых примеров.
- [Rustlings](https://github.com/rust-lang/rustlings), бесплатно. Маленькие упражнения, которые нужно довести до компиляции. Хорошо ложатся рядом с главами 3–7.
- [Comprehensive Rust](https://google.github.io/comprehensive-rust/), бесплатно. Курс Google для инженеров, уже знающих другой язык; рассчитан на несколько дней занятий.
- [Exercism, трек Rust](https://exercism.org/tracks/rust), бесплатно. Задачи с проверкой и возможностью получить отзыв наставника.

## Справочники, которые держат открытыми

- [The Rust Reference](https://doc.rust-lang.org/reference/) — точная семантика языка, когда учебника недостаточно.
- [Документация стандартной библиотеки](https://doc.rust-lang.org/std/) — с поиском и исходным кодом каждой функции.
- [The Cargo Book](https://doc.rust-lang.org/cargo/) — всё о `Cargo.toml`, профилях и рабочих пространствах.
- [docs.rs](https://docs.rs/) — документация любого опубликованного крейта; [lib.rs](https://lib.rs/) — каталог крейтов по категориям, удобный для выбора между альтернативами.
- [Индекс кодов ошибок](https://doc.rust-lang.org/error_codes/) и [список линтов Clippy](https://rust-lang.github.io/rust-clippy/).

## Глубже в язык

- Jon Gjengset, «Rust for Rustaceans», No Starch Press. Книга для тех, кто уже пишет на Rust: проектирование API, времена жизни, `unsafe`, макросы, тестирование. Лучшее продолжение после глав 7–9.
- Jim Blandy, Jason Orendorff, Leonora Tindall, «Programming Rust», O'Reilly. Подробный учебник с упором на то, как всё устроено в памяти; полезен тем, кто пришёл из C и C++.
- David Drysdale, [Effective Rust](https://effective-rust.com/), есть бесплатная онлайн-версия. Набор советов в духе «Effective C++»: типы, трейты, зависимости, инструменты.
- [Learn Rust With Entirely Too Many Linked Lists](https://rust-unofficial.github.io/too-many-lists/), бесплатно. Несколько реализаций связного списка, каждая из которых упирается в новое правило владения. Неожиданно хороший способ понять заимствования и `unsafe`.
- [The Rustonomicon](https://doc.rust-lang.org/nomicon/), бесплатно. Официальное руководство по небезопасному коду: что именно вы обещаете компилятору внутри `unsafe`.
- [The Little Book of Rust Macros](https://veykril.github.io/tlborm/), бесплатно. Декларативные макросы подробнее, чем в главе 8.
- [Rust Design Patterns](https://rust-unofficial.github.io/patterns/), бесплатно. Идиомы и антипаттерны.

## Многопоточность и асинхронность

- Mara Bos, [Rust Atomics and Locks](https://marabos.nl/atomics/), O'Reilly; бесплатно читается онлайн. Атомики, порядок памяти и как устроены мьютексы и каналы изнутри. Продолжение урока [«Атомарные операции и порядок памяти»](../../10-CONCURRENCY-AND-ASYNC/06-atomics-and-memory-ordering.md).
- [Asynchronous Programming in Rust](https://rust-lang.github.io/async-book/), бесплатно. Как работают `Future`, исполнители и `Pin`.
- [Tokio tutorial](https://tokio.rs/tokio/tutorial), бесплатно. Пошаговое построение клиента и сервера в стиле Redis.

## Производительность

- Nicholas Nethercote, [The Rust Performance Book](https://nnethercote.github.io/perf-book/), бесплатно. Короткий практический справочник: профилирование, выделения памяти, хеширование, настройки сборки.

## По направлениям

- Серверная разработка: Luca Palmieri, «Zero To Production In Rust» — веб-сервис от первого коммита до развёртывания, с тестами и наблюдаемостью.
- Командная строка: Ken Youens-Clark, «Command-Line Rust», O'Reilly — клоны классических Unix-утилит с тестами.
- Встраиваемые системы: [The Embedded Rust Book](https://docs.rust-embedded.org/book/) и [Embassy book](https://embassy.dev/book/), бесплатно.
- WebAssembly: [Rust and WebAssembly](https://rustwasm.github.io/docs/book/) и [руководство wasm-bindgen](https://rustwasm.github.io/docs/wasm-bindgen/), бесплатно.
- Интеграция с Python: [руководство PyO3](https://pyo3.rs/), бесплатно.
- Фаззинг: [Rust Fuzz Book](https://rust-fuzz.github.io/book/), бесплатно.
- Устройство компилятора: [Rust Compiler Development Guide](https://rustc-dev-guide.rust-lang.org/), бесплатно — если хотите понять, что делает `rustc`, или поучаствовать в его разработке.

## Как следить за языком

- [Блог Rust](https://blog.rust-lang.org/) — анонс каждого выпуска (раз в шесть недель) со списком изменений.
- [Заметки о выпусках](https://doc.rust-lang.org/releases.html) — полный список изменений по версиям.
- [This Week in Rust](https://this-week-in-rust.org/) — еженедельная подборка статей, новых крейтов и принятых RFC.
- [Форум пользователей Rust](https://users.rust-lang.org/) — вопросы любого уровня; отвечают быстро и подробно.
- [Rust Playground](https://play.rust-lang.org/) — запустить пример в браузере и поделиться ссылкой на него в вопросе.
