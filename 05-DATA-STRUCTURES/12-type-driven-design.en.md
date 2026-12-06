---
id: type-driven-design
type: lesson
title: "Type-driven design: newtypes and invalid states"
level: intermediate
status: review
prerequisites: [enums, methods-and-impl]
edition: 2024
source_hash: "9ef379cccc2f"
---

# Type-driven design: newtypes and invalid states

The function `fn transfer(from: u64, to: u64, amount: u64)` compiles even if the argument order is mixed up. The check that an email contains @ is repeated in ten places and forgotten in the eleventh. Both problems are solved the same way: move the rule from the programmer's head into a type, and the compiler checks it everywhere.

## What you will learn

- Create newtypes to tell apart values with the same representation.
- Validate data once, when the value is created (parse, don't validate).
- Describe states with an enum so that invalid combinations can't be expressed.

## Newtype

```rust
#[derive(Debug, Clone, Copy, PartialEq)]
struct AccountId(u64);

#[derive(Debug, Clone, Copy, PartialEq, PartialOrd)]
struct Cents(u64);

fn transfer(from: AccountId, to: AccountId, amount: Cents) -> String {
    format!("{:?} -> {:?}: {} коп.", from, to, amount.0)
}

let alice = AccountId(17);
let bob = AccountId(42);
println!("{}", transfer(alice, bob, Cents(1500)));
```

```output
AccountId(17) -> AccountId(42): 1500 коп.
```

Now `transfer(alice, Cents(1500), bob)` won't compile: the types don't match. In memory an `AccountId` takes as much as a `u64`, and the wrapper adds no run-time cost.

A newtype solves other tasks too. It lets you implement a foreign trait for a foreign type (the orphan rule, see the lesson Coherence and the orphan rule in chapter 07), hide the internal representation and restrict the set of operations. For `Cents` you can implement addition but not multiplication of two amounts.

## Parse, don't validate

Instead of a function `fn is_valid_email(s: &str) -> bool`, whose result is easy to ignore, make a type that can only be created from a valid string:

```rust
#[derive(Debug, Clone, PartialEq)]
pub struct Email(String);

impl Email {
    pub fn parse(s: &str) -> Result<Self, String> {
        let s = s.trim();
        match s.split_once('@') {
            Some((user, domain)) if !user.is_empty() && domain.contains('.') => {
                Ok(Email(s.to_lowercase()))
            }
            _ => Err(format!("некорректный адрес: {s}")),
        }
    }

    pub fn as_str(&self) -> &str {
        &self.0
    }
}

fn send_welcome(to: &Email) -> String {
    format!("письмо отправлено на {}", to.as_str())
}

match Email::parse(" Ann@Example.com ") {
    Ok(e) => println!("{}", send_welcome(&e)),
    Err(msg) => println!("{msg}"),
}
println!("{:?}", Email::parse("no-at-sign"));
```

```output
письмо отправлено на ann@example.com
Err("некорректный адрес: no-at-sign")
```

The field of `Email` is private, so outside the module a value can only be obtained through `parse`. `send_welcome` takes an `&Email` and doesn't check the address: the check already happened at creation. This approach is called parse, don't validate: at the program's boundary data is parsed into precise types, and inside the program you work with those.

## Make invalid states unrepresentable

A struct with flags allows meaningless combinations:

```rust
struct UploadFlags {
    started: bool,
    finished: bool,
    bytes_sent: u64,
    error: Option<String>,
}
let odd = UploadFlags { started: false, finished: true, bytes_sent: 10, error: Some("x".into()) };
println!("{} {} {} {:?}", odd.started, odd.finished, odd.bytes_sent, odd.error);
```

```output
false true 10 Some("x")
```

The upload hasn't started, yet it finished with an error and sent 10 bytes. An enum leaves only the real states:

```rust
enum Upload {
    Pending,
    InProgress { bytes_sent: u64 },
    Done { total: u64 },
    Failed { error: String, bytes_sent: u64 },
}

fn progress(u: &Upload) -> String {
    match u {
        Upload::Pending => "ожидает".into(),
        Upload::InProgress { bytes_sent } => format!("{bytes_sent} байт"),
        Upload::Done { total } => format!("готово, {total} байт"),
        Upload::Failed { error, bytes_sent } => format!("ошибка после {bytes_sent} байт: {error}"),
    }
}

println!("{}", progress(&Upload::InProgress { bytes_sent: 512 }));
println!("{}", progress(&Upload::Failed { error: "timeout".into(), bytes_sent: 900 }));
```

```output
512 байт
ошибка после 900 байт: timeout
```

Each field exists only in the state where it makes sense, and `match` forces every state to be handled. The next step is to make transitions between states checkable at compile time; the lesson [PhantomData and typestate](../08-ADVANCED-FEATURES/10-phantom-and-typestate.en.md) covers this.

## Common mistakes

Leaving a newtype's field public: `pub struct Email(pub String)`. Then any code can create `Email("garbage".into())`, and the guarantee is gone. Keep the field private and provide a constructor.

Multiplying wrappers where there is no confusion. A newtype for every `u32` in the program only complicates the code. A wrapper is justified when values share a representation but differ in meaning, or when a value has a validity rule.

Returning a `bool` from a check and hoping the caller looks at it. Return a `Result` with a type that confirms the check.

## Exercises

1. Create a `Percent` type that can only be obtained from a value between 0 and 100, and implement `Display` for it.
2. Describe an online shop order as an enum of states: created, paid (with a payment number), shipped (with a tracking number), cancelled (with a reason).
3. Find a function in your code with two parameters of the same type that are easy to mix up, and replace them with wrappers.

## Sources

- [The Rust Programming Language, 20.3. Using the Newtype Pattern](https://doc.rust-lang.org/book/ch20-03-advanced-types.html#using-the-newtype-pattern-for-type-safety-and-abstraction)
- [Rust API Guidelines: Type safety](https://rust-lang.github.io/api-guidelines/type-safety.html)
- [Rust Design Patterns: Newtype](https://rust-unofficial.github.io/patterns/patterns/behavioural/newtype.html)
