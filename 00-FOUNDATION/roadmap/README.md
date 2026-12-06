---
id: 00-foundation/roadmap
type: guide
title: "Маршруты обучения"
status: review
---

# Маршруты обучения

Маршрут — это список глав и уроков, собранный под одну цель. Все маршруты начинаются с общей части: без владения, заимствования и обработки ошибок читать про асинхронность или встраиваемые системы бессмысленно, компилятор просто не даст написать код. После общей части каждый маршрут берёт из остальной документации только то, что нужно для его цели.

Списки ниже строятся из учебного плана (`editorial/data/curriculum.toml`). Пункт без ссылки помечен «в плане»: урок запланирован, но ещё не написан.

## Как выбрать маршрут

Если у вас уже есть программа на Python, JavaScript или Java и она упирается в скорость, идите по маршруту «Ускорить существующую программу». Он не требует переписывать всё: вы найдёте узкое место профилировщиком, перенесёте его в Rust и подключите обратно.

Если вы пишете сервисы, выбирайте серверную разработку. Утилиты командной строки, системные программы, хранилища данных — маршрут «Системные утилиты и CLI». Для микроконтроллеров есть отдельный маршрут: там другая стандартная библиотека, нет кучи по умолчанию и свои инструменты.

Маршруты пересекаются. Урок про измерение производительности встречается в трёх из них, и это не повтор: каждому маршруту он нужен в своём месте. Пройденный урок можно пропустить.

## Общая часть

Обязательная база для любого маршрута. Займёт больше времени, чем любая специализация, и это нормально: главы 03–07 — и есть сам язык.

<!-- editorial:begin track:core -->
1. [Введение](../../01-INTRODUCTION/README.md)
2. [Среда разработки](../../02-DEVELOPMENT-ENVIRONMENT/README.md)
3. [Основы языка](../../03-RUST-FUNDAMENTALS/README.md)
4. [Система владения](../../04-OWNERSHIP-SYSTEM/README.md)
5. [Данные и коллекции](../../05-DATA-STRUCTURES/README.md)
6. [Обработка ошибок](../../06-ERROR-HANDLING/README.md)
7. [Обобщённые типы и трейты](../../07-GENERICS-AND-TRAITS/README.md)
8. [Упражнения: основы языка](../../18-PRACTICE/exercises/01-exercises-fundamentals.md)
9. [Упражнения: владение и заимствование](../../18-PRACTICE/exercises/02-exercises-ownership.md)
10. [Проект: поиск по файлам](../../18-PRACTICE/projects/01-project-text-search.md)
<!-- editorial:end track:core -->

## Ускорить существующую программу

Цель: переписать медленную часть программы на Python, JavaScript или Java на Rust и встроить её обратно. Сначала измерение, потом переписывание: без профилировщика легко потратить неделю на код, который занимал два процента времени.

<!-- editorial:begin track:speed -->
1. [Сначала измерить: профилирование](../../14-PERFORMANCE/01-measure-first.md)
2. [Переписать горячий участок на Rust: методика](../../14-PERFORMANCE/07-rewriting-hot-paths.md)
3. [Абстракции с нулевой стоимостью на практике](../../09-MEMORY-AND-INTERNALS/02-zero-cost-abstractions.md)
4. [Размещение данных: размер, выравнивание, repr](../../09-MEMORY-AND-INTERNALS/01-memory-layout.md)
5. [Меньше выделений памяти](../../14-PERFORMANCE/02-fewer-allocations.md)
6. [Итераторы, циклы и автовекторизация](../../14-PERFORMANCE/04-iterators-and-vectorization.md)
7. [Параллельная обработка данных с Rayon](../../10-CONCURRENCY-AND-ASYNC/07-rayon.md)
8. [Rust в Python (PyO3), Node.js и других языках](../../11-UNSAFE-AND-FFI/08-rust-from-other-languages.md)
9. [LTO, codegen-units и PGO](../../14-PERFORMANCE/06-release-optimizations.md)
10. [Бенчмарки с criterion](../../13-TESTING-AND-QUALITY/06-benchmarks.md)
11. [Проект: ускорить модуль Python с PyO3](../../18-PRACTICE/projects/06-project-python-extension.md)
12. [Постепенный перенос кодовой базы на Rust](../../15-SOFTWARE-ARCHITECTURE/07-incremental-migration.md)
<!-- editorial:end track:speed -->

## Серверная разработка

Цель: писать и сопровождать HTTP-сервисы. Маршрут проходит через потоки и асинхронность к конкретному стеку (Tokio, axum, sqlx) и заканчивается архитектурой.

<!-- editorial:begin track:backend -->
1. [Cargo и экосистема](../../12-CARGO-AND-ECOSYSTEM/README.md)
2. [Тестирование и качество](../../13-TESTING-AND-QUALITY/README.md)
3. [Потоки](../../10-CONCURRENCY-AND-ASYNC/01-threads.md)
4. [Mutex, RwLock и Arc](../../10-CONCURRENCY-AND-ASYNC/04-shared-state.md)
5. [Send и Sync](../../10-CONCURRENCY-AND-ASYNC/05-send-and-sync.md)
6. [Основы async/await](../../10-CONCURRENCY-AND-ASYNC/08-async-basics.md)
7. [Tokio на практике](../../10-CONCURRENCY-AND-ASYNC/10-tokio.md)
8. [Отмена, тайм-ауты, select и обратное давление](../../10-CONCURRENCY-AND-ASYNC/11-async-patterns.md)
9. [Серверная разработка](../../16-SPECIALIZATIONS/backend/README.md)
10. [Проект: асинхронный чат на Tokio](../../18-PRACTICE/projects/05-project-async-chat.md)
11. [Архитектура программ](../../15-SOFTWARE-ARCHITECTURE/README.md)
<!-- editorial:end track:backend -->

