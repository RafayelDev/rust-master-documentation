---
id: game-loop
type: lesson
title: "The game loop and frame time"
level: intermediate
status: review
prerequisites: [structs, traits, data-oriented-design]
edition: 2024
source_hash: "20534d821569"
---

# The game loop and frame time

A game is a program that repeats the same thing dozens of times a second: read input, update the world, draw a frame. The main question of this loop is how to handle time. If you move a character 5 pixels per frame, on a 144 Hz monitor it runs twice as fast as on 60 Hz. If you multiply velocity by frame time, physics starts behaving differently at different frame rates. The standard solution is a fixed simulation step, and this lesson works through it with an example that uses no engine.

## What you will learn

- Separate world updates from rendering.
- Implement a fixed step with a time accumulator.
- Interpolate position between steps for a smooth picture.
- Guard against the "spiral of death" when the simulation can't keep up.

## A variable step and its problems

The simplest loop passes the elapsed time `dt` to the update:

```text
loop {
    let dt = now - last; last = now;
    update(dt);   // position += velocity * dt
    render();
}
```

This works for uniform motion. But with acceleration, collisions and springs, the result depends on the step size: a jump at 30 frames per second reaches a different height than at 144, and after a half-second hiccup an object can fly through a wall. A networked game or replaying a recording also requires the simulation to give the same result for the same input.

## A fixed step

```rust
const STEP: f64 = 1.0 / 64.0; // 64 updates per second, like FixedUpdate in Bevy
const MAX_FRAME: f64 = 0.25; // don't catch up more than a quarter second

#[derive(Clone, Copy, Debug)]
struct Body {
    y: f64,
    vy: f64,
}

fn update(b: &mut Body) {
    const G: f64 = -9.81;
    b.vy += G * STEP;
    b.y += b.vy * STEP;
    if b.y < 0.0 {
        b.y = 0.0;
        b.vy = -b.vy * 0.5; // bounce with energy loss
    }
}

fn lerp(a: f64, b: f64, t: f64) -> f64 {
    a + (b - a) * t
}

/// Runs the loop with the given frame durations and returns the number of simulation steps.
fn run(frame_times: &[f64]) -> (u32, Body, f64) {
    let mut body = Body { y: 10.0, vy: 0.0 };
    let mut previous = body;
    let mut accumulator = 0.0;
    let mut steps = 0;
    let mut drawn_y = body.y;

    for &frame in frame_times {
        accumulator += frame.min(MAX_FRAME);
        while accumulator >= STEP {
            previous = body;
            update(&mut body);
            accumulator -= STEP;
            steps += 1;
        }
        let alpha = accumulator / STEP; // fraction of the next step
        drawn_y = lerp(previous.y, body.y, alpha);
    }
    (steps, body, drawn_y)
}

// One second at 128 and at 32 frames per second, plus a hiccup frame.
let fast = vec![1.0 / 128.0; 128];
let slow = vec![1.0 / 32.0; 32];
let (s1, b1, _) = run(&fast);
let (s2, b2, _) = run(&slow);
println!("128 к/с: {s1} шагов, y = {:.4}", b1.y);
println!(" 32 к/с: {s2} шагов, y = {:.4}", b2.y);

let (s3, _, _) = run(&[2.0]);
println!("подвисание на 2 с: {s3} шагов");
```

```output
128 к/с: 64 шагов, y = 5.0184
 32 к/с: 64 шагов, y = 5.0184
подвисание на 2 с: 16 шагов
```

Frame time is added to the accumulator, and the simulation takes as many fixed-length steps as fit into it. At both 128 and 32 frames per second, the same number of steps runs per second, and the state matches bit for bit: it depends only on the number of steps, not on the frame rate. The remainder in the accumulator isn't lost but carries over to the next frame.

The frame durations in the example are powers of two so that the `f64` sum comes out exact. With a duration of 1/144 of a second, the sum of 144 frames comes out slightly below 1 due to rounding, and one fewer step runs in that second. That's not a bug: the missing step runs in the next frame. In a real game, time comes from `Instant` as a `Duration`, that is, in whole nanoseconds.

## Interpolation

At 144 frames per second and 60 simulation steps, most frames contain no new step. If you draw `body.y` as is, the motion stutters. So you draw an intermediate position between the previous and current state: `alpha = accumulator / STEP` tells how much of the next step real time has already "lived through". The picture lags the simulation by less than one step, but the motion is smooth.

## The spiral of death

If one simulation step takes longer than `STEP`, the accumulator grows faster than it's consumed: each frame needs more steps, and the game freezes. `MAX_FRAME` caps the time added: after a 2-second hiccup, 16 steps (a quarter of a second) run, not 128. The game slows down for a moment but doesn't enter an endless catch-up loop.

## In engines

Bevy, Godot and Unity use the same scheme: in Bevy the `FixedUpdate` schedule runs with a fixed step (64 times a second by default), and `Update` once per frame. Physics, game logic and network synchronization go into the fixed step; UI animation, the camera and effects go into the per-frame update.

## Common mistakes

Moving objects by a constant amount per frame without accounting for time. The game speed depends on the monitor's refresh rate.

Using a variable step for physics. Jumps and collisions behave differently on different machines.

Not capping the accumulator. After minimizing the window or hitting a breakpoint in the debugger, the game tries to run thousands of steps at once.

## Exercises

1. Add horizontal movement and a wall collision to the example and check that the result is the same at 32, 64 and 128 frames per second.
2. Replace `f64` with `f32` and compare the states after 10,000 steps at different frame rates. Explain whether they match.
3. Make `update` slow (an empty loop for 20 ms) and see how `MAX_FRAME` keeps the program from freezing.

## Sources

- [Glenn Fiedler: Fix Your Timestep!](https://gafferongames.com/post/fix_your_timestep/)
- [Robert Nystrom: Game Programming Patterns, Game Loop](https://gameprogrammingpatterns.com/game-loop.html)
- [std::time::Instant](https://doc.rust-lang.org/std/time/struct.Instant.html)
- [Bevy: FixedUpdate](https://docs.rs/bevy/latest/bevy/app/struct.FixedUpdate.html)
