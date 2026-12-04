<!-- Файл создан командой `python tools/editorial/cli.py report`. Не редактируйте вручную. -->

# Матрица покрытия

Дата: 2026-12-04. Источник плана: `editorial/data/curriculum.toml`.

RU и EN — статус файла (`—` — файла нет). «Ошибки/предупр.» — по обеим версиям.

## 01. Введение

| Урок | id | Уровень | RU | EN | Ошибки/предупр. |
|---|---|---|---|---|---|
| Что такое Rust и какие задачи он решает | `what-is-rust` | начальный | на проверке | на проверке | 0/0 |
| Rust рядом с C, C++, Go, Python и Java | `rust-compared` | начальный | — | — |  |
| Как развивается Rust: релизы, редакции, RFC | `how-rust-is-developed` | начальный | — | — |  |
| Как учить Rust и читать ошибки компилятора | `learning-strategy` | начальный | — | — |  |

## 02. Среда разработки

| Урок | id | Уровень | RU | EN | Ошибки/предупр. |
|---|---|---|---|---|---|
| Установка Rust через rustup | `installing-rust` | начальный | — | — |  |
| Первый проект на Cargo | `first-project` | начальный | — | — |  |
| Редактор и rust-analyzer | `editors-and-rust-analyzer` | начальный | — | — |  |
| Наборы инструментов и компоненты: stable, beta, nightly | `toolchains-and-components` | начальный | — | — |  |
| rustfmt и Clippy | `rustfmt-and-clippy` | начальный | — | — |  |
| Отладка: отладчик, dbg! и журналирование | `debugging` | средний | — | — |  |
| Документация: rustup doc, docs.rs, cargo doc | `reading-documentation` | начальный | — | — |  |

## 03. Основы языка

| Урок | id | Уровень | RU | EN | Ошибки/предупр. |
|---|---|---|---|---|---|
| Переменные, изменяемость и затенение | `variables-and-mutability` | начальный | — | — |  |
| Скалярные типы: числа, bool, char | `scalar-types` | начальный | — | — |  |
| Кортежи и массивы | `compound-types` | начальный | — | — |  |
| Функции | `functions` | начальный | — | — |  |
| Выражения и инструкции | `expressions-and-statements` | начальный | — | — |  |
| Условия и циклы | `control-flow` | начальный | — | — |  |
| Комментарии и документирующие комментарии | `comments-and-doc-comments` | начальный | — | — |  |
| Арифметика, приведение типов и переполнение | `arithmetic-and-overflow` | средний | — | — |  |
| Модули, пути и видимость | `modules-and-paths` | начальный | — | — |  |

## 04. Система владения

| Урок | id | Уровень | RU | EN | Ошибки/предупр. |
|---|---|---|---|---|---|
| Стек и куча | `stack-and-heap` | начальный | — | — |  |
| Правила владения | `ownership-rules` | начальный | на проверке | на проверке | 0/0 |
| Перемещение, Copy и Clone | `move-copy-clone` | начальный | — | — |  |
| Ссылки и заимствование | `references-and-borrowing` | начальный | на проверке | на проверке | 0/0 |
| Срезы | `slices` | начальный | — | — |  |
| Времена жизни: основы | `lifetimes-basics` | средний | — | — |  |
| Правила вывода времён жизни | `lifetime-elision` | средний | — | — |  |
| Как работать с анализатором заимствований | `borrow-checker-patterns` | средний | — | — |  |
| Drop и RAII | `drop-and-raii` | средний | — | — |  |
| Продвинутые времена жизни: 'static, вариантность, HRTB | `advanced-lifetimes` | продвинутый | — | — |  |

## 05. Данные и коллекции

