---
id: simd
type: lesson
title: "SIMD"
level: advanced
status: review
prerequisites: [iterators-and-vectorization, unsafe-superpowers]
edition: 2024
source_hash: "153bad799277"
---

# SIMD

SIMD (single instruction, multiple data) refers to CPU instructions that perform one operation on a vector of several numbers at once: AVX2 adds eight `f32` values in a single instruction. Usually auto-vectorization from the previous lesson gets you to SIMD. When it's not enough (byte shuffling, masked search, unusual reductions), the instructions are called by hand through `std::arch`.

## What you will learn

- Call SIMD intrinsics from `std::arch`.
- Enable CPU features with `#[target_feature]`.
- Choose the implementation at run time with `is_x86_feature_detected!`.
- Know the alternatives: `std::simd` and third-party crates.

## A dot product with AVX2

```rust
fn dot_scalar(a: &[f32], b: &[f32]) -> f32 {
    a.iter().zip(b).map(|(x, y)| x * y).sum()
}

#[cfg(target_arch = "x86_64")]
#[target_feature(enable = "avx2,fma")]
fn dot_avx2(a: &[f32], b: &[f32]) -> f32 {
    use std::arch::x86_64::*;
    let n = a.len().min(b.len());
    let mut acc = _mm256_setzero_ps();
    let mut i = 0;
    while i + 8 <= n {
        // SAFETY: i + 8 <= n, so reading 8 values from both slices stays in bounds.
        let (va, vb) = unsafe {
            (_mm256_loadu_ps(a.as_ptr().add(i)), _mm256_loadu_ps(b.as_ptr().add(i)))
        };
        acc = _mm256_fmadd_ps(va, vb, acc);
        i += 8;
    }
    let mut lanes = [0.0f32; 8];
    // SAFETY: the array holds exactly 8 f32 elements.
    unsafe { _mm256_storeu_ps(lanes.as_mut_ptr(), acc) };
    lanes.iter().sum::<f32>() + dot_scalar(&a[i..n], &b[i..n])
}

fn dot(a: &[f32], b: &[f32]) -> f32 {
    #[cfg(target_arch = "x86_64")]
    {
        if is_x86_feature_detected!("avx2") && is_x86_feature_detected!("fma") {
            // SAFETY: AVX2 and FMA support was checked at run time.
            return unsafe { dot_avx2(a, b) };
        }
    }
    dot_scalar(a, b)
}

fn main() {
    let a: Vec<f32> = (0..20).map(|i| i as f32).collect();
    let b = vec![0.5f32; 20];
    println!("скаляр: {}", dot_scalar(&a, &b));
    println!("dot:    {}", dot(&a, &b));
}
```

```output
скаляр: 95
dot:    95
```

How it works:

- `#[target_feature(enable = "avx2,fma")]` allows the compiler to use AVX2 and FMA inside the function, even if the whole program is built for baseline x86_64. Since Rust 1.86 such a function can be safe (`fn`, not `unsafe fn`), but calling it from code without those features is possible only in an `unsafe` block: the caller is responsible for the CPU supporting them.
- Intrinsics that take no pointers (`_mm256_fmadd_ps`, `_mm256_setzero_ps`) are called without `unsafe` inside such a function. Loading and storing through a raw pointer (`_mm256_loadu_ps`) stay unsafe and need a `SAFETY` comment.
- `is_x86_feature_detected!` checks the CPU at run time; the result is cached, so the check is cheap.
- The tail that isn't a multiple of eight is finished by the scalar function.

The `loadu` (unaligned) version doesn't require the data to be aligned to 32 bytes. On modern CPUs an unaligned load of aligned data costs the same as an aligned one.

## Without manual selection

If the program is built for specific hardware (your own server, a game with minimum requirements), it's simpler to enable the features for the whole crate:

```text
RUSTFLAGS="-C target-cpu=x86-64-v3" cargo build --release
```

The `x86-64-v3` level includes AVX2, FMA and BMI2 and is supported by Intel CPUs since 2013 (Haswell) and AMD since 2015 (Excavator). After that, auto-vectorization uses 256-bit registers on its own, and `cfg!(target_feature = "avx2")` becomes true at compile time. The program won't start on a CPU without AVX2.

## Portable SIMD

`std::simd` (the `core::simd` module, types `f32x8`, `u8x16`) describes vectors independently of the architecture and compiles to SSE, AVX, NEON or scalar code. At the time of writing it's available only on nightly with `#![feature(portable_simd)]`. On stable Rust, the `wide` and `pulp` crates offer similar capabilities, and for ARM there's `std::arch::aarch64` with NEON intrinsics.

## When it's justified

Hand-written SIMD is architecture-specific code with `unsafe` and two implementations that both need testing. It's justified when the profile shows a hot loop, auto-vectorization didn't kick in (verified in the assembly), and the gain is measured with a benchmark. Typical examples from the ecosystem: byte search in `memchr`, JSON parsing in `simd-json`, hashing, image codecs.

## Common mistakes

Calling a `#[target_feature]` function without checking the CPU. On a machine without AVX2 the program crashes with an illegal instruction, and that's undefined behavior, not a panic.

Testing only the SIMD branch. The scalar path and tail handling are where bugs usually hide; tests should compare both implementations on lengths 0, 1, 7, 8, 9 and large ones.

Putting `#[inline(always)]` on a `#[target_feature]` function: the compiler can't inline it into code without the same features, and this combination is forbidden.

## Exercises

1. Write a test that compares `dot_scalar` and `dot` on slices of length 0 to 40 with a tolerance.
2. Implement counting `b'\n'` bytes in a slice with SSE2 (`_mm_cmpeq_epi8`, `_mm_movemask_epi8`) and compare it with `iter().filter().count()`.
3. Build a program with `-C target-cpu=x86-64-v3` and check in the assembly that the `i32` sum uses `ymm` registers.

## Sources

- [std::arch](https://doc.rust-lang.org/std/arch/index.html)
- [The Rust Reference: The target_feature attribute](https://doc.rust-lang.org/reference/attributes/codegen.html#the-target_feature-attribute)
- [std::simd (nightly)](https://doc.rust-lang.org/std/simd/index.html)
- [Intel Intrinsics Guide](https://www.intel.com/content/www/us/en/docs/intrinsics-guide/index.html)
