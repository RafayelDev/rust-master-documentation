---
id: 19-appendices/glossary
type: guide
title: Glossary
status: draft
---

<!-- Файл создан командой `python tools/editorial/cli.py report`. Не редактируйте вручную. -->

# Glossary

Terms in alphabetical order, with the Russian translation used in this documentation.

- **allocation** (выделение памяти) — Requesting a block of memory from an allocator, usually on the heap. [Lesson](../../04-OWNERSHIP-SYSTEM/01-stack-and-heap.en.md).
- **borrow checker** (анализатор заимствований) — The part of the compiler that checks that references do not outlive their data and that a mutable reference never coexists with other references to the same data. [Lesson](../../04-OWNERSHIP-SYSTEM/04-references-and-borrowing.en.md).
- **borrowing** (заимствование) — Accessing a value through a reference without taking ownership of it. [Lesson](../../04-OWNERSHIP-SYSTEM/04-references-and-borrowing.en.md).
- **closure** (замыкание) — An anonymous function that can capture variables from its environment: |x| x + offset. [Lesson](../../05-DATA-STRUCTURES/11-closures.en.md).
- **crate** (крейт) — The unit of compilation in Rust: a binary or a library. [Lesson](../../12-CARGO-AND-ECOSYSTEM/01-packages-and-crates.en.md).
- **edition** (редакция) — A set of opt-in changes to syntax and behavior (2015, 2018, 2021, 2024). Crates of different editions interoperate. [Lesson](../../01-INTRODUCTION/03-how-rust-is-developed.en.md).
- **enum** (перечисление) — A type whose value is one of several variants; variants can carry data. [Lesson](../../05-DATA-STRUCTURES/03-enums.en.md).
- **expression** (выражение) — A construct that evaluates to a value. In Rust, blocks, if, match and loop are expressions. [Lesson](../../03-RUST-FUNDAMENTALS/05-expressions-and-statements.en.md).
- **garbage collector** (сборщик мусора) — A runtime mechanism that periodically finds and frees unreachable memory. Rust does not have one. [Lesson](../../04-OWNERSHIP-SYSTEM/01-stack-and-heap.en.md).
- **generic** (обобщённый тип) — A type or function with a type parameter (Vec<T>, fn max<T>): written once, used with many types. [Lesson](../../07-GENERICS-AND-TRAITS/01-generics.en.md).
- **heap** (куча) — The memory region for data whose size or lifetime is unknown at compile time; allocation goes through an allocator. [Lesson](../../04-OWNERSHIP-SYSTEM/01-stack-and-heap.en.md).
- **interior mutability** (внутренняя изменяемость) — Changing data through a shared &T reference with checks at run time or atomic operations: Cell, RefCell, Mutex. [Lesson](../../08-ADVANCED-FEATURES/03-interior-mutability.en.md).
- **iterator** (итератор) — A value implementing the Iterator trait: yields items one by one through next. [Lesson](../../05-DATA-STRUCTURES/10-iterators.en.md).
- **lifetime** (время жизни) — The region of code in which a reference must stay valid. Written as 'a in signatures. [Lesson](../../04-OWNERSHIP-SYSTEM/06-lifetimes-basics.en.md).
- **monomorphization** (мономорфизация) — The compiler generating a separate copy of a generic function for each set of concrete types. [Lesson](../../09-MEMORY-AND-INTERNALS/03-monomorphization-and-dispatch.en.md).
- **move** (перемещение) — Transfer of ownership of a value to another variable or function; after a move the original variable can no longer be used. [Lesson](../../04-OWNERSHIP-SYSTEM/03-move-copy-clone.en.md).
- **mutability** (изменяемость) — The ability to change a value. Variables are immutable by default; mutability is declared with mut. [Lesson](../../03-RUST-FUNDAMENTALS/01-variables-and-mutability.en.md).
- **mutable reference** (изменяемая ссылка) — A &mut T reference: allows changing the data; while it is alive, no other reference to that data may exist. [Lesson](../../04-OWNERSHIP-SYSTEM/04-references-and-borrowing.en.md).
- **owner** (владелец) — The variable responsible for a value; it drops the value when it goes out of scope. [Lesson](../../04-OWNERSHIP-SYSTEM/02-ownership-rules.en.md).
- **ownership** (владение) — The set of rules under which every value has exactly one owning variable; when the owner goes out of scope, the value is dropped. [Lesson](../../04-OWNERSHIP-SYSTEM/02-ownership-rules.en.md).
- **panic** (паника) — Aborting the current thread on an unrecoverable error: by default the stack unwinds and destructors run. [Lesson](../../06-ERROR-HANDLING/01-panic.en.md).
- **pattern** (образец) — A description of a value's shape in match, let and function parameters: literals, ranges, structs, tuples, _ and more. [Lesson](../../05-DATA-STRUCTURES/05-pattern-matching.en.md).
- **pattern matching** (сопоставление с образцом) — Checking a value against patterns in match, if let and let else while destructuring it. [Lesson](../../05-DATA-STRUCTURES/05-pattern-matching.en.md).
- **raw pointer** (сырой указатель) — A *const T or *mut T pointer without compiler guarantees; it can only be dereferenced inside unsafe. [Lesson](../../11-UNSAFE-AND-FFI/02-raw-pointers.en.md).
- **reference** (ссылка) — A value of type &T or &mut T that points to data without owning it. The compiler guarantees that a reference always points to valid data. [Lesson](../../04-OWNERSHIP-SYSTEM/04-references-and-borrowing.en.md).
- **scope** (область видимости) — The part of code in which a name is valid. In Rust this is usually a block in curly braces. [Lesson](../../04-OWNERSHIP-SYSTEM/02-ownership-rules.en.md).
- **shadowing** (затенение) — Declaring a new variable with the same name using let; the old one is no longer reachable by that name. [Lesson](../../03-RUST-FUNDAMENTALS/01-variables-and-mutability.en.md).
- **slice** (срез) — A reference to a contiguous part of a sequence: &[T] or &str. Stores a pointer and a length. [Lesson](../../04-OWNERSHIP-SYSTEM/05-slices.en.md).
- **smart pointer** (умный указатель) — A type that acts like a pointer and also manages a resource: Box, Rc, Arc and others. [Lesson](../../08-ADVANCED-FEATURES/01-smart-pointers-box.en.md).
- **stack** (стек) — The memory region for fixed-size local variables; allocating and freeing is a move of the stack pointer. [Lesson](../../04-OWNERSHIP-SYSTEM/01-stack-and-heap.en.md).
- **statement** (инструкция) — An action that does not produce a value: a let declaration or an expression followed by a semicolon. [Lesson](../../03-RUST-FUNDAMENTALS/05-expressions-and-statements.en.md).
- **thread** (поток) — An independent sequence of execution inside a process; OS threads are created with std::thread::spawn. [Lesson](../../10-CONCURRENCY-AND-ASYNC/01-threads.en.md).
- **toolchain** (набор инструментов) — A compiler version together with Cargo, the standard library and components (stable, beta, nightly or a specific number). [Lesson](../../02-DEVELOPMENT-ENVIRONMENT/04-toolchains-and-components.en.md).
- **trait** (трейт) — A set of methods a type can implement. Traits describe shared behavior and constrain generic parameters. [Lesson](../../07-GENERICS-AND-TRAITS/02-traits.en.md).
- **trait object** (трейт-объект) — A value of type dyn Trait behind a pointer (&dyn Trait, Box<dyn Trait>): the concrete type is erased and methods are called through a vtable. [Lesson](../../07-GENERICS-AND-TRAITS/07-trait-objects.en.md).
- **tuple** (кортеж) — A value made of a fixed number of elements of possibly different types: (i32, f64, char). [Lesson](../../03-RUST-FUNDAMENTALS/03-compound-types.en.md).
- **undefined behavior** (неопределённое поведение) — A violation of the language rules after which the compiler gives no guarantees about the program. It cannot happen in safe Rust. [Lesson](../../11-UNSAFE-AND-FFI/04-undefined-behavior-and-miri.en.md).
- **unsafe code** (небезопасный код) — Code inside unsafe where the programmer guarantees what the compiler cannot check: dereferencing raw pointers, calling unsafe functions and so on. [Lesson](../../11-UNSAFE-AND-FFI/01-unsafe-superpowers.en.md).
- **zero-cost abstraction** (абстракция с нулевой стоимостью) — An abstraction that costs no more at run time than equivalent hand-written code. [Lesson](../../09-MEMORY-AND-INTERNALS/02-zero-cost-abstractions.en.md).
