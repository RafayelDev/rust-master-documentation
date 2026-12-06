---
id: incremental-migration
type: lesson
title: "Migrating a codebase to Rust incrementally"
level: advanced
status: review
prerequisites: [rewriting-hot-paths, rust-from-other-languages, traits-for-testability]
edition: 2024
source_hash: "8aeeab746fe7"
---

# Migrating a codebase to Rust incrementally

Rewriting a large system from scratch and switching over in one day is where projects fail most often. While the new version is being written, the old one keeps changing, and all the behavioral differences surface on switchover day. It's more reliable to move the system piece by piece, shipping a working program every time. This lesson describes how to choose the order, where to draw the boundaries, and how to check each piece under real load.

## What you will learn

- Apply the "strangler fig" approach: the new system gradually takes over the functions of the old one.
- Choose the first components to migrate.
- Check the new implementation in shadow mode on real data.
- Plan the rollback and the moment to delete the old code.

## The order of migration

Good first candidates:

- An isolated component with a narrow interface: format parsing, calculation, compression, validation. It can be connected through FFI or as a separate process.
- A component where Rust has a clear advantage: compute-heavy code, code with frequent memory bugs in C or C++, a service with strict latency requirements.
- New functionality. It can be written in Rust right away, without rewriting anything old.

Bad first candidates: the core of the system with a hundred dependencies, and code that's actively changing right now. Migrating them means chasing a constantly moving target.

## Boundaries

| Boundary | When it fits |
|---|---|
| A library through FFI (PyO3, napi-rs, C ABI) | A hot section inside a process that needs low call latency |
| A separate service (HTTP, gRPC) | The component already talks over the network or can be split out |
| A proxy in front of the old service | The new service receives all traffic and forwards to the old one what isn't migrated yet |
| A message queue | Event handlers can be replaced one event type at a time |

The strangler fig approach uses a proxy or router: requests for migrated functions go to the new system, the rest go to the old one. Over time the old system's share shrinks to zero.

## Shadow mode

The most reliable way to find differences is to run both implementations on real data, return the old one's result, and record mismatches. Users notice nothing, and you get a list of cases where the new version behaves differently.

```rust
use std::cell::RefCell;

trait PriceCalculator {
    fn total_cents(&self, items: &[(u32, u64)]) -> u64; // (quantity, price in kopecks)
}

/// Old implementation: 10% discount from 10,000 rubles, rounding down.
struct Legacy;
impl PriceCalculator for Legacy {
    fn total_cents(&self, items: &[(u32, u64)]) -> u64 {
        let sum: u64 = items.iter().map(|&(q, p)| q as u64 * p).sum();
        if sum >= 1_000_000 { sum * 9 / 10 } else { sum }
    }
}

/// New implementation: the same logic, rewritten.
struct Rewritten;
impl PriceCalculator for Rewritten {
    fn total_cents(&self, items: &[(u32, u64)]) -> u64 {
        let sum: u64 = items.iter().map(|&(q, p)| q as u64 * p).sum();
        if sum > 1_000_000 { sum - sum / 10 } else { sum }
    }
}

struct Shadow<O, N> {
    old: O,
    new: N,
    mismatches: RefCell<Vec<String>>,
}

impl<O: PriceCalculator, N: PriceCalculator> PriceCalculator for Shadow<O, N> {
    fn total_cents(&self, items: &[(u32, u64)]) -> u64 {
        let expected = self.old.total_cents(items);
        let actual = self.new.total_cents(items);
        if expected != actual {
            self.mismatches
                .borrow_mut()
                .push(format!("{items:?}: старая {expected}, новая {actual}"));
        }
        expected // the user gets the old implementation's result
    }
}

let calc = Shadow { old: Legacy, new: Rewritten, mismatches: RefCell::new(Vec::new()) };
let orders: [&[(u32, u64)]; 4] = [
    &[(1, 50_000)],
    &[(2, 600_000)],
    &[(1, 1_000_000)],
    &[(3, 333_333)],
];
let totals: Vec<u64> = orders.iter().map(|o| calc.total_cents(o)).collect();
println!("{totals:?}");
for m in calc.mismatches.borrow().iter() {
    println!("расхождение: {m}");
}
```

```output
[50000, 1080000, 900000, 999999]
расхождение: [(1, 1000000)]: старая 900000, новая 1000000
```

The new version made a mistake at the boundary: `>` instead of `>=`. Synthetic tests can easily miss such a bug, while shadow mode catches it on the first order of exactly 10,000 rubles. Notice the second difference too: `sum - sum / 10` and `sum * 9 / 10` round differently, but they matched on this data. That's why shadow mode is kept on long enough for a variety of real data to pass through it.

In a production system, mismatches go to logs or metrics rather than a vector. The new implementation is called with a timeout so it doesn't slow down the response, and you make sure it has no side effects: shadow code must not charge money or send emails.

## Switchover and rollback

After shadow mode, the new implementation is enabled as the primary one, but a switch is kept in configuration to bring back the old one without shipping a new release. The switchover is gradual: 1% of requests, then 10%, 50%, 100%, comparing errors and latencies at each step.

The old code is deleted once the new version has run under full load for an agreed period without a rollback. If this step is postponed, the system keeps two implementations, and every change has to be made twice.

## The team

Migration is also about teaching people. Start with a component written by two or three interested developers, agree on a style (formatting, Clippy, error handling) from day one, and review Rust code within the team even while experience is limited. One rule works well: every migrated component comes with tests that compare its behavior with the old one.

## Common mistakes

Rewriting everything at once. A year later the new system still isn't ready, and the old one has changed.

Migrating without measurements. Without before-and-after numbers it's impossible to show the migration was worth anything, and the next component won't get time.

Keeping the old implementation forever "just in case". Maintaining two versions eats the gain from migrating.

## Exercises

1. Choose three candidate components in your system and evaluate each by the criteria from the migration order section.
2. Add a mismatch rate counter and a threshold to `Shadow`: if mismatches exceed 1%, the wrapper stops calling the new implementation.
3. Fix `Rewritten` so there are no mismatches, and find an input on which `sum - sum / 10` and `sum * 9 / 10` give different results.

## Sources

- [Martin Fowler: Strangler Fig Application](https://martinfowler.com/bliki/StranglerFigApplication.html)
- [The PyO3 user guide](https://pyo3.rs/)
- [The Rust Programming Language, 10.2. Traits](https://doc.rust-lang.org/book/ch10-02-traits.html)
- [Rust in the Android platform (Google Security Blog)](https://security.googleblog.com/2021/04/rust-in-android-platform.html)
