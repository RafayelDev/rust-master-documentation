---
id: common-error-codes
type: reference
title: "Common compiler errors"
status: review
source_hash: "c3cad839fbb2"
---

# Common compiler errors

The errors you meet most often, each with a minimal example and the usual fix. Every example really fails to compile with the given code: this is checked when the documentation is built. `rustc --explain E0382` gives a detailed explanation of any code.

## Ownership and borrowing

### E0382: use of a moved value

```rust,compile_fail,E0382
let s = String::from("текст");
let t = s;
println!("{s}");
```

After `let t = s` the string belongs to `t`. The fix: borrow (`let t = &s;`), clone (`s.clone()`) if you need two independent copies, or stop using `s`.

### E0499: two mutable references at once

```rust,compile_fail,E0499
let mut v = vec![1];
let a = &mut v;
let b = &mut v;
a.push(2);
b.push(3);
```

The fix: finish with the first reference before creating the second. For independent parts of one slice there's `split_at_mut`.

### E0502: a mutable borrow while a shared reference is alive

```rust,compile_fail,E0502
let mut v = vec![1, 2, 3];
let first = &v[0];
v.push(4);
println!("{first}");
```

`push` may move the buffer, and `first` would point into freed memory. The fix: copy the value (`let first = v[0];`) or use the reference before the change.

### E0505: a move while borrowed

```rust,compile_fail,E0505
let s = String::from("a");
let r = &s;
let moved = s;
println!("{r} {moved}");
```

The fix: finish using `r` before the move, or clone.

### E0506: assigning to a borrowed value

```rust,compile_fail,E0506
let mut x = 5;
let r = &x;
x = 6;
println!("{r}");
```

The fix: change the value before creating the reference or after its last use.

### E0596: a mutable borrow of an immutable variable

```rust,compile_fail,E0596
let v = Vec::new();
v.push(1);
```

The fix: `let mut v`. For function parameters: `fn f(v: &mut Vec<i32>)` and the call `f(&mut v)`.

### E0384: assigning twice to an immutable variable

```rust,compile_fail,E0384
let count = 0;
count = 1;
```

The fix: `let mut count`, or shadowing `let count = 1;` if you need a new value rather than a change.

### E0507: moving out of a reference

```rust,compile_fail,E0507
struct User { name: String }
let user = User { name: "Ann".into() };
let r = &user;
let name = r.name;
```

You can't take a field without owning the struct. The fix: `&r.name`, `r.name.clone()`, and with `&mut`, `std::mem::take(&mut r.name)`.

## Lifetimes

### E0597: a value doesn't live long enough

```rust,compile_fail,E0597
let r;
{
    let x = 5;
    r = &x;
}
println!("{r}");
```

`x` is destroyed at the end of the block, and `r` is used later. The fix: declare `x` in the outer scope or store the value instead of a reference.

### E0106: missing lifetime specifier

```rust,compile_fail,E0106
fn longer(a: &str, b: &str) -> &str {
    if a.len() > b.len() { a } else { b }
}
```

The signature doesn't say which argument the result is tied to. The fix: `fn longer<'a>(a: &'a str, b: &'a str) -> &'a str`. More in the lesson ["Lifetime elision"](../../04-OWNERSHIP-SYSTEM/07-lifetime-elision.en.md).

### E0716: a temporary value dropped while in use

```rust,compile_fail,E0716
let parts: Vec<&str>;
parts = String::from("a b").split(' ').collect();
println!("{parts:?}");
```

The `String` is a temporary, destroyed at the end of the statement, and `parts` points into it. The fix: keep the string in a variable (`let s = String::from("a b");`) and split that.

### E0373: a closure may outlive a borrowed variable

```rust,compile_fail,E0373
let name = String::from("поток");
let handle = std::thread::spawn(|| println!("{name}"));
handle.join().unwrap();
```

The thread may run longer than `name` lives. The fix: `move ||` so the closure takes `name`, or `std::thread::scope`.

## Types and traits

### E0308: mismatched types

```rust,compile_fail,E0308
fn half(x: i32) -> i32 {
    x / 2;
}
```

The semicolon turned the last expression into a statement, and the function returns `()`. The fix: remove the `;`. Other common causes: `i32` instead of `i64` (you need `as` or `into()`), `&str` instead of `String` (`.to_string()`).

### E0277: a type doesn't implement a trait

```rust,compile_fail,E0277
struct Point { x: i32 }
println!("{}", Point { x: 1 });
```

The fix: implement the trait (`impl Display for Point`), derive one (`#[derive(Debug)]` and `{:?}`), or add a `T: Trait` bound to a generic function.

### E0599: method not found

```rust,compile_fail,E0599
struct Counter;
let c = Counter;
c.increment();
```

Causes: the method doesn't exist, the trait with the method isn't imported (`use std::io::Write;` for `write_all`), or a bound under which the method exists isn't satisfied. The compiler message usually suggests the `use` you need.

### E0369: an operator isn't defined for the type

```rust,compile_fail,E0369
struct Money(u32);
let total = Money(1) + Money(2);
```

The fix: implement `std::ops::Add` for `Money` (the lesson ["Operator overloading"](../../07-GENERICS-AND-TRAITS/06-operator-overloading.en.md)).

### E0004: not all variants handled in a match

```rust,compile_fail,E0004
enum Light { Red, Yellow, Green }
let l = Light::Red;
let action = match l {
    Light::Red => "стоп",
    Light::Green => "ехать",
};
```

The fix: add a `Light::Yellow` arm or `_ =>`. An explicit arm is better: when a new variant is added, the compiler points at this spot again.

## Names and paths

### E0425: name not found

```rust,compile_fail,E0425
let total = 10;
println!("{}", totl);
```

A typo, a variable from another scope, or a function without a `use`. The compiler usually suggests a similar name.

### E0433: failed to resolve a path

```rust,compile_fail,E0433
let map = HashMap::<String, i32>::new();
```

The fix: `use std::collections::HashMap;`. For external crates, add the dependency to `Cargo.toml`.

### E0061: wrong number of arguments

```rust,compile_fail,E0061
fn area(w: u32, h: u32) -> u32 { w * h }
let a = area(3);
```

Rust has no default arguments. The fix: pass every argument, or make a separate function or a struct with settings.

## Sources

- [Rust Compiler Error Index](https://doc.rust-lang.org/error_codes/error-index.html)
- [The Rust Programming Language: Understanding Ownership](https://doc.rust-lang.org/book/ch04-00-understanding-ownership.html)
