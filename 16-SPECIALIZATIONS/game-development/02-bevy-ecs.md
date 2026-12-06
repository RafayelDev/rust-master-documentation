---
id: bevy-ecs
type: lesson
title: "ECS на Bevy"
level: intermediate
status: review
prerequisites: [game-loop, data-oriented-design, traits]
edition: 2024
---

# ECS на Bevy

ECS (entity, component, system) — способ устроить игру не через иерархию классов, а через данные. Сущность — просто идентификатор. Компоненты — данные, прикреплённые к сущности: положение, скорость, здоровье. Системы — функции, которые обрабатывают все сущности с нужным набором компонентов. Bevy — самый популярный игровой движок на Rust, и ECS — его основа: даже окно, камера и ввод устроены как компоненты и ресурсы.

## Что вы узнаете

- Понимать, как ECS хранит данные и почему это быстро.
- Описывать компоненты, ресурсы и системы в Bevy.
- Выбирать сущности запросами с фильтрами.
- Создавать и удалять сущности через `Commands`.

## ECS без движка

Чтобы увидеть идею без магии движка, вот крошечный «мир», где каждый тип компонента хранится в своём векторе:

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
        self.names.len() - 1 // сущность — это индекс
    }
}

/// Система: двигает всё, у чего есть и Position, и Velocity.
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

Система `movement` не знает про игроков и пули, только про компоненты. Дерево без скорости она пропускает. Добавить «ветер» — значит написать ещё одну систему, а не менять классы. Bevy устроен так же, но хранит компоненты в архетипах: сущности с одинаковым набором компонентов лежат в общих плотных таблицах, и запрос проходит по ним без проверок `Option`. Это структура массивов из главы о производительности.

## То же на Bevy

```toml
[dependencies]
bevy = "0.16"
```

<!-- editorial: ignore-reason нужен крейт bevy и графическое окружение; пример написан для Bevy 0.16, в следующих версиях часть имён может измениться -->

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

Что здесь происходит:

- `#[derive(Component)]` и `#[derive(Resource)]` объявляют данные. Компонент принадлежит сущности, ресурс существует в одном экземпляре на весь мир (счёт, настройки, время).
- Система — обычная функция. Bevy смотрит на типы её параметров (`Res<Time>`, `Query<...>`, `Commands`) и передаёт нужное. По тем же типам он понимает, какие системы читают и пишут одни данные, и запускает независимые системы параллельно.
- `Query<&mut Velocity, With<Player>>` — все скорости сущностей с компонентом `Player`. Фильтры `With`, `Without`, `Changed`, `Added` сужают выборку.
- `Commands` откладывает создание и удаление сущностей до точки синхронизации: менять набор сущностей во время обхода запроса нельзя.
- `.chain()` задаёт порядок: ввод обрабатывается до движения. Без него порядок систем не гарантирован.

## Состояние игры и расписания

Кроме `Startup` и `Update` есть `FixedUpdate` для физики с фиксированным шагом (урок про игровой цикл). Состояния (`States`: меню, игра, пауза) включают и выключают группы систем через `run_if(in_state(...))`. События позволяют системам общаться без прямых зависимостей: система столкновений сообщает «попадание», а системы звука и счёта на него реагируют.

## Типичные ошибки

Хранить в одном компоненте всё о сущности (`struct Player { pos, vel, hp, inventory, ... }`). Системы, которым нужна только позиция, всё равно блокируют весь компонент, и параллельность пропадает. Делите данные на мелкие компоненты.

Полагаться на порядок систем без `.chain()`, `.before()` или `.after()`. Сегодня всё работает, а после добавления новой системы порядок меняется.

Обновлять зависимость Bevy без чтения руководства по миграции. Движок активно развивается, и между версиями меняются имена и API.

## Упражнения

1. Добавьте в пример без движка компонент `Health` и систему, которая удаляет сущности с нулевым здоровьем.
2. В примере на Bevy добавьте выстрел по пробелу: новая сущность с `Velocity` вверх, которая удаляется, выйдя за экран.
3. Перенесите движение в `FixedUpdate` и сравните поведение при ограничении частоты кадров.

## Источники

- [Bevy: Quick Start](https://bevy.org/learn/quick-start/introduction/)
- [Документация крейта bevy](https://docs.rs/bevy)
- [Bevy examples](https://github.com/bevyengine/bevy/tree/main/examples)
- [Bevy migration guides](https://bevy.org/learn/migration-guides/introduction/)