## Системные утилиты и CLI

Цель: быстрые и надёжные утилиты командной строки и системные программы. Здесь пригодится понимание того, как Rust раскладывает данные в памяти, и умение вызывать функции операционной системы через FFI.

<!-- editorial:begin track:systems -->
1. [Cargo и экосистема](../../12-CARGO-AND-ECOSYSTEM/README.md)
2. [Тестирование и качество](../../13-TESTING-AND-QUALITY/README.md)
3. [Системное программирование и CLI](../../16-SPECIALIZATIONS/systems/README.md)
4. [Память и внутреннее устройство](../../09-MEMORY-AND-INTERNALS/README.md)
5. [Небезопасный код и FFI](../../11-UNSAFE-AND-FFI/README.md)
6. [Проект: хранилище ключ-значение](../../18-PRACTICE/projects/03-project-key-value-store.md)
<!-- editorial:end track:systems -->

## Разработка игр

Цель: игры и интерактивная графика. Главная тема маршрута — организация данных: игровой цикл обрабатывает тысячи объектов за кадр, и то, как они лежат в памяти, заметно влияет на частоту кадров.

<!-- editorial:begin track:gamedev -->
1. [Продвинутые возможности](../../08-ADVANCED-FEATURES/README.md)
2. [Данные и кэш процессора](../../14-PERFORMANCE/03-data-oriented-design.md)
3. [Сначала измерить: профилирование](../../14-PERFORMANCE/01-measure-first.md)
4. [Разработка игр](../../16-SPECIALIZATIONS/game-development/README.md)
5. [Проект: «Жизнь» Конвея в браузере на Wasm](../../18-PRACTICE/projects/07-project-wasm-life.md)
<!-- editorial:end track:gamedev -->

## Встраиваемые системы

Цель: программировать микроконтроллеры без операционной системы. Понадобятся главы про память и небезопасный код: работа с регистрами устройства идёт через сырые указатели.

<!-- editorial:begin track:embedded -->
1. [Память и внутреннее устройство](../../09-MEMORY-AND-INTERNALS/README.md)
2. [Небезопасный код и FFI](../../11-UNSAFE-AND-FFI/README.md)
3. [Кросс-компиляция](../../12-CARGO-AND-ECOSYSTEM/10-cross-compilation.md)
4. [Встраиваемые системы](../../16-SPECIALIZATIONS/embedded/README.md)
5. [Проект: светодиод на микроконтроллере](../../18-PRACTICE/projects/08-project-embedded-blink.md)
<!-- editorial:end track:embedded -->

## WebAssembly

Цель: запускать код на Rust в браузере и в средах WASI. Короткий маршрут, но с одной особенностью: размер итогового файла здесь важен, поэтому в него входит урок про размер бинарника.

<!-- editorial:begin track:wasm -->
1. [Cargo и экосистема](../../12-CARGO-AND-ECOSYSTEM/README.md)
2. [WebAssembly](../../16-SPECIALIZATIONS/webassembly/README.md)
3. [Размер исполняемого файла](../../14-PERFORMANCE/08-binary-size.md)
4. [Проект: «Жизнь» Конвея в браузере на Wasm](../../18-PRACTICE/projects/07-project-wasm-life.md)
<!-- editorial:end track:wasm -->

## Данные и машинное обучение

Цель: обрабатывать большие объёмы данных и встраивать Rust в конвейеры на Python. Маршрут во многом совпадает с ускорением программ, но добавляет параллельную обработку и библиотеки для таблиц и массивов.

<!-- editorial:begin track:data -->
1. [Параллельная обработка данных с Rayon](../../10-CONCURRENCY-AND-ASYNC/07-rayon.md)
2. [Сначала измерить: профилирование](../../14-PERFORMANCE/01-measure-first.md)
3. [Данные и кэш процессора](../../14-PERFORMANCE/03-data-oriented-design.md)
4. [Rust в Python (PyO3), Node.js и других языках](../../11-UNSAFE-AND-FFI/08-rust-from-other-languages.md)
5. [Данные и машинное обучение](../../16-SPECIALIZATIONS/data-and-ml/README.md)
6. [Высокопроизводительные вычисления](../../16-SPECIALIZATIONS/high-performance/README.md)
7. [Проект: ускорить модуль Python с PyO3](../../18-PRACTICE/projects/06-project-python-extension.md)
<!-- editorial:end track:data -->

## Сети и безопасность

Цель: сетевые сервисы и программы, где важна защищённость. Кроме асинхронности и FFI, маршрут включает фаззинг и тестирование свойств: так находят входные данные, которые ломают разбор протокола.

<!-- editorial:begin track:security -->
1. [Многопоточность и асинхронность](../../10-CONCURRENCY-AND-ASYNC/README.md)
2. [Небезопасный код и FFI](../../11-UNSAFE-AND-FFI/README.md)
3. [Фаззинг](../../13-TESTING-AND-QUALITY/05-fuzzing.md)
4. [Тестирование свойств с proptest](../../13-TESTING-AND-QUALITY/04-property-testing.md)
5. [Сети и безопасность](../../16-SPECIALIZATIONS/networking-and-security/README.md)
6. [Проект: многопоточный HTTP-сервер](../../18-PRACTICE/projects/04-project-http-server.md)
<!-- editorial:end track:security -->
