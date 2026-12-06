---
id: iterators-and-vectorization
type: lesson
title: "Iterators, loops and auto-vectorization"
level: advanced
status: review
prerequisites: [iterators, data-oriented-design, zero-cost-abstractions]
edition: 2024
source_hash: "0c6707116591"
---

# Iterators, loops and auto-vectorization

Auto-vectorization is an LLVM optimization that turns an ordinary loop into code that processes 4, 8 or 16 elements with one SIMD instruction. You don't have to write assembly for this, but the loop must be shaped so the compiler can prove vectorization doesn't change the result. This lesson shows what gets in the way and how to check whether it worked.

## What you will learn

- Understand which loops the compiler vectorizes and which it doesn't.
- Remove bounds checks with iterators and `chunks_exact`.
- Vectorize a floating-point sum with several accumulators.
- Check the result in the assembly.

## Five functions

```rust
pub fn sum_i32(v: &[i32]) -> i32 {
    v.iter().sum()
}

pub fn sum_f32(v: &[f32]) -> f32 {
    v.iter().sum()
}

pub fn sum_f32_lanes(v: &[f32]) -> f32 {
    let mut acc = [0.0f32; 8];
    let chunks = v.chunks_exact(8);
    let tail = chunks.remainder();
    for c in chunks {
        for i in 0..8 {
            acc[i] += c[i];
        }
    }
    acc.iter().sum::<f32>() + tail.iter().sum::<f32>()
}

pub fn scale_indexed(dst: &mut [f32], src: &[f32], k: f32) {
    for i in 0..dst.len() {
        dst[i] = src[i] * k;
    }
}

pub fn scale_zip(dst: &mut [f32], src: &[f32], k: f32) {
    for (d, s) in dst.iter_mut().zip(src) {
        *d = s * k;
    }
}

let ints: Vec<i32> = (1..=1000).collect();
let floats: Vec<f32> = (0..1_000_003).map(|i| (i % 10) as f32 * 0.1).collect();
println!("{}", sum_i32(&ints));
println!("{}", sum_f32(&floats));
println!("{}", sum_f32_lanes(&floats));

let mut dst = vec![0.0; 4];
scale_zip(&mut dst, &[1.0, 2.0, 3.0, 4.0], 0.5);
scale_indexed(&mut dst, &[2.0, 4.0, 6.0, 8.0], 0.5);
println!("{dst:?}");
```

```output
500500
450000.28
450000.3
[1.0, 2.0, 3.0, 4.0]
```

What rustc 1.100 generated with `-O` for x86_64 (the code was obtained with `--emit asm`; details may differ in another version or on another platform):

| Function | Vectorized | Comment |
|---|---|---|
| `sum_i32` | yes | Integer addition `paddd`, 4 numbers at a time |
| `sum_f32` | no | A chain of scalar `addss` |
| `sum_f32_lanes` | yes | `addps`, 4 numbers at a time, 8 independent sums |
| `scale_indexed` | yes | `mulps`, plus a branch with `panic_bounds_check` |
| `scale_zip` | yes | `mulps`, no bounds checks |

## Why the f32 sum isn't vectorized

Integer addition is associative: `(a + b) + c == a + (b + c)`, so the compiler can add four numbers in parallel and combine the partial sums at the end. For floating-point numbers that's not true: the order of addition changes rounding. The compiler must keep the sequential order, and the hot loop of `sum_f32` looks like this:

```text
.LBB2_5:
	addss	(%rcx,%r8,4), %xmm0
	addss	4(%rcx,%r8,4), %xmm0
	addss	8(%rcx,%r8,4), %xmm0
	addss	12(%rcx,%r8,4), %xmm0
	addss	16(%rcx,%r8,4), %xmm0
	addss	20(%rcx,%r8,4), %xmm0
	addss	24(%rcx,%r8,4), %xmm0
	addss	28(%rcx,%r8,4), %xmm0
	addq	$8, %r8
	cmpq	%r8, %rdx
	jne	.LBB2_5
```

The loop is unrolled eight times, but each `addss` waits for the result of the previous one: it's one long dependency chain.

In `sum_f32_lanes` we allowed a different order ourselves: eight independent sums `acc[0..8]` that are added at the end. The compiler turns them into vector `addps`. Look at the output: two sums of the same numbers differ (450000.28 and 450000.3). That's not a vectorization bug but different accumulation of rounding error. The exact sum is 450000.3, and in this example the version with several accumulators is closer to it: each of the eight sums is smaller, so fewer low-order bits are lost when adding to it. If precision matters, use `f64` or compensated summation.

## Bounds checks

In `scale_indexed`, the expression `src[i]` requires the check `i < src.len()`, because `src` may turn out shorter than `dst`. LLVM vectorized the main loop but kept a branch that calls `panic_bounds_check`. In `scale_zip`, the `zip` iterator stops at the shorter sequence, so there's nothing to check.

Ways to remove the checks without resorting to `unsafe`:

- iterators: `iter()`, `zip`, `chunks_exact`, `windows`;
- slice to the right length up front: `let src = &src[..dst.len()];` is one check before the loop instead of a check on every iteration;
- `assert!(src.len() >= dst.len())` before the loop, after which the compiler knows the bounds.

Leave `get_unchecked` for cases where the profile shows the safe options didn't help, and add a `// SAFETY:` comment.

## How to check

- `cargo asm` from the `cargo-show-asm` crate shows the assembly of one function: `cargo asm --lib mycrate::sum_f32`.
- Compiler Explorer (godbolt.org) with `-C opt-level=3` works for small snippets.
- `-C target-cpu=native` allows AVX2 and AVX-512 where available: the vectors get wider. For distributed programs, use `-C target-cpu=x86-64-v3` or choose the implementation at run time (the next lesson).

## Common mistakes

Expecting vectorization from a loop with an early exit (`break`, a conditional `return`) or a call to a non-inlined function inside. Such loops are almost never vectorized.

Checking the assembly of a debug build. Without optimizations there's no vectorization.

Comparing `f32` sums with `==` after rewriting a loop. A different order of addition legitimately gives a different result; compare with a tolerance.

## Exercises

1. Look at the assembly of `sum_f32` and `sum_f32_lanes` in Compiler Explorer and find `addss` and `addps`.
2. Rewrite `scale_indexed` so that the `panic_bounds_check` call disappears from the assembly, without using `zip`.
3. Write a dot product of two `&[f32]` with four and eight accumulators and compare the speed with a criterion benchmark.

## Sources

- [The Rust Performance Book: Bounds Checks](https://nnethercote.github.io/perf-book/bounds-checks.html)
- [std::slice::chunks_exact](https://doc.rust-lang.org/std/primitive.slice.html#method.chunks_exact)
- [The rustc book: Codegen options, target-cpu](https://doc.rust-lang.org/rustc/codegen-options/index.html#target-cpu)
- [Auto-Vectorization in LLVM](https://llvm.org/docs/Vectorizers.html)