| Урок | id | Уровень | RU | EN | Ошибки/предупр. |
|---|---|---|---|---|---|
| Структуры | `structs` | начальный | — | — |  |
| Методы и блоки impl | `methods-and-impl` | начальный | — | — |  |
| Перечисления | `enums` | начальный | — | — |  |
| Option вместо null | `option` | начальный | — | — |  |
| Сопоставление с образцом: match, if let, let else | `pattern-matching` | начальный | — | — |  |
| Строки: String, &str и UTF-8 | `strings` | начальный | — | — |  |
| Вектор Vec<T> | `vec` | начальный | — | — |  |
| HashMap и BTreeMap | `hashmap-and-btreemap` | начальный | — | — |  |
| VecDeque, HashSet, BinaryHeap и другие коллекции | `other-collections` | средний | — | — |  |
| Итераторы | `iterators` | начальный | — | — |  |
| Замыкания | `closures` | начальный | — | — |  |
| Проектирование через типы: newtype и недопустимые состояния | `type-driven-design` | средний | — | — |  |

## 06. Обработка ошибок

| Урок | id | Уровень | RU | EN | Ошибки/предупр. |
|---|---|---|---|---|---|
| Паника и когда она допустима | `panic` | начальный | — | — |  |
| Result и оператор ? | `result-and-question-mark` | начальный | — | — |  |
| Собственные типы ошибок | `custom-error-types` | средний | — | — |  |
| Трейт Error и преобразование ошибок | `error-trait-and-conversion` | средний | — | — |  |
| thiserror и anyhow | `thiserror-and-anyhow` | средний | — | — |  |
| Проектирование ошибок в библиотеках и приложениях | `error-design` | продвинутый | — | — |  |

## 07. Обобщённые типы и трейты

| Урок | id | Уровень | RU | EN | Ошибки/предупр. |
|---|---|---|---|---|---|
| Обобщённые типы | `generics` | начальный | — | — |  |
| Трейты | `traits` | начальный | — | — |  |
| Ограничения трейтов и where | `trait-bounds` | средний | — | — |  |
| Стандартные трейты: Debug, Clone, PartialEq, Ord, Hash, Default | `standard-traits` | средний | — | — |  |
| From, Into, TryFrom, AsRef | `conversion-traits` | средний | — | — |  |
| Перегрузка операторов | `operator-overloading` | средний | — | — |  |
| Трейт-объекты и dyn | `trait-objects` | средний | — | — |  |
| Ассоциированные типы и константы | `associated-items` | средний | — | — |  |
| Реализация Iterator | `implementing-iterator` | средний | — | — |  |
| Константные параметры | `const-generics` | средний | — | — |  |
| Когерентность и правило сироты | `coherence-and-orphan-rule` | продвинутый | — | — |  |
| GAT, супертрейты и обобщённые реализации | `advanced-traits` | продвинутый | — | — |  |

## 08. Продвинутые возможности

| Урок | id | Уровень | RU | EN | Ошибки/предупр. |
|---|---|---|---|---|---|
| Box<T> и рекурсивные типы | `smart-pointers-box` | средний | — | — |  |
| Rc и Arc: разделяемое владение | `rc-and-arc` | средний | — | — |  |
| Внутренняя изменяемость: Cell и RefCell | `interior-mutability` | средний | — | — |  |
| Декларативные макросы macro_rules! | `declarative-macros` | средний | — | — |  |
| Процедурные макросы | `procedural-macros` | продвинутый | — | — |  |
| Продвинутые образцы | `advanced-patterns` | средний | — | — |  |
| Псевдонимы типов, тип !, типы без размера | `advanced-types` | продвинутый | — | — |  |
| Указатели на функции и возврат замыканий | `function-pointers` | средний | — | — |  |
| Pin и самоссылающиеся типы | `pin-and-self-referential` | продвинутый | — | — |  |
| PhantomData и состояния в типах | `phantom-and-typestate` | продвинутый | — | — |  |

## 09. Память и внутреннее устройство

