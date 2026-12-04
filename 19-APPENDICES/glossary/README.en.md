---
id: 19-appendices/glossary
type: guide
title: Glossary
status: draft
---

<!-- Файл создан командой `python tools/editorial/cli.py report`. Не редактируйте вручную. -->

# Glossary

Terms in alphabetical order, with the Russian translation used in this documentation.

- **allocation** (выделение памяти) — Requesting a block of memory from an allocator, usually on the heap.
- **borrow checker** (анализатор заимствований) — The part of the compiler that checks that references do not outlive their data and that a mutable reference never coexists with other references to the same data. [Lesson](../../04-OWNERSHIP-SYSTEM/04-references-and-borrowing.en.md).
- **borrowing** (заимствование) — Accessing a value through a reference without taking ownership of it. [Lesson](../../04-OWNERSHIP-SYSTEM/04-references-and-borrowing.en.md).
- **closure** (замыкание) — An anonymous function that can capture variables from its environment: |x| x + offset.
- **crate** (крейт) — The unit of compilation in Rust: a binary or a library.
- **edition** (редакция) — A set of opt-in changes to syntax and behavior (2015, 2018, 2021, 2024). Crates of different editions interoperate.
- **enum** (перечисление) — A type whose value is one of several variants; variants can carry data.
- **expression** (выражение) — A construct that evaluates to a value. In Rust, blocks, if, match and loop are expressions.
- **garbage collector** (сборщик мусора) — A runtime mechanism that periodically finds and frees unreachable memory. Rust does not have one.
- **generic** (обобщённый тип) — A type or function with a type parameter (Vec<T>, fn max<T>): written once, used with many types.
- **heap** (куча) — The memory region for data whose size or lifetime is unknown at compile time; allocation goes through an allocator.
- **interior mutability** (внутренняя изменяемость) — Changing data through a shared &T reference with checks at run time or atomic operations: Cell, RefCell, Mutex.
- **iterator** (итератор) — A value implementing the Iterator trait: yields items one by one through next.
- **lifetime** (время жизни) — The region of code in which a reference must stay valid. Written as 'a in signatures.
- **monomorphization** (мономорфизация) — The compiler generating a separate copy of a generic function for each set of concrete types.
- **move** (перемещение) — Transfer of ownership of a value to another variable or function; after a move the original variable can no longer be used.
- **mutability** (изменяемость) — The ability to change a value. Variables are immutable by default; mutability is declared with mut.
- **mutable reference** (изменяемая ссылка) — A &mut T reference: allows changing the data; while it is alive, no other reference to that data may exist. [Lesson](../../04-OWNERSHIP-SYSTEM/04-references-and-borrowing.en.md).
- **owner** (владелец) — The variable responsible for a value; it drops the value when it goes out of scope. [Lesson](../../04-OWNERSHIP-SYSTEM/02-ownership-rules.en.md).
- **ownership** (владение) — The set of rules under which every value has exactly one owning variable; when the owner goes out of scope, the value is dropped. [Lesson](../../04-OWNERSHIP-SYSTEM/02-ownership-rules.en.md).
- **panic** (паника) — Aborting the current thread on an unrecoverable error: by default the stack unwinds and destructors run.
- **pattern** (образец) — A description of a value's shape in match, let and function parameters: literals, ranges, structs, tuples, _ and more.
- **pattern matching** (сопоставление с образцом) — Checking a value against patterns in match, if let and let else while destructuring it.
- **raw pointer** (сырой указатель) — A *const T or *mut T pointer without compiler guarantees; it can only be dereferenced inside unsafe.
- **reference** (ссылка) — A value of type &T or &mut T that points to data without owning it. The compiler guarantees that a reference always points to valid data. [Lesson](../../04-OWNERSHIP-SYSTEM/04-references-and-borrowing.en.md).
- **scope** (область видимости) — The part of code in which a name is valid. In Rust this is usually a block in curly braces. [Lesson](../../04-OWNERSHIP-SYSTEM/02-ownership-rules.en.md).
- **shadowing** (затенение) — Declaring a new variable with the same name using let; the old one is no longer reachable by that name.
- **slice** (срез) — A reference to a contiguous part of a sequence: &[T] or &str. Stores a pointer and a length.
- **smart pointer** (умный указатель) — A type that acts like a pointer and also manages a resource: Box, Rc, Arc and others.
- **stack** (стек) — The memory region for fixed-size local variables; allocating and freeing is a move of the stack pointer.
- **statement** (инструкция) — An action that does not produce a value: a let declaration or an expression followed by a semicolon.
- **thread** (поток) — An independent sequence of execution inside a process; OS threads are created with std::thread::spawn.
- **toolchain** (набор инструментов) — A compiler version together with Cargo, the standard library and components (stable, beta, nightly or a specific number).
- **trait** (трейт) — A set of methods a type can implement. Traits describe shared behavior and constrain generic parameters.
- **trait object** (трейт-объект) — A value of type dyn Trait behind a pointer (&dyn Trait, Box<dyn Trait>): the concrete type is erased and methods are called through a vtable.
- **tuple** (кортеж) — A value made of a fixed number of elements of possibly different types: (i32, f64, char).
- **undefined behavior** (неопределённое поведение) — A violation of the language rules after which the compiler gives no guarantees about the program. It cannot happen in safe Rust.
- **unsafe code** (небезопасный код) — Code inside unsafe where the programmer guarantees what the compiler cannot check: dereferencing raw pointers, calling unsafe functions and so on.
- **zero-cost abstraction** (абстракция с нулевой стоимостью) — An abstraction that costs no more at run time than equivalent hand-written code.
