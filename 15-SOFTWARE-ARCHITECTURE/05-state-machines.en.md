---
id: state-machines
type: lesson
title: "State machines with types"
level: advanced
status: review
prerequisites: [enums, pattern-matching, phantom-and-typestate]
edition: 2024
source_hash: "f79d95f828c0"
---

# State machines with types

An order is created, paid, shipped and delivered; it can be cancelled, but not after shipping. Such rules form a finite state machine: a set of states and the allowed transitions between them. If the state is kept in a `status: String` field and flags like `is_paid` and `is_shipped`, the rules spread across `if` checks in different places, and sooner or later a shipped unpaid order appears. In Rust a state machine is conveniently expressed as an enum, and in some cases with the types themselves.

## What you will learn

- Describe states with an enum where each state has its own data.
- Collect all transitions into one function with a `match` on the "state, event" pair.
- Choose between an enum and typestate.
- Store and restore a state machine's state.

## An enum of states

```rust
#[derive(Debug, Clone, PartialEq)]
enum Order {
    Created { items: Vec<String> },
    Paid { items: Vec<String>, payment_id: String },
    Shipped { tracking: String },
    Delivered,
    Cancelled { reason: String },
}

#[derive(Debug)]
enum Event {
    Pay { payment_id: String },
    Ship { tracking: String },
    Deliver,
    Cancel { reason: String },
}

#[derive(Debug)]
struct InvalidTransition {
    from: &'static str,
    event: &'static str,
}

impl Order {
    fn name(&self) -> &'static str {
        match self {
            Order::Created { .. } => "Created",
            Order::Paid { .. } => "Paid",
            Order::Shipped { .. } => "Shipped",
            Order::Delivered => "Delivered",
            Order::Cancelled { .. } => "Cancelled",
        }
    }

    fn apply(self, event: Event) -> Result<Order, InvalidTransition> {
        use Event::*;
        match (self, event) {
            (Order::Created { items }, Pay { payment_id }) => Ok(Order::Paid { items, payment_id }),
            (Order::Paid { .. }, Ship { tracking }) => Ok(Order::Shipped { tracking }),
            (Order::Shipped { .. }, Deliver) => Ok(Order::Delivered),
            (Order::Created { .. } | Order::Paid { .. }, Cancel { reason }) => {
                Ok(Order::Cancelled { reason })
            }
            (state, event) => Err(InvalidTransition {
                from: state.name(),
                event: match event {
                    Pay { .. } => "Pay",
                    Ship { .. } => "Ship",
                    Deliver => "Deliver",
                    Cancel { .. } => "Cancel",
                },
            }),
        }
    }
}

let order = Order::Created { items: vec!["книга".into()] };
let order = order.apply(Event::Pay { payment_id: "pay_42".into() }).unwrap();
println!("{order:?}");
let order = order.apply(Event::Ship { tracking: "RU123".into() }).unwrap();
println!("{}", order.name());
println!("{:?}", order.clone().apply(Event::Cancel { reason: "передумал".into() }));
println!("{:?}", order.apply(Event::Deliver).map(|o| o.name()));
```

```output
Paid { items: ["книга"], payment_id: "pay_42" }
Shipped
Err(InvalidTransition { from: "Shipped", event: "Cancel" })
Ok("Delivered")
```

What this form gives you:

- Data is tied to the state. `payment_id` exists only on a paid order, `tracking` only on a shipped one. It's impossible to get a tracking number from an unpaid order.
- All the rules are in one `match`. To find out whether a shipped order can be cancelled, it's enough to read one function.
- `apply` takes `self` by value and returns the new state. The old state can't be used after the transition: the compiler checks that.
- The last arm `(state, event)` catches all forbidden transitions. If you add a new state but forget its allowed transitions, it lands in this arm; so every new state should come with a test.

## Typestate and when it's better

In the lesson [PhantomData and typestate](../08-ADVANCED-FEATURES/10-phantom-and-typestate.en.md), the state was a type parameter: `Order<Paid>` has a `ship` method, and `Order<Created>` doesn't. An invalid transition is then caught at compile time, not at run time.

| | Enum | Typestate |
|---|---|---|
| When a transition error shows up | At run time, `Result` | At compile time |
| State from a database or the network | Natural: parse into a variant | Awkward: the type isn't known in advance |
| A collection of objects in different states | `Vec<Order>` | Needs an `enum` on top or `dyn` |
| Suits | Business entities, protocols with external events | Builders, protocols within one piece of code |

In practice, business objects that are stored in a database and change in response to external events are almost always described with an enum. Typestate is good when the code itself defines the sequence of steps: a request builder, a protocol handshake, working with a file as "open, write, close".

## Storage

An enum with `#[derive(Serialize, Deserialize)]` from `serde` is saved to JSON or a database as a whole. Often the database stores the state name separately (for indexes and queries like "all paid orders") and the data. Then reading from the database must check that the data matches the state and return an error if the database holds a "Shipped" without a tracking number.

For auditing, it's convenient to store not the state but the sequence of events: the current state is obtained by applying `apply` to all events in order. That's the basis of the event sourcing approach.

## Common mistakes

Storing the state in several boolean fields. Four flags give sixteen combinations, of which five are valid, and nothing prevents the rest from appearing.

Making `apply(&mut self)` and changing `self.status` in place. The object can be left in an intermediate state if an error happens between field updates.

Writing a `_ => Ok(self)` arm in the `match` for "unimportant" events. An event that shouldn't have arrived is silently lost; it's better to return an error and decide what to do with it at a higher level.

## Exercises

1. Add a `Refunded` state that can be reached from `Delivered` via a `Refund { amount }` event, plus a test for the transition.
2. Write a function `replay(events: Vec<Event>) -> Result<Order, InvalidTransition>` that builds the state from an initial `Created` and a list of events.
3. Describe a traffic light state machine with a timer using typestate and using an enum. Which variant is more convenient if the switching time comes from configuration?

## Sources

- [The Rust Programming Language, 6. Enums and Pattern Matching](https://doc.rust-lang.org/book/ch06-00-enums.html)
- [The Rust Programming Language, 18.3. Implementing an Object-Oriented Design Pattern](https://doc.rust-lang.org/book/ch18-03-oo-design-patterns.html)
- [The Rust Reference: Match expressions](https://doc.rust-lang.org/reference/expressions/match-expr.html)