| Урок | id | Уровень | RU | EN | Ошибки/предупр. |
|---|---|---|---|---|---|
| Размещение данных: размер, выравнивание, repr | `memory-layout` | средний | — | — |  |
| Абстракции с нулевой стоимостью на практике | `zero-cost-abstractions` | средний | — | — |  |
| Мономорфизация и динамическая диспетчеризация | `monomorphization-and-dispatch` | средний | — | — |  |
| Оптимизация ниш и размер Option | `niche-optimization` | продвинутый | — | — |  |
| Порядок Drop и утечки памяти | `drop-order-and-leaks` | продвинутый | — | — |  |
| Аллокаторы | `allocators` | продвинутый | — | — |  |
| Как компилируется Rust: HIR, MIR, LLVM | `compilation-pipeline` | продвинутый | — | — |  |

## 10. Многопоточность и асинхронность

| Урок | id | Уровень | RU | EN | Ошибки/предупр. |
|---|---|---|---|---|---|
| Потоки | `threads` | средний | — | — |  |
| Потоки с ограниченной областью: thread::scope | `scoped-threads` | средний | — | — |  |
| Каналы | `message-passing` | средний | — | — |  |
| Mutex, RwLock и Arc | `shared-state` | средний | — | — |  |
| Send и Sync | `send-and-sync` | средний | — | — |  |
| Атомарные операции и порядок памяти | `atomics-and-memory-ordering` | продвинутый | — | — |  |
| Параллельная обработка данных с Rayon | `rayon` | средний | — | — |  |
| Основы async/await | `async-basics` | средний | — | — |  |
| Future и исполнители | `futures-and-executors` | продвинутый | — | — |  |
| Tokio на практике | `tokio` | средний | — | — |  |
| Отмена, тайм-ауты, select и обратное давление | `async-patterns` | продвинутый | — | — |  |

## 11. Небезопасный код и FFI

| Урок | id | Уровень | RU | EN | Ошибки/предупр. |
|---|---|---|---|---|---|
| Что разрешает unsafe | `unsafe-superpowers` | продвинутый | — | — |  |
| Сырые указатели | `raw-pointers` | продвинутый | — | — |  |
| Безопасные абстракции над unsafe | `safe-abstractions` | продвинутый | — | — |  |
| Неопределённое поведение и Miri | `undefined-behavior-and-miri` | продвинутый | — | — |  |
| Вызов C из Rust | `ffi-calling-c` | продвинутый | — | — |  |
| Библиотека на Rust для C | `ffi-exposing-rust` | продвинутый | — | — |  |
| bindgen и cbindgen | `bindgen-and-cbindgen` | продвинутый | — | — |  |
| Rust в Python (PyO3), Node.js и других языках | `rust-from-other-languages` | средний | — | — |  |

## 12. Cargo и экосистема

| Урок | id | Уровень | RU | EN | Ошибки/предупр. |
|---|---|---|---|---|---|
| Пакеты, крейты и модули | `packages-and-crates` | начальный | — | — |  |
| Зависимости и SemVer | `dependencies-and-semver` | начальный | — | — |  |
| Features в Cargo | `cargo-features` | средний | — | — |  |
| Рабочие пространства | `workspaces` | средний | — | — |  |
| Профили сборки и настройка | `profiles-and-build-config` | средний | — | — |  |
| Сценарии сборки build.rs | `build-scripts` | продвинутый | — | — |  |
| Документация с rustdoc | `rustdoc` | начальный | — | — |  |
| Публикация на crates.io | `publishing` | средний | — | — |  |
| Обзор основных крейтов | `essential-crates` | начальный | — | — |  |
| Кросс-компиляция | `cross-compilation` | продвинутый | — | — |  |

## 13. Тестирование и качество

| Урок | id | Уровень | RU | EN | Ошибки/предупр. |
|---|---|---|---|---|---|
| Модульные тесты | `unit-tests` | начальный | — | — |  |
| Интеграционные тесты | `integration-tests` | начальный | — | — |  |
| Тесты в документации | `doc-tests` | начальный | — | — |  |
| Тестирование свойств с proptest | `property-testing` | средний | — | — |  |
| Фаззинг | `fuzzing` | продвинутый | — | — |  |
| Бенчмарки с criterion | `benchmarks` | средний | — | — |  |
| Линты Clippy и собственные правила проекта | `clippy-lints` | средний | — | — |  |
| Покрытие кода | `code-coverage` | средний | — | — |  |
| CI для проекта на Rust | `ci-for-rust` | средний | — | — |  |

