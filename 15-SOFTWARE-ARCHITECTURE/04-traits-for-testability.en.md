---
id: traits-for-testability
type: lesson
title: "Traits for dependency substitution and tests"
level: intermediate
status: review
prerequisites: [traits, trait-objects, unit-tests, interior-mutability]
edition: 2024
source_hash: "cf1dd90b0496"
---

# Traits for dependency substitution and tests

Code that reads the current time itself, talks to the database and sends emails is hard to test: the test depends on the clock, the network and the server's state. The solution is to describe the external dependency with a trait and pass the implementation in from outside. In the real program that's the real clock and an SMTP client; in a test, stand-in implementations that return the needed time and record the sent emails.

## What you will learn

- Extract external dependencies into traits.
- Choose between a generic parameter and `dyn Trait`.
- Write stand-in implementations for tests without third-party libraries.
- Avoid turning every function into a trait.

## Example: invoice reminders

```rust
use std::cell::RefCell;

#[derive(Debug, Clone, Copy, PartialEq, PartialOrd)]
struct Date(u32); // days since the epoch, for simplicity

trait Clock {
    fn today(&self) -> Date;
}

trait Notifier {
    fn send(&self, to: &str, text: &str) -> Result<(), String>;
}

struct Invoice {
    customer_email: String,
    due: Date,
    paid: bool,
}

struct Reminders<C, N> {
    clock: C,
    notifier: N,
}

impl<C: Clock, N: Notifier> Reminders<C, N> {
    /// Sends reminders for overdue unpaid invoices; returns the number sent.
    fn run(&self, invoices: &[Invoice]) -> usize {
        let today = self.clock.today();
        invoices
            .iter()
            .filter(|i| !i.paid && i.due < today)
            .filter(|i| {
                let days = today.0 - i.due.0;
                self.notifier.send(&i.customer_email, &format!("счёт просрочен на {days} дн.")).is_ok()
            })
            .count()
    }
}

// Stand-in implementations for the test.
struct FixedClock(Date);

impl Clock for FixedClock {
    fn today(&self) -> Date {
        self.0
    }
}

#[derive(Default)]
struct RecordingNotifier {
    sent: RefCell<Vec<(String, String)>>,
}

impl Notifier for RecordingNotifier {
    fn send(&self, to: &str, text: &str) -> Result<(), String> {
        self.sent.borrow_mut().push((to.to_string(), text.to_string()));
        Ok(())
    }
}

let invoices = vec![
    Invoice { customer_email: "a@example.com".into(), due: Date(100), paid: false },
    Invoice { customer_email: "b@example.com".into(), due: Date(100), paid: true },
    Invoice { customer_email: "c@example.com".into(), due: Date(120), paid: false },
];
let service = Reminders { clock: FixedClock(Date(110)), notifier: RecordingNotifier::default() };
let count = service.run(&invoices);

assert_eq!(count, 1);
println!("{:?}", service.notifier.sent.borrow());
```

```output
[("a@example.com", "счёт просрочен на 10 дн.")]
```

In the test the time is fixed, nobody receives emails, and `RecordingNotifier` lets you check who would have been sent what. `RefCell` is needed because `send` takes `&self`: that makes the trait more convenient for real implementations, which are usually thread-safe and don't need `&mut`.

The real implementation of `Clock` is a `struct SystemClock;` with `today()` based on `SystemTime::now()`, and `Notifier` wraps an SMTP client or a mail service's HTTP API.

## A generic parameter or dyn

`Reminders<C, N>` uses generic parameters: calls are resolved at compile time and inlined. The cost is that the type parameters are visible to everyone who stores a `Reminders`, and each combination of implementations is compiled separately.

The alternative is `Box<dyn Clock>` or `Arc<dyn Notifier + Send + Sync>`:

<!-- editorial: ignore-reason the fragment shows only the declaration and uses the traits from the previous example -->

```rust,ignore
struct Reminders {
    clock: Box<dyn Clock>,
    notifier: Arc<dyn Notifier + Send + Sync>,
}
```

A dynamic call costs one indirection, which is insignificant for sending emails or database queries. In exchange, the type is simpler, and the implementation can be chosen at run time from configuration. Generics are chosen for hot code, `dyn` for application-level dependencies where simple signatures matter more.

## Where to draw the line

A trait is needed where code touches the outside world: time, random numbers, the file system, the network, the database, environment variables. Pure functions (tax calculation, format parsing) are tested directly, without traits.

Define the trait from the user's side, with only the methods it needs. A `UserRepository` trait with twenty methods forces every stand-in implementation to write twenty stubs; `trait FindUser { fn find(&self, id: UserId) -> ... }` needs one.

For large traits there's the `mockall` crate, which generates stand-in implementations that verify expected calls. But if a test needs a complex mock, that's often a sign the trait is too broad.

## Common mistakes

Creating a trait for every type "for the future". A trait with a single implementation and no tests that substitute it only adds code.

Calling `SystemTime::now()` or `rand::random()` directly in business logic. The test becomes dependent on time and randomness and fails now and then.

Substituting in tests what can be used for real. A temporary directory via `tempfile` is more reliable than a fake file system, and in-memory SQLite is often better than a database mock.

## Exercises

1. Add a check to `Reminders` that no more than one reminder per invoice is sent per day. This needs storage for sent reminders, also behind a trait.
2. Make a `FailingNotifier` that returns an error for a particular address, and check that `run` counts only successful sends.
3. Rewrite `Reminders` with `Box<dyn Clock>` and `Box<dyn Notifier>` and compare how the signatures and the test changed.

## Sources

- [The Rust Programming Language, 10.2. Traits](https://doc.rust-lang.org/book/ch10-02-traits.html)
- [The Rust Programming Language, 18.2. Using Trait Objects](https://doc.rust-lang.org/book/ch18-02-trait-objects.html)
- [The Rust Programming Language, 15.5. RefCell and the Interior Mutability Pattern](https://doc.rust-lang.org/book/ch15-05-interior-mutability.html)
- [mockall crate documentation](https://docs.rs/mockall)
