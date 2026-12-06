---
id: ndarray
type: lesson
title: "N-dimensional arrays with ndarray"
level: intermediate
status: review
prerequisites: [vec, slices, operator-overloading, lifetimes-basics]
edition: 2024
source_hash: "39addb7047c5"
---

# N-dimensional arrays with ndarray

`ndarray` is a crate for multidimensional arrays, the Rust counterpart of NumPy: matrices, tensors, axis slicing, element-wise arithmetic, broadcasting, matrix multiplication. Many scientific and ML crates are built on it. If you're porting computations from NumPy, you'll find the same ideas here, with type and borrow checking.

## What you will learn

- Understand how a multidimensional array is stored in memory and what strides are.
- Create arrays and take slices and views without copying.
- Run operations along axes and element-wise arithmetic with broadcasting.
- Tell an owning array from a view.

## Strides: one buffer, many shapes

A multidimensional array is a flat buffer plus a shape and strides. The stride along an axis says how many elements to move in the buffer to get to the next index along that axis. Transposing swaps the strides and doesn't copy the data:

```rust
/// A two-dimensional view of a flat buffer: this is how ndarray and NumPy work.
struct View<'a> {
    data: &'a [f64],
    rows: usize,
    cols: usize,
    strides: (usize, usize),
}

impl View<'_> {
    fn get(&self, r: usize, c: usize) -> f64 {
        self.data[r * self.strides.0 + c * self.strides.1]
    }

    /// Transposition: swap the axes, leave the data alone.
    fn t(&self) -> View<'_> {
        View { data: self.data, rows: self.cols, cols: self.rows, strides: (self.strides.1, self.strides.0) }
    }

    fn print(&self) {
        for r in 0..self.rows {
            let row: Vec<String> = (0..self.cols).map(|c| self.get(r, c).to_string()).collect();
            println!("{}", row.join(" "));
        }
    }
}

let data = [1.0, 2.0, 3.0, 4.0, 5.0, 6.0];
let m = View { data: &data, rows: 2, cols: 3, strides: (3, 1) };
m.print();
println!("---");
m.t().print();
```

```output
1 2 3
4 5 6
---
1 4
2 5
3 6
```

The original matrix has strides `(3, 1)`: neighboring row elements sit next to each other, and rows are 3 apart. The transposed one has strides `(1, 3)`, and its row elements are scattered across the buffer. This matters for speed: walking an axis with stride 1 goes through memory contiguously and plays well with the cache; walking with a large stride doesn't.

## The same with ndarray

```toml
[dependencies]
ndarray = "0.16"
```

<!-- editorial: ignore-reason needs the ndarray crate; the example shows the API and is written for ndarray 0.16 -->

```rust,ignore
use ndarray::{Array2, Axis, array, s};

fn main() {
    let m: Array2<f64> = array![[1.0, 2.0, 3.0], [4.0, 5.0, 6.0]];
    println!("{:?} {:?}", m.shape(), m.strides()); // [2, 3] [3, 1]

    let t = m.t(); // a view, no copying
    println!("{:?}", t.strides()); // [1, 3]

    let right = m.slice(s![.., 1..]); // all rows, columns from 1 on
    println!("{right}");

    // Column normalization: subtract the column mean.
    let mean = m.mean_axis(Axis(0)).unwrap(); // shape [3]
    let centered = &m - &mean; // [2, 3] - [3]: broadcasting
    println!("{centered}");

    let gram = m.dot(&m.t()); // [2, 3] x [3, 2] = [2, 2]
    println!("{gram}");
}
```

What matters in this API:

- `Array2<f64>` owns its data. `ArrayView2<'a, f64>` (the result of `t()` and `slice`) is a borrow, like `&[T]` for `Vec<T>`. `ArrayViewMut2` is a mutable borrow. Borrowing rules work as usual: while a mutable view is alive, there's no other access to the array.
- Arithmetic is defined on references: `&a - &b` creates a new array, while `a - &b` reuses `a`'s buffer. This is operator overloading from the traits chapter.
- Broadcasting follows NumPy's rules: axes are compared from the end, and an axis of length 1 (or a missing one) is stretched. `[2, 3] - [3]` subtracts the row from every row of the matrix.
- Shape errors show up only at run time: `dot` on incompatible matrices panics. The `Array2` type fixes the number of axes but not their lengths.

`Zip` walks several arrays of the same shape in a single pass. With the `rayon` feature there are parallel variants: `par_mapv_inplace`, `Zip::par_for_each`.

## Interoperability

For linear algebra (decompositions, solving systems) people use `ndarray-linalg` on top of LAPACK or the `faer` crate written in pure Rust. The `numpy` crate together with PyO3 passes arrays between NumPy and `ndarray` without copying, which is handy for speeding up individual functions in a Python project (the lesson on calling Rust from other languages).

## Common mistakes

Writing nested loops over indices `m[[i, j]]`. Each access checks bounds, and the traversal order may go against the strides. Use whole-array operations, `Zip`, or `rows()` and `columns()`.

Expecting `t()` to return a new matrix in row-major order. It's a view with swapped strides. If you need a dense row-major array, call `.to_owned()` or `.as_standard_layout()`.

Mixing up `*` and `dot`. `&a * &b` is element-wise multiplication; matrix multiplication is only `a.dot(&b)`.

## Exercises

1. Add a `row(r)` method to `View` that returns a `&[f64]` slice if the column stride is 1, and `None` otherwise.
2. With ndarray, normalize the matrix columns: subtract the mean and divide by the standard deviation (`std_axis`).
3. Implement matrix multiplication with three nested loops and compare the time with `dot` on 500×500 matrices in the `release` profile.

## Sources

- [ndarray crate documentation](https://docs.rs/ndarray)
- [ndarray for NumPy users](https://docs.rs/ndarray/latest/ndarray/doc/ndarray_for_numpy_users/index.html)
- [NumPy: broadcasting](https://numpy.org/doc/stable/user/basics.broadcasting.html)
- [faer crate documentation](https://docs.rs/faer)