## 14. Производительность

| Урок | id | Уровень | RU | EN | Ошибки/предупр. |
|---|---|---|---|---|---|
| Сначала измерить: профилирование | `measure-first` | средний | — | — |  |
| Меньше выделений памяти | `fewer-allocations` | средний | — | — |  |
| Данные и кэш процессора | `data-oriented-design` | продвинутый | — | — |  |
| Итераторы, циклы и автовекторизация | `iterators-and-vectorization` | продвинутый | — | — |  |
| SIMD | `simd` | продвинутый | — | — |  |
| LTO, codegen-units и PGO | `release-optimizations` | продвинутый | — | — |  |
| Переписать горячий участок на Rust: методика | `rewriting-hot-paths` | средний | — | — |  |
| Размер исполняемого файла | `binary-size` | средний | — | — |  |

## 15. Архитектура программ

| Урок | id | Уровень | RU | EN | Ошибки/предупр. |
|---|---|---|---|---|---|
| Структура проекта | `project-structure` | средний | — | — |  |
| Проектирование API | `api-design` | средний | — | — |  |
| Ошибки и конфигурация приложения | `application-errors-and-config` | средний | — | — |  |
| Трейты для подмены зависимостей и тестов | `traits-for-testability` | средний | — | — |  |
| Конечные автоматы на типах | `state-machines` | продвинутый | — | — |  |
| Расширяемость и плагины | `plugin-architecture` | продвинутый | — | — |  |
| Постепенный перенос кодовой базы на Rust | `incremental-migration` | продвинутый | — | — |  |

## 16. Специализации

| Урок | id | Уровень | RU | EN | Ошибки/предупр. |
|---|---|---|---|---|---|
| systems/Утилита командной строки с clap | `cli-with-clap` | средний | — | — |  |
| systems/Файлы, каталоги и процессы | `files-and-processes` | средний | — | — |  |
| systems/Сигналы, переменные окружения и платформенный код | `os-interfaces` | продвинутый | — | — |  |
| backend/Сериализация с serde | `serde` | средний | — | — |  |
| backend/HTTP-сервис на axum | `http-with-axum` | средний | — | — |  |
| backend/Базы данных с sqlx | `databases-with-sqlx` | средний | — | — |  |
| backend/Журналирование и трассировка с tracing | `observability-with-tracing` | средний | — | — |  |
| backend/Сборка и развёртывание сервиса | `backend-deployment` | средний | — | — |  |
| game-development/Игровой цикл и время кадра | `game-loop` | средний | — | — |  |
| game-development/ECS на Bevy | `bevy-ecs` | средний | — | — |  |
| game-development/Графика с wgpu | `rendering-with-wgpu` | продвинутый | — | — |  |
| embedded/Программы без std | `no-std` | продвинутый | — | — |  |
| embedded/embedded-hal и драйверы | `embedded-hal` | продвинутый | — | — |  |
| embedded/RTIC и Embassy | `rtic-and-embassy` | продвинутый | — | — |  |
| webassembly/Основы WebAssembly | `wasm-basics` | средний | — | — |  |
| webassembly/wasm-bindgen и JavaScript | `wasm-bindgen` | средний | — | — |  |
| webassembly/WASI и Wasm вне браузера | `wasi` | продвинутый | — | — |  |
| data-and-ml/Обработка таблиц с Polars | `polars` | средний | — | — |  |
| data-and-ml/Многомерные массивы с ndarray | `ndarray` | средний | — | — |  |
| data-and-ml/Машинное обучение: Candle и Burn | `ml-with-candle-and-burn` | продвинутый | — | — |  |
| high-performance/Шаблоны параллельных вычислений | `parallel-patterns` | продвинутый | — | — |  |
| high-performance/Вычисления на GPU | `gpu-computing` | продвинутый | — | — |  |
| high-performance/Численные методы и точность | `numerics` | продвинутый | — | — |  |
| networking-and-security/TCP и UDP | `tcp-and-udp` | средний | — | — |  |
| networking-and-security/TLS с rustls | `tls-with-rustls` | продвинутый | — | — |  |
| networking-and-security/Криптографические крейты | `cryptography-crates` | продвинутый | — | — |  |
| networking-and-security/Безопасное программирование на Rust | `secure-coding` | продвинутый | — | — |  |

