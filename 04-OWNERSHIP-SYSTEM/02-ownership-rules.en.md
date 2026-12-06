---
id: ownership-rules
type: lesson
title: "Ownership rules"
level: beginner
status: review
prerequisites: [stack-and-heap]
edition: 2024
source_hash: "4cdfaef8f1d1"
---

# Ownership rules

In most languages this program prints the string twice:

```rust,compile_fail,E0382
let s1 = String::from("hello");
let s2 = s1;
println!("{s1} {s2}");
```

Rust doesn't compile it: `error[E0382]: borrow of moved value: s1`. After `let s2 = s1`, the variable `s1` no longer owns the string and can't be used. To see why the compiler decided that, you need the three ownership rules. All memory management in Rust rests on them, and almost every borrow checker error you will meet follows from one of them.

## What you will learn

- State the three ownership rules and show each one with an example.
- Explain why assigning a `String` moves the value while assigning an `i32` copies it.
- Use an E0382 message to find where a value was moved, and choose a fix.
- Pass values into functions and get them back without losing ownership.

## The three rules

1. Every value has an owner: the variable responsible for it.
2. A value has exactly one owner at any moment.
3. When the owner goes out of scope, the value is destroyed and its memory is freed.

The compiler checks these rules, and nothing of them is left in the running program: Rust keeps no owner counter next to the value and doesn't search for garbage at run time. The compiler simply inserts the code that frees memory at the right place.

## When a value is destroyed

A variable's scope ends at the closing brace of the block where it was declared. That is easy to see when a type announces its own destruction. Below, the type `Noisy` implements the `Drop` trait: its `drop` method runs right before the value is freed. `Drop` itself is covered in the memory chapter; here it only prints a line.

```rust
struct Noisy(&'static str);

impl Drop for Noisy {
    fn drop(&mut self) {
        println!("drop {}", self.0);
    }
}

let _a = Noisy("a");
{
    let _b = Noisy("b");
    println!("inner block");
}
println!("end of main");
```

```output
inner block
drop b
end of main
drop a
```

`_b` is declared in the inner block and destroyed at its closing brace, before the `end of main` line. `_a` lives until the end of `main`. If a block had several variables, they would be destroyed in reverse order of declaration.

The same happens to a `String`, except that instead of printing, `drop` frees the buffer on the heap. Rust has no separate `free` call: where memory is released is determined by where the owner's scope ends.

## Moves

Back to the example at the top of the lesson. A `String` value has two parts. Three fields live on the stack: a pointer to the buffer, the length and the capacity. The bytes of the string live on the heap.

`let s2 = s1` copies the three stack fields, but not the buffer. Now two variables point to one buffer. If both stayed owners, the buffer would be freed twice when they go out of scope. In C that is a double free, and it corrupts memory.

Rust solves this with the second rule: after the assignment `s2` is the owner and `s1` is no longer valid. This is called a move. The compiler tracks which variables have been moved from and won't let you use them:

```console
error[E0382]: borrow of moved value: `s1`
  |
2 | let s1 = String::from("hello");
  |     -- move occurs because `s1` has type `String`, which does not implement the `Copy` trait
3 | let s2 = s1;
  |          -- value moved here
4 | println!("{s1} {s2}");
  |            ^^ value borrowed here after move
  |
help: consider cloning the value if the performance cost is acceptable
```

The message shows both points: where the value was moved and where it was used afterwards. Start reading the error from the `value moved here` label.

The compiler suggests a fix too. If you really need two independent strings, copy the buffer explicitly with `clone`:

```rust
let s1 = String::from("hello");
let s2 = s1.clone();
println!("{s1} {s2}");
```

```output
hello hello
```

`clone` allocates a new buffer and copies the bytes into it. It is a noticeable operation, and Rust deliberately makes it visible in the code.

## Ownership and functions

Passing a value to a function works like assignment: the argument moves into the function's parameter. Returning a value moves it back to the caller.

```rust
fn shout(mut text: String) -> String {
    text.push('!');
    text
}

let greeting = String::from("hello");
let louder = shout(greeting);
println!("{louder}");
```

```output
hello!
```

After the call `shout(greeting)`, `greeting` has been moved and can't be used. The string isn't lost: the function returned it, and now `louder` owns it. It is the same buffer the whole time; no bytes were copied.

Passing ownership back and forth just so a function can look at a value is clumsy. That is what references are for, covered in the next lesson, [References and borrowing](04-references-and-borrowing.en.md).

## Types that are copied

With integers, the example from the top of the lesson works:

```rust
let x = 5;
let y = x;
println!("{x} {y}");
```

```output
5 5
```

An `i32` lives entirely on the stack and owns no resources on the heap. Copying it is as cheap as moving it, and there is no risk of a double free. Such types implement the `Copy` trait: assignment copies them and the original variable stays valid. This covers all integer and floating-point types, `bool`, `char`, and tuples and arrays made of such types. `Copy` and `Clone` are covered in detail in the next lesson of the chapter, [Move, Copy and Clone](03-move-copy-clone.en.md).

## Common mistakes

**Moving inside a loop.** The value moves on the first iteration and is gone on the second:

```rust,compile_fail,E0382
fn consume(s: String) -> usize {
    s.len()
}

let s = String::from("data");
for _ in 0..2 {
    consume(s);
}
```

The compiler says `value moved here, in previous iteration of loop`. If the function only needs to read the string, make the parameter a `&str` or `&String` reference and pass `&s`. If it really needs its own copy on every iteration, call `consume(s.clone())`.

**A method that takes the value.** Some methods take `self` rather than `&self` and consume the value. For example, `String::into_bytes` turns a string into a byte vector, and after the call the string is gone. If the compiler points at such a call as the place of the move, look up the method's signature: many of these methods have a counterpart that takes a reference (`as_bytes`).

**`clone` for every error.** `clone` does make E0382 go away, but it copies the data. If you clone a value only so a function can read it, you need a reference, not a copy.

## Exercises

1. In the `Noisy` example, declare a third variable `_c` in the inner block after `_b`. In which order are `drop b` and `drop c` printed? Run the code to check.
2. Rewrite `shout` so it takes `&mut String` and returns nothing. How does the calling code change?
3. Explain why `let t = (1, 2.0); let u = t;` leaves `t` valid while `let t = (1, String::new()); let u = t;` does not.

More tasks are in the set [Exercises: ownership and borrowing](../18-PRACTICE/exercises/02-exercises-ownership.en.md).

## Sources

- [The Rust Programming Language, 4.1. What is Ownership?](https://doc.rust-lang.org/book/ch04-01-what-is-ownership.html)
- [The Rust Reference: Destructors](https://doc.rust-lang.org/reference/destructors.html): the order in which values are destroyed.
- [The `Drop` trait documentation](https://doc.rust-lang.org/std/ops/trait.Drop.html)
- [Error E0382](https://doc.rust-lang.org/error_codes/E0382.html)
