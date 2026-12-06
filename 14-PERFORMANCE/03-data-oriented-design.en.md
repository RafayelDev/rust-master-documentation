---
id: data-oriented-design
type: lesson
title: "Data and the CPU cache"
level: advanced
status: review
prerequisites: [memory-layout, fewer-allocations]
edition: 2024
source_hash: "507072f48926"
---

# Data and the CPU cache

The CPU reads memory not in bytes but in cache lines of 64 bytes on most modern x86 and ARM chips. Accessing data already in the L1 cache takes a few cycles, while a miss all the way to main memory costs on the order of a hundred nanoseconds, enough time for hundreds of instructions. So the same logic runs several times faster if the data is laid out the way the code reads it. The approach of choosing data layout based on how the data is processed is called data-oriented design.

## What you will learn

- Understand why data density and sequential access matter.
- Move from an array of structs to a struct of arrays.
- Split hot and cold fields.
- Choose collections with memory layout in mind.

## Array of structs and struct of arrays

```rust
#[derive(Clone, Copy)]
struct Particle {
    pos: [f32; 3],
    vel: [f32; 3],
    mass: f32,
    alive: bool,
}

// Struct of arrays: each field in its own contiguous vector.
struct Particles {
    pos_y: Vec<f32>,
    vel_y: Vec<f32>,
}

impl Particles {
    fn apply_gravity(&mut self, dt: f32) {
        for (y, vy) in self.pos_y.iter_mut().zip(&mut self.vel_y) {
            *vy -= 9.81 * dt;
            *y += *vy * dt;
        }
    }
}

let n = 1000;
let aos = vec![Particle { pos: [0.0; 3], vel: [0.0; 3], mass: 1.0, alive: true }; n];
let mut soa = Particles { pos_y: vec![100.0; n], vel_y: vec![0.0; n] };
soa.apply_gravity(0.1);

println!("Particle: {} байт", size_of::<Particle>());
println!("AoS, данные всех частиц: {} байт", n * size_of::<Particle>());
println!("SoA, нужные поля: {} байт", n * 2 * size_of::<f32>());
println!("y после шага: {:.3}", soa.pos_y[0]);
# let _ = aos;
```

```output
Particle: 32 байт
AoS, данные всех частиц: 32000 байт
SoA, нужные поля: 8000 байт
y после шага: 99.902
```

The gravity step reads and writes only the vertical coordinate and velocity. In an array of structs (AoS), the CPU still loads whole 32-byte particles, and three quarters of every cache line is wasted. In a struct of arrays (SoA), every loaded cache line holds 16 needed values in a row. On top of that, the compiler vectorizes such a loop more easily: adjacent `f32` values are added with one SIMD instruction.

SoA isn't always better. If the code usually works with a whole particle (passes it to a function, sorts), an array of structs is more convenient and no slower. The decision comes from the profile of the hot loop.

## Hot and cold fields

A middle ground is to move rarely used fields into a separate struct:

```rust
struct OrderHot {
    id: u64,
    price_cents: u64,
    qty: u32,
    status: u8,
}

struct OrderCold {
    customer_note: String,
    shipping_address: String,
    created_at: String,
}

struct Orders {
    hot: Vec<OrderHot>,
    cold: Vec<OrderCold>, // same index as in hot
}

let orders = Orders {
    hot: vec![OrderHot { id: 1, price_cents: 1250, qty: 3, status: 1 }],
    cold: vec![OrderCold {
        customer_note: String::new(),
        shipping_address: "Казань".into(),
        created_at: "2026-01-05".into(),
    }],
};
let total: u64 = orders.hot.iter().map(|o| o.price_cents * o.qty as u64).sum();
println!("горячая часть: {} байт, сумма {total}", size_of::<OrderHot>());
println!("холодная часть: {} байт", size_of::<OrderCold>());
# let _ = &orders.cold;
```

```output
горячая часть: 24 байт, сумма 3750
холодная часть: 72 байт
```

Summing now walks over 24-byte records instead of 96-byte ones.

## Collections and pointers

`Vec<T>` stores elements contiguously, and walking it is the best case for the cache. `Vec<Box<T>>`, `LinkedList<T>` and trees built from `Box` scatter elements across the heap: every step is a potential cache miss. If you need a graph or a tree, a convenient alternative is to store the nodes in a `Vec` and refer to them by index (`usize` or `u32`). This also solves ownership problems with cyclic references.

A `HashMap` with a small number of keys (dozens) is often slower than a linear search through a sorted `Vec`: hashing costs more than a few comparisons within one cache line.

## Common mistakes

Rewriting to SoA without a profile. The code gets more complex, and there's a gain only if the loop is actually memory-bound.

Adding a rarely used field the size of several cache lines, such as a `[u8; 256]` for a name, to a frequently processed struct. Keep such data separately or on the heap.

Sorting a `Vec<Box<T>>` instead of a `Vec<T>`. The comparisons dereference pointers scattered across memory.

## Exercises

1. Compare the gravity step for AoS and SoA on 1,000,000 particles with a criterion benchmark.
2. Find a struct in your project that's processed in a hot loop and count how many of its bytes the loop actually reads.
3. Rewrite a `Box`-based tree into a tree with nodes in a `Vec` and indices instead of pointers.

## Sources

- [The Rust Performance Book: Type Sizes](https://nnethercote.github.io/perf-book/type-sizes.html)
- [The Rust Reference: Type layout](https://doc.rust-lang.org/reference/type-layout.html)
- [What Every Programmer Should Know About Memory (Ulrich Drepper)](https://people.freebsd.org/~lstewart/articles/cpumemory.pdf)