## 17. Справочник

| Урок | id | Уровень | RU | EN | Ошибки/предупр. |
|---|---|---|---|---|---|
| language/Синтаксис одной страницей | `syntax-reference` | начальный | — | — |  |
| standard-library/Карта стандартной библиотеки | `std-map` | начальный | — | — |  |
| cargo/Команды Cargo | `cargo-commands` | начальный | — | — |  |
| cargo/Поля Cargo.toml | `cargo-manifest` | начальный | — | — |  |
| compiler/Флаги rustc | `rustc-flags` | средний | — | — |  |
| attributes/Атрибуты | `attributes-reference` | средний | — | — |  |
| keywords/Ключевые слова Rust | `keywords-reference` | начальный | — | — |  |
| macros/Макросы стандартной библиотеки | `std-macros` | начальный | — | — |  |
| error-codes/Частые ошибки компилятора | `common-error-codes` | начальный | — | — |  |

## 18. Практика

| Урок | id | Уровень | RU | EN | Ошибки/предупр. |
|---|---|---|---|---|---|
| exercises/Упражнения: основы языка | `exercises-fundamentals` | начальный | — | — |  |
| exercises/Упражнения: владение и заимствование | `exercises-ownership` | начальный | на проверке | на проверке | 0/0 |
| exercises/Упражнения: данные и коллекции | `exercises-data-structures` | начальный | — | — |  |
| exercises/Упражнения: обработка ошибок | `exercises-errors` | начальный | — | — |  |
| exercises/Упражнения: обобщённые типы и трейты | `exercises-traits` | средний | — | — |  |
| exercises/Упражнения: многопоточность | `exercises-concurrency` | средний | — | — |  |
| solutions/Решения: основы языка | `solutions-fundamentals` | начальный | — | — |  |
| solutions/Решения: владение и заимствование | `solutions-ownership` | начальный | на проверке | на проверке | 0/0 |
| projects/Проект: поиск по файлам | `project-text-search` | начальный | — | — |  |
| projects/Проект: парсер JSON | `project-json-parser` | средний | — | — |  |
| projects/Проект: хранилище ключ-значение | `project-key-value-store` | средний | — | — |  |
| projects/Проект: многопоточный HTTP-сервер | `project-http-server` | средний | — | — |  |
| projects/Проект: асинхронный чат на Tokio | `project-async-chat` | продвинутый | — | — |  |
| projects/Проект: ускорить модуль Python с PyO3 | `project-python-extension` | средний | — | — |  |
| projects/Проект: «Жизнь» Конвея в браузере на Wasm | `project-wasm-life` | средний | — | — |  |
| projects/Проект: светодиод на микроконтроллере | `project-embedded-blink` | продвинутый | — | — |  |

## 19. Приложения

| Урок | id | Уровень | RU | EN | Ошибки/предупр. |
|---|---|---|---|---|---|
| editions/Редакции 2015, 2018, 2021 и 2024 | `editions-overview` | средний | — | — |  |
| migration-guides/Rust для программистов на Python | `from-python` | начальный | — | — |  |
| migration-guides/Rust для программистов на C и C++ | `from-cpp` | начальный | — | — |  |
| migration-guides/Rust для программистов на Go | `from-go` | начальный | — | — |  |
| migration-guides/Rust для программистов на Java и C# | `from-java-and-csharp` | начальный | — | — |  |
| migration-guides/Rust для программистов на JavaScript и TypeScript | `from-javascript` | начальный | — | — |  |
| resources/Что читать дальше | `further-reading` | начальный | — | — |  |
