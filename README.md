# Rust Master Documentation

Двуязычная (русский и английский) документация для изучения Rust: от установки компилятора до небезопасного кода, асинхронности и специализаций вроде встраиваемых систем и WebAssembly. Каждая глава отвечает на два вопроса: как это работает и зачем это нужно в вашей задаче.

<!-- editorial: disable-next-line LNK003 — ссылка-переключатель языка -->
English version: [README.en.md](README.en.md).

## С чего начать

Если вы только решаете, нужен ли вам Rust, начните с главы [01. Введение](01-INTRODUCTION/README.md). Если язык уже выбран, откройте [маршруты обучения](00-FOUNDATION/roadmap/README.md): там собраны последовательности глав под разные цели, например ускорить существующую программу на Python, написать сервер или прошивку микроконтроллера.

Как устроены уроки и как ими пользоваться, описано в [00-FOUNDATION/introduction](00-FOUNDATION/introduction/README.md).

## Главы

Таблица строится из учебного плана. «Написано» — число уроков, у которых уже есть файл (в любом статусе); статус каждого урока виден в оглавлении главы и в [матрице покрытия](quality/coverage-matrix.md).

<!-- editorial:begin chapters -->
| Глава | В плане | Написано |
|---|---|---|
| [00. Основа](00-FOUNDATION/README.md) | 0 | 0 |
| [01. Введение](01-INTRODUCTION/README.md) | 4 | 1 |
| [02. Среда разработки](02-DEVELOPMENT-ENVIRONMENT/README.md) | 7 | 0 |
| [03. Основы языка](03-RUST-FUNDAMENTALS/README.md) | 9 | 0 |
| [04. Система владения](04-OWNERSHIP-SYSTEM/README.md) | 10 | 2 |
| [05. Данные и коллекции](05-DATA-STRUCTURES/README.md) | 12 | 0 |
| [06. Обработка ошибок](06-ERROR-HANDLING/README.md) | 6 | 0 |
| [07. Обобщённые типы и трейты](07-GENERICS-AND-TRAITS/README.md) | 12 | 0 |
| [08. Продвинутые возможности](08-ADVANCED-FEATURES/README.md) | 10 | 0 |
| [09. Память и внутреннее устройство](09-MEMORY-AND-INTERNALS/README.md) | 7 | 0 |
| [10. Многопоточность и асинхронность](10-CONCURRENCY-AND-ASYNC/README.md) | 11 | 0 |
| [11. Небезопасный код и FFI](11-UNSAFE-AND-FFI/README.md) | 8 | 0 |
| [12. Cargo и экосистема](12-CARGO-AND-ECOSYSTEM/README.md) | 10 | 0 |
| [13. Тестирование и качество](13-TESTING-AND-QUALITY/README.md) | 9 | 0 |
| [14. Производительность](14-PERFORMANCE/README.md) | 8 | 0 |
| [15. Архитектура программ](15-SOFTWARE-ARCHITECTURE/README.md) | 7 | 0 |
| [16. Специализации](16-SPECIALIZATIONS/README.md) | 27 | 0 |
| [17. Справочник](17-REFERENCE/README.md) | 9 | 0 |
| [18. Практика](18-PRACTICE/README.md) | 16 | 2 |
| [19. Приложения](19-APPENDICES/README.md) | 7 | 0 |
<!-- editorial:end chapters -->

## Как устроен проект

| Папка | Содержимое |
|---|---|
| `00-FOUNDATION` … `19-APPENDICES` | Уроки, справочник, практика и приложения |
| `templates/` | Шаблоны урока, главы, проекта и упражнений |
| `editorial/` | [Редакторский стандарт](editorial/STYLE-GUIDE.md), правила, словарь терминов, учебный план |
| `tools/editorial/` | Инструмент проверки и генерации отчётов |
| `quality/` | Отчёты: покрытие, прогресс, аудит кода, терминология |
| `sources/` | [Официальные источники](sources/official-sources.md), на которые опираются уроки |

Каждый пример кода на Rust компилируется при проверке, а показанный вывод программ сравнивается с настоящим. Порядок работы для авторов — в [CONTRIBUTING.md](CONTRIBUTING.md).
