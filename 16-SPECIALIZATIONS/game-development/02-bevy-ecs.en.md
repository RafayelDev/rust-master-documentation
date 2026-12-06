---
id: bevy-ecs
type: lesson
title: "ECS with Bevy"
level: intermediate
status: review
prerequisites: [game-loop, data-oriented-design, traits]
edition: 2024
source_hash: "1dcecb194c56"
---

# ECS with Bevy

ECS (entity, component, system) is a way to structure a game not through a class hierarchy but through data. An entity is just an identifier. Components are data attached to an entity: position, velocity, health. Systems are functions that process all entities with the required set of components. Bevy is the most popular game engine in Rust, and ECS is its foundation: even the window, the camera and input are built as components and resources.

## What you will learn

- Understand how ECS stores data and why it's fast.
- Describe components, resources and systems in Bevy.
- Select entities with queries and filters.
- Create and remove entities through `Commands`.

## ECS without an engine

To see the idea without the engine's magic, here's a tiny "world" where each component type is stored in its own vector:

```rust
#[derive(Clone, Copy, Debug)]
struct Position(f32, f32);
#[derive(Clone, Copy, Debug)]
struct Velocity(f32, f32);

#[derive(Default)]
struct World {
    positions: Vec<Option<Position>>,
    velocities: Vec<Option<Velocity>>,
    names: Vec<&'static str>,
}

impl World {
    fn spawn(&mut self, name: &'static str, p: Position, v: Option<Velocity>) -> usize {
        self.names.push(name);
        self.positions.push(Some(p));
        self.velocities.push(v);
        self.names.len() - 1 // an entity is an index
    }
}

/// A system: moves everything that has both Position and Velocity.
fn movement(world: &mut World, dt: f32) {
    for (pos, vel) in world.positions.iter_mut().zip(&world.velocities) {
        if let (Some(p), Some(v)) = (pos.as_mut(), vel) {
            p.0 += v.0 * dt;
            p.1 += v.1 * dt;
        }
    }
}

let mut world = World::default();
world.spawn("игрок", Position(0.0, 0.0), Some(Velocity(2.0, 0.0)));
world.spawn("дерево", Position(5.0, 1.0), None);
world.spawn("пуля", Position(0.0, 0.0), Some(Velocity(0.0, 10.0)));

movement(&mut world, 0.5);
for (i, name) in world.names.iter().enumerate() {
    println!("{name}: {:?}", world.positions[i].unwrap());
}
```

```output
игрок: Position(1.0, 0.0)
дерево: Position(5.0, 1.0)
пуля: Position(0.0, 5.0)
```

The `movement` system knows nothing about players and bullets, only about components. It skips the tree, which has no velocity. Adding "wind" means writing another system, not changing classes. Bevy works the same way but stores components in archetypes: entities with the same set of components live in shared dense tables, and a query walks them without `Option` checks. That's the struct of arrays from the performance chapter.

## The same with Bevy

```toml
[dependencies]
bevy = "0.16"
```

<!-- editorial: ignore-reason needs the bevy crate and a graphical environment; the example is written for Bevy 0.16, and some names may change in later versions -->

```rust,ignore
use bevy::prelude::*;

#[derive(Component)]
struct Velocity(Vec2);

#[derive(Component)]
struct Player;

#[derive(Resource)]
struct Score(u32);

fn setup(mut commands: Commands) {
    commands.spawn(Camera2d);
    commands.spawn((
        Player,
        Sprite::from_color(Color::srgb(0.2, 0.6, 1.0), Vec2::splat(32.0)),
        Transform::from_xyz(0.0, 0.0, 0.0),
        Velocity(Vec2::ZERO),
    ));
}

fn player_input(keys: Res<ButtonInput<KeyCode>>, mut q: Query<&mut Velocity, With<Player>>) {
    let mut dir = Vec2::ZERO;
    if keys.pressed(KeyCode::ArrowLeft) { dir.x -= 1.0; }
    if keys.pressed(KeyCode::ArrowRight) { dir.x += 1.0; }
    for mut v in &mut q {
        v.0 = dir * 200.0;
    }
}

fn movement(time: Res<Time>, mut q: Query<(&mut Transform, &Velocity)>) {
    for (mut t, v) in &mut q {
        t.translation += v.0.extend(0.0) * time.delta_secs();
    }
}

fn main() {
    App::new()
        .add_plugins(DefaultPlugins)
        .insert_resource(Score(0))
        .add_systems(Startup, setup)
        .add_systems(Update, (player_input, movement).chain())
        .run();
}
```

What's happening here:

- `#[derive(Component)]` and `#[derive(Resource)]` declare data. A component belongs to an entity; a resource exists once for the whole world (the score, settings, time).
- A system is an ordinary function. Bevy looks at its parameter types (`Res<Time>`, `Query<...>`, `Commands`) and passes in what's needed. From the same types it figures out which systems read and write the same data, and runs independent systems in parallel.
- `Query<&mut Velocity, With<Player>>` means all velocities of entities that have a `Player` component. The `With`, `Without`, `Changed` and `Added` filters narrow the selection.
- `Commands` defers creating and removing entities until a sync point: the set of entities can't change while a query is being iterated.
- `.chain()` sets the order: input is handled before movement. Without it, system order isn't guaranteed.

## Game state and schedules

Besides `Startup` and `Update` there's `FixedUpdate` for fixed-step physics (the game loop lesson). States (`States`: menu, game, pause) turn groups of systems on and off with `run_if(in_state(...))`. Events let systems communicate without direct dependencies: the collision system reports a "hit", and the sound and score systems react to it.

## Common mistakes

Keeping everything about an entity in one component (`struct Player { pos, vel, hp, inventory, ... }`). Systems that need only the position still lock the whole component, and parallelism disappears. Split data into small components.

Relying on system order without `.chain()`, `.before()` or `.after()`. Everything works today, and after adding a new system the order changes.

Upgrading the Bevy dependency without reading the migration guide. The engine is evolving actively, and names and APIs change between versions.

## Exercises

1. Add a `Health` component to the engine-free example and a system that removes entities with zero health.
2. In the Bevy example, add shooting on the space bar: a new entity with an upward `Velocity` that's removed once it leaves the screen.
3. Move movement into `FixedUpdate` and compare the behavior with a capped frame rate.

## Sources

- [Bevy: Quick Start](https://bevy.org/learn/quick-start/introduction/)
- [bevy crate documentation](https://docs.rs/bevy)
- [Bevy examples](https://github.com/bevyengine/bevy/tree/main/examples)
- [Bevy migration guides](https://bevy.org/learn/migration-guides/introduction/)
