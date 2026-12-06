---
id: numerics
type: lesson
title: "Numerics and precision"
level: advanced
status: review
prerequisites: [scalar-types, arithmetic-and-overflow, iterators-and-vectorization]
edition: 2024
source_hash: "28e1f3a4cd87"
---

# Numerics and precision

`0.1 + 0.2` doesn't equal `0.3` in Rust, as in any language with IEEE 754 numbers. A sum of ten million `0.1_f32` differs from a million by almost 9%. The textbook formula for the roots of a quadratic loses half its significant digits. None of these problems is specific to Rust, but in numerical Rust code they come up all the time. This lesson collects the techniques that separate correct numerical code from code that's sometimes wrong.

## What you will learn

- Understand why floating-point numbers are inexact and how to compare them.
- Sum many numbers without accumulating error.
- Recognize and work around catastrophic cancellation.
- Handle NaN, sort floating-point numbers and use FMA.

## Why 0.1 + 0.2 ≠ 0.3

`f64` stores a number as a binary fraction with 53 significant bits. Decimal `0.1` is infinite in binary, like 1/3 in decimal, and gets rounded when stored:

```rust
let x: f64 = 0.1 + 0.2;
println!("{x}");
println!("{}", x == 0.3);
println!("{:.20}", 0.1_f64);
// Comparison with a relative tolerance.
println!("{}", (x - 0.3).abs() <= f64::EPSILON * 0.3_f64.abs().max(x.abs()));
```

```output
0.30000000000000004
false
0.10000000000000000555
true
```

`f64::EPSILON` is the distance from 1.0 to the next representable number, about 2.2·10⁻¹⁶. The tolerance must be relative: for numbers around a million, an absolute difference of `EPSILON` is smaller than the gap between neighboring `f64` values, and such a comparison is the same as `==`. How many epsilons to allow depends on the algorithm: each operation can add up to half a step of error. After a long chain of computation people use a tolerance of hundreds or thousands of epsilons, or derive it from the meaning of the task (a millimeter, a cent).

For money, floating-point numbers don't fit at all. Store amounts in whole minimal units (`i64` cents) or use a decimal type from the `rust_decimal` crate.

## Summation

When you add a large number and a small one, the low bits of the small one are lost. If you accumulate a sum of millions of terms, the sum grows, and the per-step losses grow with it:

```rust
/// Kahan summation: keeps the lost low-order digits in a separate variable.
fn kahan_sum(values: impl IntoIterator<Item = f32>) -> f32 {
    let (mut sum, mut lost) = (0.0_f32, 0.0_f32);
    for v in values {
        let y = v - lost;
        let t = sum + y;
        lost = (t - sum) - y; // what didn't fit into t
        sum = t;
    }
    sum
}

fn main() {
    let n = 10_000_000;
    let naive: f32 = (0..n).map(|_| 0.1_f32).sum();
    let kahan = kahan_sum((0..n).map(|_| 0.1_f32));
    let wide: f64 = (0..n).map(|_| 0.1_f64).sum();
    println!("наивно, f32:  {naive}");
    println!("Кэхэн, f32:   {kahan}");
    println!("наивно, f64:  {wide}");
}
```

```output
наивно, f32:  1087937
Кэхэн, f32:   1000000
наивно, f64:  999999.9998389754
```

The naive `f32` sum is off by almost 88 thousand. Once the sum reaches a few hundred thousand, the gap between neighboring `f32` values becomes comparable to `0.1`, and each addition rounds noticeably. Kahan summation in the same `f32` gives an answer that matches the exact one when printed. Switching to `f64` reduces the error but doesn't remove it.

Two more approaches: pairwise summation (add neighboring pairs, then pairs of sums; the error grows with the logarithm of the term count rather than linearly) and summation in a wider type. Note that the compiler doesn't reorder floating-point additions on its own: `(a + b) + c` and `a + (b + c)` give different results, and the optimizer must keep your order. That's why `.sum()` over `f32` doesn't vectorize as readily as over integers (the lesson on iterators and vectorization).

## Catastrophic cancellation

Subtracting two close numbers wipes out their shared leading digits, and what's left is mostly rounding error. The classic example is the roots of `x² + bx + c = 0` with a large `b`:

