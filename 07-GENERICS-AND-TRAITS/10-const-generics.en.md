---
id: const-generics
type: lesson
title: "Const generics"
level: intermediate
status: review
prerequisites: [generics]
edition: 2024
source_hash: "915947e62f66"
---

# Const generics

`[f32; 3]` and `[f32; 4]` are different types. A const parameter `const N: usize` lets you write code once for arrays of any length and check the length at compile time. That way the type can encode a vector's dimension, a buffer size or a number of channels.

## What you will learn

- Declare functions and structs with a `const N: usize` parameter.
- Use the length as part of the type so the compiler catches size mismatches.
- Know the current limits of const generics on stable.

## A function for arrays of any length

```rust
fn dot<const N: usize>(a: [f64; N], b: [f64; N]) -> f64 {
    let mut sum = 0.0;
    for i in 0..N {
        sum += a[i] * b[i];
    }
    sum
}

println!("{}", dot([1.0, 2.0, 3.0], [4.0, 5.0, 6.0]));
println!("{}", dot([1.0, 0.0], [0.0, 1.0]));
```

```output
32
0
```

`N` is inferred from the argument types. Trying to call `dot([1.0, 2.0], [1.0, 2.0, 3.0])` won't compile: the lengths differ, while the function requires the same `N` (error E0308). With `&[f64]` slices such a mistake would surface only at run time.

## A struct with a const parameter

```rust
#[derive(Debug, Clone, Copy, PartialEq)]
struct Vector<const N: usize>([f64; N]);

impl<const N: usize> Vector<N> {
    fn zero() -> Self {
        Vector([0.0; N])
    }

    fn add(self, other: Self) -> Self {
        let mut out = self.0;
        for (o, x) in out.iter_mut().zip(other.0) {
            *o += x;
        }
        Vector(out)
    }

    fn dim(&self) -> usize {
        N
    }
}

type Vec3 = Vector<3>;

let a = Vec3::zero().add(Vector([1.0, 2.0, 3.0]));
println!("{:?} dim={}", a, a.dim());
let rgba = Vector([0.1, 0.2, 0.3, 1.0]);
println!("{}", rgba.dim());
```

```output
Vector([1.0, 2.0, 3.0]) dim=3
4
```

`Vector<3>` and `Vector<4>` are different types, and you can't add them. Inside the `impl`, the value of `N` is available as an ordinary constant: you can return it, use it as an array length, or loop over it.

## A fixed-size buffer on the stack

```rust
struct RingBuffer<T: Copy + Default, const CAP: usize> {
    data: [T; CAP],
    start: usize,
    len: usize,
}

impl<T: Copy + Default, const CAP: usize> RingBuffer<T, CAP> {
    fn new() -> Self {
        RingBuffer { data: [T::default(); CAP], start: 0, len: 0 }
    }

    fn push(&mut self, value: T) {
        let idx = (self.start + self.len) % CAP;
        self.data[idx] = value;
        if self.len < CAP {
            self.len += 1;
        } else {
            self.start = (self.start + 1) % CAP;
        }
    }

    fn items(&self) -> impl Iterator<Item = T> + '_ {
        (0..self.len).map(move |i| self.data[(self.start + i) % CAP])
    }
}

let mut last3: RingBuffer<i32, 3> = RingBuffer::new();
for x in 1..=5 {
    last3.push(x);
}
println!("{:?}", last3.items().collect::<Vec<_>>());
println!("{}", size_of::<RingBuffer<i32, 3>>());
```

```output
[3, 4, 5]
32
```

The buffer doesn't allocate on the heap: three `i32` values and two `usize` values live right in the struct. On a 64-bit platform that is 12 + 16 bytes, and alignment to 8 adds 4 more: 32 in total. Such structs are useful in embedded systems and in hot code where allocation is undesirable.

## Limitations

On stable Rust a const parameter can be an integer, a `bool` or a `char`. A default value is allowed (`const N: usize = 4`). What's missing for now:

- expressions with generic parameters in types: `[T; N + 1]` or `[u8; N * 2]` inside generic code don't compile;
- parameters of other types, such as `&str` or your own structs;
- using a trait's associated constants as an array length (`[u8; T::SIZE]`).

These features are being developed behind the `generic_const_exprs` and `adt_const_params` flags and are available only on nightly.

## Common mistakes

Making a const parameter out of a size known only at run time. If the length comes from a file or the network, you need a `Vec`.

Generating many instances for different `N`. Each value of `N` is a separate copy of the code; for a hundred different lengths that noticeably grows the binary.

Creating large arrays on the stack: `RingBuffer<u8, 10_000_000>` will overflow the thread's stack.

## Exercises

1. Write `fn transpose<const R: usize, const C: usize>(m: [[i32; C]; R]) -> [[i32; R]; C]`.
2. Add a `dot` method to `Vector<N>` and check that a `Vector<2>` can't be multiplied by a `Vector<3>`.
3. Add an `is_full` method to `RingBuffer` and implement `Default`.

## Sources

- [The Rust Reference: Const generics](https://doc.rust-lang.org/reference/items/generics.html#const-generics)
- [Rust Blog: Const generics MVP hits beta](https://blog.rust-lang.org/2021/02/26/const-generics-mvp-beta.html)
- [Rust by Example: Arrays and Slices](https://doc.rust-lang.org/rust-by-example/primitives/array.html)
