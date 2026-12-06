---
id: trait-objects
type: lesson
title: "Trait objects and dyn"
level: intermediate
status: review
prerequisites: [traits, smart-pointers-box]
edition: 2024
source_hash: "f8d1290f0486"
---

# Trait objects and dyn

A generic function works with one type per call. But a `Vec<T>` can't hold a mix of `Circle` and `Rect`, and a function can't return one of two implementations depending on a condition. That's what trait objects are for: a `Box<dyn Shape>` or `&dyn Shape` holds a value of any type that implements `Shape` and calls its methods through a virtual function table.

## What you will learn

- Store values of different types in one collection with `Box<dyn Trait>`.
- Understand what's inside a trait object and what a call costs.
- Know which traits can be used as `dyn` (dyn compatibility).
- Choose between generic parameters and trait objects.

## A heterogeneous collection

```rust
trait Shape {
    fn area(&self) -> f64;
    fn name(&self) -> &'static str;
}

struct Circle(f64);
struct Square(f64);

impl Shape for Circle {
    fn area(&self) -> f64 {
        3.14159 * self.0 * self.0
    }
    fn name(&self) -> &'static str {
        "круг"
    }
}

impl Shape for Square {
    fn area(&self) -> f64 {
        self.0 * self.0
    }
    fn name(&self) -> &'static str {
        "квадрат"
    }
}

fn parse(kind: &str, size: f64) -> Option<Box<dyn Shape>> {
    match kind {
        "circle" => Some(Box::new(Circle(size))),
        "square" => Some(Box::new(Square(size))),
        _ => None,
    }
}

let shapes: Vec<Box<dyn Shape>> = [("circle", 1.0), ("square", 2.0), ("hex", 1.0)]
    .iter()
    .filter_map(|(k, s)| parse(k, *s))
    .collect();

for s in &shapes {
    println!("{}: {:.2}", s.name(), s.area());
}
let total: f64 = shapes.iter().map(|s| s.area()).sum();
println!("всего {total:.2}");
```

```output
круг: 3.14
квадрат: 4.00
всего 7.14
```

`parse` returns different types depending on the string, and that's possible only because the return type is erased to `dyn Shape`. With `impl Shape` such a function won't compile (E0308).

## How it works

`dyn Shape` is a type of unknown size: underneath there can be an 8-byte `Circle` or a kilobyte-sized struct. So it always lives behind a pointer: `&dyn Shape`, `Box<dyn Shape>`, `Rc<dyn Shape>`. Such a pointer is "fat": it stores the data address and the address of the concrete type's method table (vtable).

```rust
trait Shape {
    fn area(&self) -> f64;
}
struct Circle(f64);
impl Shape for Circle {
    fn area(&self) -> f64 {
        self.0
    }
}

println!("{}", size_of::<&Circle>());
println!("{}", size_of::<&dyn Shape>());
println!("{}", size_of::<Box<dyn Shape>>());
```

```output
8
16
16
```

The output was obtained on a 64-bit platform. A method call through `dyn` means reading an address from the table and an indirect jump. The compiler can't inline such a call at the call site, so in hot loops the generic version is usually faster. Measure the difference on your own code; details are in the lesson [Monomorphization and dynamic dispatch](../09-MEMORY-AND-INTERNALS/03-monomorphization-and-dispatch.en.md).

## Dyn compatibility

Not every trait can become `dyn`. A trait is compatible if any of its methods can be called without knowing the concrete type. The main obstacles:

- a method returns `Self` or takes `Self` by value (`fn clone(&self) -> Self`);
- a method has its own generic parameters (`fn visit<V: Visitor>(&self, v: V)`);
- the trait requires `Sized`.

```rust,compile_fail,E0038
trait Duplicate {
    fn duplicate(&self) -> Self;
}

fn store(_items: Vec<Box<dyn Duplicate>>) {}
```

A method that breaks compatibility can be excluded from the table with a `where Self: Sized` condition. Then the trait becomes compatible, and the method is available only on concrete types, not through `dyn`.

## Generics or dyn

| | Generic parameter `T: Trait` | `dyn Trait` |
|---|---|---|
| Types in one collection | One | Any |
| Method call | Direct, can be inlined | Through the table |
| Binary size | A copy of the code per type | One copy |
| Choosing the implementation | At compile time | At run time |

Start with generics. Switch to `dyn` when the set of types is determined at run time (plugins, configuration, heterogeneous collections) or when the code copies noticeably bloat the binary.

## Common mistakes

Writing `Vec<impl Shape>` and expecting different types inside. `impl Trait` is one concrete type, just without a name.

Forgetting that `Box<dyn Trait>` means `Box<dyn Trait + 'static>` by default. If the implementation holds references, you need an explicit lifetime: `Box<dyn Trait + 'a>`.

Trying to clone a `Box<dyn Trait>`. `Clone` isn't dyn-compatible, so you need your own `fn box_clone(&self) -> Box<dyn Trait>` method in the trait.

## Exercises

1. Add a third shape and a function that returns the shape with the largest area from a `&[Box<dyn Shape>]`.
2. Make the `Duplicate` trait dyn-compatible while keeping the `duplicate` method via `where Self: Sized`.
3. Rewrite `parse` to return `Result<Box<dyn Shape>, String>` with a message about the unknown kind.

## Sources

- [The Rust Programming Language, 18.2. Using Trait Objects to Abstract over Shared Behavior](https://doc.rust-lang.org/book/ch18-02-trait-objects.html)
- [The Rust Reference: Trait objects](https://doc.rust-lang.org/reference/types/trait-object.html)
- [The Rust Reference: Dyn compatibility](https://doc.rust-lang.org/reference/items/traits.html#dyn-compatibility)
- [Error code E0038](https://doc.rust-lang.org/error_codes/E0038.html)
