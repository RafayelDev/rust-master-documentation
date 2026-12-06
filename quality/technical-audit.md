<!-- Файл создан командой `python tools/editorial/cli.py report`. Не редактируйте вручную. -->

# Технический аудит кода

Дата: 2026-12-06.

- Компилятор: `rustc 1.100.1 (20ddd0171 2026-11-25)`
- Блоков `rust`: 992; проверено успешно: 844; с ошибками: 0; пропущено (`ignore`): 148
- Режимы: компиляция 62, запуск со сверкой вывода 644, ожидаемая ошибка компиляции 126, ожидаемая паника 12
- Взято из кэша: 844
- Пакеты Cargo в этом запуске не проверялись (нужен флаг `--cargo`).

## Проблемы

| Файл | Строка | Правило | Сообщение |
|---|---|---|---|
| `02-DEVELOPMENT-ENVIRONMENT/02-first-project.en.md` | 27 | COD005 | 113 символов (лимит 100) |
| `02-DEVELOPMENT-ENVIRONMENT/02-first-project.md` | 26 | COD005 | 113 символов (лимит 100) |
| `07-GENERICS-AND-TRAITS/01-generics.en.md` | 103 | COD005 | 116 символов (лимит 100) |
| `07-GENERICS-AND-TRAITS/01-generics.md` | 102 | COD005 | 116 символов (лимит 100) |
| `08-ADVANCED-FEATURES/01-smart-pointers-box.en.md` | 64 | COD005 | 102 символов (лимит 100) |
| `08-ADVANCED-FEATURES/01-smart-pointers-box.md` | 63 | COD005 | 102 символов (лимит 100) |
| `08-ADVANCED-FEATURES/02-rc-and-arc.en.md` | 96 | COD005 | 116 символов (лимит 100) |
| `08-ADVANCED-FEATURES/02-rc-and-arc.md` | 95 | COD005 | 116 символов (лимит 100) |
| `08-ADVANCED-FEATURES/05-procedural-macros.en.md` | 69 | COD005 | 122 символов (лимит 100) |
| `08-ADVANCED-FEATURES/05-procedural-macros.md` | 68 | COD005 | 122 символов (лимит 100) |
| `10-CONCURRENCY-AND-ASYNC/07-rayon.en.md` | 85 | COD005 | 105 символов (лимит 100) |
| `10-CONCURRENCY-AND-ASYNC/07-rayon.md` | 84 | COD005 | 105 символов (лимит 100) |
| `11-UNSAFE-AND-FFI/05-ffi-calling-c.en.md` | 75 | COD005 | 114 символов (лимит 100) |
| `11-UNSAFE-AND-FFI/05-ffi-calling-c.md` | 74 | COD005 | 114 символов (лимит 100) |
| `15-SOFTWARE-ARCHITECTURE/03-application-errors-and-config.en.md` | 74 | COD005 | 107 символов (лимит 100) |
| `15-SOFTWARE-ARCHITECTURE/03-application-errors-and-config.md` | 73 | COD005 | 107 символов (лимит 100) |
| `15-SOFTWARE-ARCHITECTURE/04-traits-for-testability.en.md` | 59 | COD005 | 103 символов (лимит 100) |
| `15-SOFTWARE-ARCHITECTURE/04-traits-for-testability.md` | 58 | COD005 | 103 символов (лимит 100) |
| `16-SPECIALIZATIONS/backend/03-databases-with-sqlx.en.md` | 27 | COD005 | 113 символов (лимит 100) |
| `16-SPECIALIZATIONS/backend/03-databases-with-sqlx.md` | 26 | COD005 | 113 символов (лимит 100) |
| `16-SPECIALIZATIONS/data-and-ml/02-ndarray.en.md` | 43 | COD005 | 109 символов (лимит 100) |
| `16-SPECIALIZATIONS/data-and-ml/02-ndarray.md` | 42 | COD005 | 109 символов (лимит 100) |
| `16-SPECIALIZATIONS/embedded/02-embedded-hal.en.md` | 75 | COD005 | 101 символов (лимит 100) |
| `16-SPECIALIZATIONS/embedded/02-embedded-hal.md` | 74 | COD005 | 101 символов (лимит 100) |
| `16-SPECIALIZATIONS/high-performance/01-parallel-patterns.en.md` | 34 | COD005 | 103 символов (лимит 100) |
| `16-SPECIALIZATIONS/high-performance/01-parallel-patterns.md` | 33 | COD005 | 103 символов (лимит 100) |
| `16-SPECIALIZATIONS/networking-and-security/03-cryptography-crates.en.md` | 89 | COD005 | 102 символов (лимит 100) |
| `16-SPECIALIZATIONS/networking-and-security/03-cryptography-crates.md` | 88 | COD005 | 102 символов (лимит 100) |
| `16-SPECIALIZATIONS/networking-and-security/04-secure-coding.en.md` | 92 | COD005 | 107 символов (лимит 100) |
| `16-SPECIALIZATIONS/networking-and-security/04-secure-coding.md` | 91 | COD005 | 107 символов (лимит 100) |
| `16-SPECIALIZATIONS/systems/01-cli-with-clap.en.md` | 115 | COD005 | 107 символов (лимит 100) |
| `16-SPECIALIZATIONS/systems/01-cli-with-clap.md` | 114 | COD005 | 107 символов (лимит 100) |
| `19-APPENDICES/migration-guides/04-from-java-and-csharp.en.md` | 66 | COD005 | 107 символов (лимит 100) |
| `19-APPENDICES/migration-guides/04-from-java-and-csharp.md` | 65 | COD005 | 107 символов (лимит 100) |