```rust
/// Roots of x² + bx + c = 0 by the textbook formula.
fn roots_naive(b: f64, c: f64) -> (f64, f64) {
    let d = (b * b - 4.0 * c).sqrt();
    ((-b + d) / 2.0, (-b - d) / 2.0)
}

/// The stable variant: the larger root by the formula, the smaller via c / x1.
fn roots_stable(b: f64, c: f64) -> (f64, f64) {
    let d = (b * b - 4.0 * c).sqrt();
    let x1 = (-b - b.signum() * d) / 2.0;
    (c / x1, x1)
}

fn main() {
    let (b, c) = (1e8, 1.0); // roots are about -1e-8 and -1e8
    println!("наивно:    {:?}", roots_naive(b, c));
    println!("устойчиво: {:?}", roots_stable(b, c));
}
```

```output
наивно:    (-7.450580596923828e-9, -100000000.0)
устойчиво: (-1e-8, -100000000.0)
```

In the naive version `-b + d` subtracts two numbers around `10⁸` that agree in almost every digit. The small root came out 25% off. The stable version finds the large root by adding numbers of the same sign, where there's no cancellation. It gets the small one from Vieta's formula (`x1 · x2 = c`) by division, which doesn't lose precision. The general rule: if a formula subtracts close quantities, look for an algebraically equal one that doesn't. The standard library's `f64::ln_1p` and `f64::exp_m1` work this way: for small `x` they're more accurate than `(1.0 + x).ln()` and `x.exp() - 1.0`.

## NaN, sorting and FMA

NaN equals nothing, not even itself. That's why `f64` implements only `PartialOrd`, not `Ord`, and `v.sort()` on a `Vec<f64>` doesn't compile. For a total order there's `total_cmp`:

```rust
let mut v = vec![2.5, f64::NAN, -1.0, 0.0, -0.0, f64::INFINITY];
v.sort_by(|a, b| a.total_cmp(b));
println!("{v:?}");
// max ignores NaN if the other argument is a number.
println!("{:?}", v.iter().copied().fold(f64::NEG_INFINITY, f64::max));

let (a, b, c): (f64, f64, f64) = (0.1, 10.0, -1.0);
println!("{:e}", a * b + c); // two roundings
println!("{:e}", a.mul_add(b, c)); // one rounding (FMA)
```

```output
[-1.0, -0.0, 0.0, 2.5, inf, NaN]
inf
0e0
5.551115123125783e-17
```

`total_cmp` puts `-0.0` before `0.0` and a positive NaN at the end. `mul_add` computes `a * b + c` with a single rounding at the end. In the first case the product `0.1 * 10.0` rounded to exactly `1.0`, and the representation error of `0.1` vanished. FMA kept it: `5.55e-17` is exactly how much `0.1_f64` exceeds a true tenth, times 10. On processors with an FMA instruction `mul_add` is also faster, while without one a slow software implementation is called. Check your target platform (`-C target-cpu`) before using it in a hot loop.

## Common mistakes

Comparing computation results with `==` or with an absolute tolerance of `1e-9`. For large numbers such a tolerance is smaller than the gap between neighboring values; for small ones it's larger than the numbers themselves.

Storing money in `f64`. Errors in cents accumulate and don't reconcile with the books.

Expecting identical results across platforms and across different evaluation orders. Parallel summation with Rayon adds in a different order from sequential summation, and the last digits differ. Tests should compare with a tolerance.

Working around `f64`'s missing `Ord` with `partial_cmp(...).unwrap()`. The first NaN causes a panic. Use `total_cmp` or a wrapper from the `ordered-float` crate.

## Exercises

1. Implement pairwise summation and compare it with the naive sum and with Kahan on the same ten million `0.1_f32`.
2. Compute `1 - cos(x)` for `x = 1e-8` directly and via `2 * sin(x/2)²`. Which version is accurate and why?
3. Write an `approx_eq(a, b, ulps)` function that compares numbers by the count of representable values between them (hint: `f64::to_bits`).

## Sources

- [f64 primitive type documentation](https://doc.rust-lang.org/std/primitive.f64.html)
- [What Every Computer Scientist Should Know About Floating-Point Arithmetic](https://docs.oracle.com/cd/E19957-01/806-3568/ncg_goldberg.html)
- [f64::total_cmp documentation](https://doc.rust-lang.org/std/primitive.f64.html#method.total_cmp)
- [rust_decimal crate documentation](https://docs.rs/rust_decimal)