## Непроверяемые блоки и причины

| Файл | Строка | Причина |
|---|---|---|
| `02-DEVELOPMENT-ENVIRONMENT/06-debugging.en.md` | 96 | needs the external crates log and env_logger |
| `02-DEVELOPMENT-ENVIRONMENT/06-debugging.md` | 95 | нужны внешние крейты log и env_logger |
| `03-RUST-FUNDAMENTALS/09-modules-and-paths.en.md` | 75 | a multi-file example; the block alone does not compile |
| `03-RUST-FUNDAMENTALS/09-modules-and-paths.md` | 74 | пример из нескольких файлов, отдельный блок не компилируется |
| `06-ERROR-HANDLING/05-thiserror-and-anyhow.en.md` | 34 | the example uses the external thiserror crate; the check compiles blocks without dependencies |
| `06-ERROR-HANDLING/05-thiserror-and-anyhow.en.md` | 75 | the example uses the external anyhow crate; the check compiles blocks without dependencies |
| `06-ERROR-HANDLING/05-thiserror-and-anyhow.md` | 33 | пример использует внешний крейт thiserror, проверка компилирует блоки без зависимостей |
| `06-ERROR-HANDLING/05-thiserror-and-anyhow.md` | 74 | пример использует внешний крейт anyhow, проверка компилирует блоки без зависимостей |
| `08-ADVANCED-FEATURES/05-procedural-macros.en.md` | 56 | procedural macro code needs a crate with proc-macro = true and the syn and quote dependencies; the check compiles blocks without dependencies |
| `08-ADVANCED-FEATURES/05-procedural-macros.en.md` | 96 | the example depends on the describe-derive crate from this lesson |
| `08-ADVANCED-FEATURES/05-procedural-macros.en.md` | 115 | procedural macro code needs a crate with proc-macro = true |
| `08-ADVANCED-FEATURES/05-procedural-macros.md` | 55 | код процедурного макроса требует крейта с proc-macro = true и зависимостей syn и quote, проверка компилирует блоки без зависимостей |
| `08-ADVANCED-FEATURES/05-procedural-macros.md` | 95 | пример зависит от крейта describe-derive из этого урока |
| `08-ADVANCED-FEATURES/05-procedural-macros.md` | 114 | код процедурного макроса требует крейта с proc-macro = true |
| `09-MEMORY-AND-INTERNALS/06-allocators.en.md` | 90 | the example uses the external mimalloc crate; the check compiles blocks without dependencies |
| `09-MEMORY-AND-INTERNALS/06-allocators.md` | 89 | пример использует внешний крейт mimalloc, проверка компилирует блоки без зависимостей |
| `10-CONCURRENCY-AND-ASYNC/07-rayon.en.md` | 31 | the example uses the external rayon crate; the check compiles blocks without dependencies |
| `10-CONCURRENCY-AND-ASYNC/07-rayon.en.md` | 60 | the example uses the external rayon crate |
| `10-CONCURRENCY-AND-ASYNC/07-rayon.md` | 30 | пример использует внешний крейт rayon, проверка компилирует блоки без зависимостей |
| `10-CONCURRENCY-AND-ASYNC/07-rayon.md` | 59 | пример использует внешний крейт rayon |
| `10-CONCURRENCY-AND-ASYNC/08-async-basics.en.md` | 83 | the example uses the external tokio crate; the check compiles blocks without dependencies |
| `10-CONCURRENCY-AND-ASYNC/08-async-basics.md` | 82 | пример использует внешний крейт tokio, проверка компилирует блоки без зависимостей |
| `10-CONCURRENCY-AND-ASYNC/09-futures-and-executors.en.md` | 25 | the standard library trait definition is shown for reading; it can't be declared again |
| `10-CONCURRENCY-AND-ASYNC/09-futures-and-executors.md` | 24 | определение трейта из стандартной библиотеки приведено для чтения, его нельзя объявить повторно |
| `10-CONCURRENCY-AND-ASYNC/10-tokio.en.md` | 36 | the example uses the external tokio crate and opens a network port |
| `10-CONCURRENCY-AND-ASYNC/10-tokio.en.md` | 66 | the example uses the external tokio crate |
| `10-CONCURRENCY-AND-ASYNC/10-tokio.en.md` | 105 | the example uses the external tokio crate |
| `10-CONCURRENCY-AND-ASYNC/10-tokio.en.md` | 118 | the example uses the external tokio crate |
| `10-CONCURRENCY-AND-ASYNC/10-tokio.md` | 35 | пример использует внешний крейт tokio и открывает сетевой порт |
| `10-CONCURRENCY-AND-ASYNC/10-tokio.md` | 65 | пример использует внешний крейт tokio |
| `10-CONCURRENCY-AND-ASYNC/10-tokio.md` | 104 | пример использует внешний крейт tokio |
| `10-CONCURRENCY-AND-ASYNC/10-tokio.md` | 117 | пример использует внешний крейт tokio |
| `10-CONCURRENCY-AND-ASYNC/11-async-patterns.en.md` | 26 | the example uses the external tokio crate |
| `10-CONCURRENCY-AND-ASYNC/11-async-patterns.en.md` | 42 | the example uses the external tokio crate |
| `10-CONCURRENCY-AND-ASYNC/11-async-patterns.en.md` | 78 | the example uses the external tokio and futures crates |
| `10-CONCURRENCY-AND-ASYNC/11-async-patterns.en.md` | 108 | the example uses the external tokio crate |
| `10-CONCURRENCY-AND-ASYNC/11-async-patterns.md` | 25 | пример использует внешний крейт tokio |
| `10-CONCURRENCY-AND-ASYNC/11-async-patterns.md` | 41 | пример использует внешний крейт tokio |
| `10-CONCURRENCY-AND-ASYNC/11-async-patterns.md` | 77 | пример использует внешние крейты tokio и futures |
| `10-CONCURRENCY-AND-ASYNC/11-async-patterns.md` | 107 | пример использует внешний крейт tokio |
| `11-UNSAFE-AND-FFI/05-ffi-calling-c.en.md` | 98 | the example needs the external libsqlite3 library, which isn't available in the check environment |
| `11-UNSAFE-AND-FFI/05-ffi-calling-c.md` | 97 | пример требует внешней библиотеки libsqlite3, которой нет в среде проверки |
| `11-UNSAFE-AND-FFI/06-ffi-exposing-rust.en.md` | 140 | the snippet shows a handling pattern; the parse_config function isn't defined |
| `11-UNSAFE-AND-FFI/06-ffi-exposing-rust.md` | 139 | фрагмент показывает шаблон обработки, функция parse_config не определена |
| `11-UNSAFE-AND-FFI/07-bindgen-and-cbindgen.en.md` | 31 | the build script needs the external bindgen crate and an installed libclang |
| `11-UNSAFE-AND-FFI/07-bindgen-and-cbindgen.en.md` | 55 | bindings.rs is created by the build script and doesn't exist in the check environment |
| `11-UNSAFE-AND-FFI/07-bindgen-and-cbindgen.md` | 30 | сценарий сборки требует внешнего крейта bindgen и установленного libclang |
| `11-UNSAFE-AND-FFI/07-bindgen-and-cbindgen.md` | 54 | файл bindings.rs создаётся сценарием сборки и в среде проверки отсутствует |
| `11-UNSAFE-AND-FFI/08-rust-from-other-languages.en.md` | 29 | the example uses the external pyo3 crate and is built with maturin |
| `11-UNSAFE-AND-FFI/08-rust-from-other-languages.md` | 28 | пример использует внешний крейт pyo3 и собирается через maturin |
| `12-CARGO-AND-ECOSYSTEM/03-cargo-features.en.md` | 96 | the example shows the reaction to a feature combination that can't be enabled in a standalone block |
| `12-CARGO-AND-ECOSYSTEM/03-cargo-features.md` | 95 | пример показывает реакцию на сочетание features, которое нельзя включить в одиночном блоке |
| `12-CARGO-AND-ECOSYSTEM/06-build-scripts.en.md` | 45 | OUT_DIR exists only when building through Cargo with a build.rs script |
| `12-CARGO-AND-ECOSYSTEM/06-build-scripts.en.md` | 80 | needs the cc crate from build-dependencies and a C compiler |
| `12-CARGO-AND-ECOSYSTEM/06-build-scripts.md` | 44 | OUT_DIR существует только при сборке через Cargo со сценарием build.rs |
| `12-CARGO-AND-ECOSYSTEM/06-build-scripts.md` | 79 | нужен крейт cc из build-dependencies и C-компилятор |
| `12-CARGO-AND-ECOSYSTEM/07-rustdoc.en.md` | 106 | an inner crate attribute only makes sense at the top of lib.rs |
| `12-CARGO-AND-ECOSYSTEM/07-rustdoc.md` | 105 | внутренний атрибут крейта имеет смысл только в начале lib.rs |
| `13-TESTING-AND-QUALITY/02-integration-tests.en.md` | 73 | the CARGO_MANIFEST_DIR variable is set only when building through Cargo |
| `13-TESTING-AND-QUALITY/02-integration-tests.en.md` | 86 | the test crate uses the textstats library, which doesn't exist when a single block is checked |
| `13-TESTING-AND-QUALITY/02-integration-tests.en.md` | 143 | the CARGO_BIN_EXE_textstats variable exists only in integration tests of a package with an executable |
| `13-TESTING-AND-QUALITY/02-integration-tests.md` | 72 | переменная CARGO_MANIFEST_DIR задаётся только при сборке через Cargo |
| `13-TESTING-AND-QUALITY/02-integration-tests.md` | 85 | тестовый крейт подключает библиотеку textstats, которой нет при проверке отдельного блока |
| `13-TESTING-AND-QUALITY/02-integration-tests.md` | 142 | переменная CARGO_BIN_EXE_textstats существует только в интеграционных тестах пакета с исполняемым файлом |
| `13-TESTING-AND-QUALITY/04-property-testing.en.md` | 91 | needs the proptest crate from dev-dependencies |
| `13-TESTING-AND-QUALITY/04-property-testing.md` | 90 | нужен крейт proptest из dev-dependencies |
| `13-TESTING-AND-QUALITY/05-fuzzing.en.md` | 47 | needs the libfuzzer-sys crate and a nightly build through cargo-fuzz |
| `13-TESTING-AND-QUALITY/05-fuzzing.en.md` | 65 | needs the arbitrary and libfuzzer-sys crates, plus the mylib library under test |
| `13-TESTING-AND-QUALITY/05-fuzzing.md` | 46 | нужны крейт libfuzzer-sys и nightly-сборка через cargo-fuzz |
| `13-TESTING-AND-QUALITY/05-fuzzing.md` | 64 | нужны крейты arbitrary и libfuzzer-sys, а также тестируемая библиотека mylib |
| `13-TESTING-AND-QUALITY/06-benchmarks.en.md` | 59 | needs the criterion crate from dev-dependencies and a run through cargo bench |
| `13-TESTING-AND-QUALITY/06-benchmarks.md` | 58 | нужен крейт criterion из dev-dependencies и запуск через cargo bench |
| `15-SOFTWARE-ARCHITECTURE/03-application-errors-and-config.en.md` | 132 | needs the anyhow crate and application modules that don't exist in a standalone block |
| `15-SOFTWARE-ARCHITECTURE/03-application-errors-and-config.md` | 131 | нужен крейт anyhow и модули приложения, которых нет в отдельном блоке |
| `15-SOFTWARE-ARCHITECTURE/04-traits-for-testability.en.md` | 112 | the fragment shows only the declaration and uses the traits from the previous example |
| `15-SOFTWARE-ARCHITECTURE/04-traits-for-testability.md` | 111 | фрагмент показывает только объявление и использует трейты из предыдущего примера |
| `16-SPECIALIZATIONS/backend/01-serde.en.md` | 31 | needs the serde and serde_json crates; the output below was obtained by running with serde 1.0.229 and serde_json 1.0.154 |
| `16-SPECIALIZATIONS/backend/01-serde.md` | 30 | нужны крейты serde и serde_json; вывод ниже получен при запуске с serde 1.0.229 и serde_json 1.0.154 |
| `16-SPECIALIZATIONS/backend/02-http-with-axum.en.md` | 34 | needs the axum, tokio, serde and serde_json crates; the example is written for axum 0.8 |
| `16-SPECIALIZATIONS/backend/02-http-with-axum.en.md` | 140 | continues the previous example and needs the tower-http crate |
| `16-SPECIALIZATIONS/backend/02-http-with-axum.en.md` | 157 | needs the axum, tokio and tower crates, plus the app function from the example above |
| `16-SPECIALIZATIONS/backend/02-http-with-axum.md` | 33 | нужны крейты axum, tokio, serde и serde_json; пример написан для axum 0.8 |
| `16-SPECIALIZATIONS/backend/02-http-with-axum.md` | 139 | продолжение предыдущего примера, нужен крейт tower-http |
| `16-SPECIALIZATIONS/backend/02-http-with-axum.md` | 156 | нужны крейты axum, tokio и tower, а также функция app из примера выше |
| `16-SPECIALIZATIONS/backend/03-databases-with-sqlx.en.md` | 33 | needs the sqlx, tokio, chrono and anyhow crates, plus a running PostgreSQL |
| `16-SPECIALIZATIONS/backend/03-databases-with-sqlx.en.md` | 80 | at compile time the query_as! macro connects to the database from DATABASE_URL or reads the .sqlx directory |
| `16-SPECIALIZATIONS/backend/03-databases-with-sqlx.en.md` | 100 | needs the sqlx crate and a database with an accounts table |
| `16-SPECIALIZATIONS/backend/03-databases-with-sqlx.md` | 32 | нужны крейты sqlx, tokio, chrono и anyhow, а также запущенный PostgreSQL |
| `16-SPECIALIZATIONS/backend/03-databases-with-sqlx.md` | 79 | макрос query_as! при компиляции подключается к базе из DATABASE_URL или читает каталог .sqlx |
| `16-SPECIALIZATIONS/backend/03-databases-with-sqlx.md` | 99 | нужен крейт sqlx и база данных с таблицей accounts |
| `16-SPECIALIZATIONS/backend/04-observability-with-tracing.en.md` | 31 | needs the tracing and tracing-subscriber crates |
| `16-SPECIALIZATIONS/backend/04-observability-with-tracing.en.md` | 94 | needs the tracing and tokio crates, and the run_job function lives in the application code |
| `16-SPECIALIZATIONS/backend/04-observability-with-tracing.md` | 30 | нужны крейты tracing и tracing-subscriber |
| `16-SPECIALIZATIONS/backend/04-observability-with-tracing.md` | 93 | нужны крейты tracing и tokio, а функция run_job находится в коде приложения |
| `16-SPECIALIZATIONS/backend/05-backend-deployment.en.md` | 74 | needs the tokio crate with the signal feature and tracing |
| `16-SPECIALIZATIONS/backend/05-backend-deployment.md` | 73 | нужны крейты tokio с feature signal и tracing |
| `16-SPECIALIZATIONS/data-and-ml/01-polars.en.md` | 36 | needs the polars crate with the lazy feature; the Polars Rust API changes between versions, so check names against the documentation for your version |
| `16-SPECIALIZATIONS/data-and-ml/01-polars.en.md` | 104 | needs the polars crate with the lazy, csv and parquet features and an input file; method names depend on the Polars version |
| `16-SPECIALIZATIONS/data-and-ml/01-polars.md` | 35 | нужен крейт polars с возможностью lazy; Rust API Polars меняется между версиями, сверяйте имена с документацией своей версии |
| `16-SPECIALIZATIONS/data-and-ml/01-polars.md` | 103 | нужен крейт polars с возможностями lazy, csv и parquet и входной файл; имена методов зависят от версии Polars |
| `16-SPECIALIZATIONS/data-and-ml/02-ndarray.en.md` | 79 | needs the ndarray crate; the example shows the API and is written for ndarray 0.16 |
| `16-SPECIALIZATIONS/data-and-ml/02-ndarray.md` | 78 | нужен крейт ndarray; пример показывает API и написан для ndarray 0.16 |
| `16-SPECIALIZATIONS/data-and-ml/03-ml-with-candle-and-burn.en.md` | 68 | needs the candle-core and candle-nn crates; the example is written for Candle 0.9 |
| `16-SPECIALIZATIONS/data-and-ml/03-ml-with-candle-and-burn.en.md` | 101 | needs the burn crate; the example shows a model description rather than a whole program |
| `16-SPECIALIZATIONS/data-and-ml/03-ml-with-candle-and-burn.md` | 67 | нужны крейты candle-core и candle-nn; пример написан для Candle 0.9 |
| `16-SPECIALIZATIONS/data-and-ml/03-ml-with-candle-and-burn.md` | 100 | нужен крейт burn; пример показывает описание модели, а не программу целиком |
| `16-SPECIALIZATIONS/embedded/01-no-std.en.md` | 37 | builds only for the thumbv7em-none-eabihf target with the cortex-m-rt and panic-halt crates and a memory.x file describing the memory of a specific chip |
| `16-SPECIALIZATIONS/embedded/01-no-std.en.md` | 149 | builds only for a target without std with the embedded-alloc crate; the code shows the setup rather than a whole program |
| `16-SPECIALIZATIONS/embedded/01-no-std.en.md` | 182 | a fragment of lib.rs with a crate-level attribute; the checker builds blocks as executable programs |
| `16-SPECIALIZATIONS/embedded/01-no-std.md` | 36 | собирается только для целевой платформы thumbv7em-none-eabihf с крейтами cortex-m-rt и panic-halt и файлом memory.x, описывающим память конкретного чипа |
| `16-SPECIALIZATIONS/embedded/01-no-std.md` | 148 | собирается только для целевой платформы без std с крейтом embedded-alloc; код показывает подключение, а не программу целиком |
| `16-SPECIALIZATIONS/embedded/01-no-std.md` | 181 | фрагмент lib.rs с атрибутом уровня крейта; проверка собирает блоки как исполняемые программы |
| `16-SPECIALIZATIONS/embedded/02-embedded-hal.en.md` | 114 | needs the embedded-hal 1.0 crate and a specific chip's HAL; creating the bus depends on the board and is shown as a comment |
| `16-SPECIALIZATIONS/embedded/02-embedded-hal.md` | 113 | нужны крейт embedded-hal 1.0 и HAL конкретного чипа; создание шины зависит от платы и показано комментарием |
| `16-SPECIALIZATIONS/embedded/03-rtic-and-embassy.en.md` | 31 | builds only for a Cortex-M target with the rtic 2, rtic-monotonics crates and a specific chip's HAL; creating the LED depends on the board |
| `16-SPECIALIZATIONS/embedded/03-rtic-and-embassy.en.md` | 86 | builds only for the RP2040 with the embassy-executor 0.7, embassy-rp, embassy-time, defmt and panic-probe crates; newer embassy-executor versions changed how tasks are spawned |
| `16-SPECIALIZATIONS/embedded/03-rtic-and-embassy.md` | 30 | собирается только для целевой платформы Cortex-M с крейтами rtic 2, rtic-monotonics и HAL конкретного чипа; создание светодиода зависит от платы |
| `16-SPECIALIZATIONS/embedded/03-rtic-and-embassy.md` | 85 | собирается только для RP2040 с крейтами embassy-executor 0.7, embassy-rp, embassy-time, defmt и panic-probe; в более новых версиях embassy-executor изменился способ запуска задач |
| `16-SPECIALIZATIONS/game-development/02-bevy-ecs.en.md` | 85 | needs the bevy crate and a graphical environment; the example is written for Bevy 0.16, and some names may change in later versions |
| `16-SPECIALIZATIONS/game-development/02-bevy-ecs.md` | 84 | нужен крейт bevy и графическое окружение; пример написан для Bevy 0.16, в следующих версиях часть имён может измениться |
| `16-SPECIALIZATIONS/game-development/03-rendering-with-wgpu.en.md` | 115 | needs the wgpu, winit and pollster crates plus a graphics card or software renderer; the code shows the key calls rather than a whole program, and is written for wgpu 27 |
| `16-SPECIALIZATIONS/game-development/03-rendering-with-wgpu.md` | 114 | нужны крейты wgpu, winit и pollster, а также видеокарта или программный рендерер; код показывает ключевые вызовы, а не программу целиком, и написан для wgpu 27 |
| `16-SPECIALIZATIONS/high-performance/01-parallel-patterns.en.md` | 151 | needs the rayon crate; the fragments show how the patterns map to Rayon methods |
| `16-SPECIALIZATIONS/high-performance/01-parallel-patterns.md` | 150 | нужен крейт rayon; фрагменты показывают соответствие шаблонов методам Rayon |
| `16-SPECIALIZATIONS/high-performance/02-gpu-computing.en.md` | 89 | needs the wgpu, bytemuck and pollster crates and a graphics card or software renderer; the example is written for wgpu 27 |
| `16-SPECIALIZATIONS/high-performance/02-gpu-computing.md` | 88 | нужны крейты wgpu, bytemuck и pollster и видеокарта или программный рендерер; пример написан для wgpu 27 |
| `16-SPECIALIZATIONS/networking-and-security/01-tcp-and-udp.en.md` | 122 | a fragment inside handle from the example above; shows socket configuration rather than a whole program |
| `16-SPECIALIZATIONS/networking-and-security/01-tcp-and-udp.md` | 121 | фрагмент внутри handle из примера выше; показывает настройку сокета, а не программу целиком |
| `16-SPECIALIZATIONS/networking-and-security/02-tls-with-rustls.en.md` | 35 | contacts an external server over the network; built and run with rustls 0.23.47 and webpki-roots 1.0.12, and the output is shown below |
| `16-SPECIALIZATIONS/networking-and-security/02-tls-with-rustls.en.md` | 90 | needs the tokio, tokio-rustls and rustls crates with the ring feature, plus cert.pem and key.pem files; types were checked with cargo check using tokio-rustls 0.26.6 and rustls 0.23.47 |
| `16-SPECIALIZATIONS/networking-and-security/02-tls-with-rustls.md` | 34 | обращается к внешнему серверу по сети; собран и запущен с rustls 0.23.47 и webpki-roots 1.0.12, вывод приведён ниже |
| `16-SPECIALIZATIONS/networking-and-security/02-tls-with-rustls.md` | 89 | нужны крейты tokio, tokio-rustls и rustls с возможностью ring, а также файлы cert.pem и key.pem; типы проверены cargo check с tokio-rustls 0.26.6 и rustls 0.23.47 |
| `16-SPECIALIZATIONS/networking-and-security/03-cryptography-crates.en.md` | 38 | needs the sha2 and hex crates; built and run with sha2 0.11.3 and hex 0.4.3, and the output is shown below |
| `16-SPECIALIZATIONS/networking-and-security/03-cryptography-crates.en.md` | 64 | needs the ring crate; built and run with ring 0.17.14 in the release profile, and the output is shown below |
| `16-SPECIALIZATIONS/networking-and-security/03-cryptography-crates.md` | 37 | нужны крейты sha2 и hex; собран и запущен с sha2 0.11.3 и hex 0.4.3, вывод приведён ниже |
| `16-SPECIALIZATIONS/networking-and-security/03-cryptography-crates.md` | 63 | нужен крейт ring; собран и запущен с ring 0.17.14 в профиле release, вывод приведён ниже |
| `16-SPECIALIZATIONS/systems/01-cli-with-clap.en.md` | 31 | needs the clap crate from dependencies, and the count and top functions live in the rest of the utility's code |
| `16-SPECIALIZATIONS/systems/01-cli-with-clap.md` | 30 | нужен крейт clap из зависимостей, а функции count и top находятся в остальном коде утилиты |
| `16-SPECIALIZATIONS/systems/03-os-interfaces.en.md` | 62 | needs the ctrlc and anyhow crates, and the processing functions live in the application code |
| `16-SPECIALIZATIONS/systems/03-os-interfaces.md` | 61 | нужны крейты ctrlc и anyhow, а функции обработки находятся в коде приложения |
| `16-SPECIALIZATIONS/webassembly/02-wasm-bindgen.en.md` | 40 | needs the wasm-bindgen crate; the code was checked with cargo check using wasm-bindgen 0.2.130 on x86_64, and the functions only work in a Wasm environment |
| `16-SPECIALIZATIONS/webassembly/02-wasm-bindgen.en.md` | 141 | needs the wasm-bindgen and console_error_panic_hook crates and a Wasm environment |
| `16-SPECIALIZATIONS/webassembly/02-wasm-bindgen.md` | 39 | нужен крейт wasm-bindgen; код проверен командой cargo check с wasm-bindgen 0.2.130 на x86_64, функции работают только в среде Wasm |
| `16-SPECIALIZATIONS/webassembly/02-wasm-bindgen.md` | 140 | нужны крейты wasm-bindgen и console_error_panic_hook и среда Wasm |
| `16-SPECIALIZATIONS/webassembly/03-wasi.en.md` | 96 | needs the wit-bindgen crate and the wit/words.wit file; builds for the wasm32-wasip2 target |
| `16-SPECIALIZATIONS/webassembly/03-wasi.en.md` | 118 | needs the wasmtime crate and a counter.wasm file built from the example above for wasm32-wasip2 |
| `16-SPECIALIZATIONS/webassembly/03-wasi.md` | 95 | нужен крейт wit-bindgen и файл wit/words.wit; собирается для цели wasm32-wasip2 |
| `16-SPECIALIZATIONS/webassembly/03-wasi.md` | 117 | нужен крейт wasmtime и файл counter.wasm, собранный из примера выше для wasm32-wasip2 |
| `editorial/RULES.md` | 91 | нужен крейт tokio |
