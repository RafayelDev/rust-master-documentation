---
id: rendering-with-wgpu
type: lesson
title: "Графика с wgpu"
level: advanced
status: review
prerequisites: [game-loop, memory-layout, async-basics]
edition: 2024
---

# Графика с wgpu

wgpu — библиотека для работы с GPU, которая реализует API WebGPU поверх Vulkan, Metal, DirectX 12 и OpenGL, а в браузере — поверх самого WebGPU. Один и тот же код рисует на Windows, macOS, Linux и в вебе. На wgpu построены рендереры Bevy и многих других проектов. В этом уроке вы выведете треугольник и поймёте, из каких объектов состоит любой кадр.

## Что вы узнаете

- Различать адаптер, устройство, очередь и поверхность.
- Готовить данные вершин так, чтобы GPU прочитал их правильно.
- Писать простой шейдер на WGSL.
- Собирать конвейер рендеринга и кадр из прохода рендеринга.

## Как устроен кадр

CPU и GPU работают параллельно и общаются через команды. Программа на CPU записывает команды в буфер команд («скопируй эти данные», «нарисуй три вершины этим конвейером») и отправляет его в очередь. GPU выполняет их позже. Поэтому в wgpu почти нет вызовов, которые рисуют сразу: вы описываете работу, а потом отдаёте её целиком.

Основные объекты:

| Объект | Что это |
|---|---|
| `Instance` | Точка входа: выбирает бэкенд (Vulkan, Metal, DX12, GL) |
| `Adapter` | Конкретная видеокарта или программный рендерер |
| `Device` | Логическое соединение с адаптером: создаёт буферы, текстуры, конвейеры |
| `Queue` | Принимает буферы команд и записи в буферы |
| `Surface` | Окно, в которое выводится кадр |
| `RenderPipeline` | Шейдеры плюс описание формата вершин и способа смешивания цветов |

## Данные вершин

GPU читает вершинный буфер как байты. Раскладку этих байтов вы описываете сами, и она должна совпадать с тем, как Rust разместил структуру в памяти. Без `#[repr(C)]` компилятор вправе переставить поля, поэтому для данных, уходящих на GPU, он обязателен:

```rust
use std::mem::{offset_of, size_of, size_of_val};

#[repr(C)]
#[derive(Clone, Copy, Debug)]
struct Vertex {
    position: [f32; 3],
    color: [f32; 3],
}

const TRIANGLE: [Vertex; 3] = [
    Vertex { position: [-0.5, -0.5, 0.0], color: [1.0, 0.0, 0.0] },
    Vertex { position: [0.5, -0.5, 0.0], color: [0.0, 1.0, 0.0] },
    Vertex { position: [0.0, 0.5, 0.0], color: [0.0, 0.0, 1.0] },
];

fn as_bytes(vertices: &[Vertex]) -> &[u8] {
    // SAFETY: Vertex — #[repr(C)] из шести f32, без промежутков между полями,
    // любой байт f32 можно читать как u8, а длина взята из size_of_val.
    unsafe { std::slice::from_raw_parts(vertices.as_ptr().cast::<u8>(), size_of_val(vertices)) }
}

fn main() {
    println!("размер вершины: {} байт", size_of::<Vertex>());
    println!("смещение color: {} байт", offset_of!(Vertex, color));
    let bytes = as_bytes(&TRIANGLE);
    println!("буфер: {} байт", bytes.len());
    println!("первые 4 байта: {:02x?}", &bytes[..4]);
}
```

```output
размер вершины: 24 байт
смещение color: 12 байт
буфер: 72 байт
первые 4 байта: [00, 00, 00, bf]
```

Число −0,5 в формате f32 записывается как `0xBF000000`, и на little-endian машине старший байт идёт последним. Размер вершины (24) и смещение цвета (12) вы передадите в wgpu в описании буфера. В реальном проекте вместо ручного `unsafe` используют крейт `bytemuck`: `#[derive(Pod, Zeroable)]` проверяет при компиляции, что в структуре нет промежутков, и даёт безопасный `bytemuck::cast_slice`.

## Шейдер на WGSL

Шейдеры для wgpu пишут на WGSL. Вершинный шейдер вызывается для каждой вершины и возвращает её положение на экране, фрагментный — для каждого пикселя треугольника и возвращает цвет:

```wgsl
struct VertexInput {
    @location(0) position: vec3<f32>,
    @location(1) color: vec3<f32>,
};

struct VertexOutput {
    @builtin(position) clip_position: vec4<f32>,
    @location(0) color: vec3<f32>,
};

@vertex
fn vs_main(in: VertexInput) -> VertexOutput {
    var out: VertexOutput;
    out.clip_position = vec4<f32>(in.position, 1.0);
    out.color = in.color;
    return out;
}

@fragment
fn fs_main(in: VertexOutput) -> @location(0) vec4<f32> {
    return vec4<f32>(in.color, 1.0);
}
```

`@location(0)` и `@location(1)` связывают входы шейдера с атрибутами вершинного буфера. Цвет между вершинами интерполируется, поэтому треугольник получится градиентным.

## Конвейер и кадр

<!-- editorial: ignore-reason нужны крейты wgpu, winit и pollster, а также видеокарта или программный рендерер; код показывает ключевые вызовы, а не программу целиком, и написан для wgpu 27 -->

```rust,ignore
// Инициализация: один раз при старте.
let instance = wgpu::Instance::default();
let surface = instance.create_surface(window.clone())?;
let adapter = instance
    .request_adapter(&wgpu::RequestAdapterOptions {
        compatible_surface: Some(&surface),
        ..Default::default()
    })
    .await?;
let (device, queue) = adapter.request_device(&wgpu::DeviceDescriptor::default()).await?;

let shader = device.create_shader_module(wgpu::ShaderModuleDescriptor {
    label: Some("triangle"),
    source: wgpu::ShaderSource::Wgsl(include_str!("triangle.wgsl").into()),
});

let vertex_buffer = device.create_buffer_init(&wgpu::util::BufferInitDescriptor {
    label: Some("vertices"),
    contents: bytemuck::cast_slice(&TRIANGLE),
    usage: wgpu::BufferUsages::VERTEX,
});

let layout = wgpu::VertexBufferLayout {
    array_stride: size_of::<Vertex>() as wgpu::BufferAddress, // 24
    step_mode: wgpu::VertexStepMode::Vertex,
    attributes: &wgpu::vertex_attr_array![0 => Float32x3, 1 => Float32x3],
};
// device.create_render_pipeline(...) получает shader, layout и формат поверхности.

// Каждый кадр.
let frame = surface.get_current_texture()?;
let view = frame.texture.create_view(&Default::default());
let mut encoder = device.create_command_encoder(&Default::default());
{
    let mut pass = encoder.begin_render_pass(&wgpu::RenderPassDescriptor {
        color_attachments: &[Some(wgpu::RenderPassColorAttachment {
            view: &view,
            resolve_target: None,
            depth_slice: None,
            ops: wgpu::Operations {
                load: wgpu::LoadOp::Clear(wgpu::Color::BLACK),
                store: wgpu::StoreOp::Store,
            },
        })],
        ..Default::default()
    });
    pass.set_pipeline(&pipeline);
    pass.set_vertex_buffer(0, vertex_buffer.slice(..));
    pass.draw(0..3, 0..1);
}
queue.submit([encoder.finish()]);
frame.present();
```

`vertex_attr_array!` сам вычисляет смещения атрибутов: второй атрибут начнётся с байта 12, как и показал `offset_of!`. Проход рендеринга (`pass`) живёт внутри блока: пока он существует, он заимствует `encoder`, и вызвать `finish` нельзя. Это правило WebGPU, выраженное через заимствования Rust.

Инициализация асинхронная, потому что в браузере запрос адаптера возвращает Promise. В нативной программе её обычно запускают через `pollster::block_on`.

## Типичные ошибки

Забыть `#[repr(C)]` у структуры вершины. Код компилируется, а на экране мусор, потому что поля лежат не там, где их ищет шейдер.

Не обработать изменение размера окна. После изменения окна поверхность нужно переконфигурировать (`surface.configure`) с новыми шириной и высотой, иначе `get_current_texture` вернёт ошибку.

Создавать буферы и конвейеры в каждом кадре. Это дорогие операции. Создайте их один раз, а в кадре только обновляйте данные через `queue.write_buffer`.

Копировать код из примера для другой версии wgpu. API меняется от версии к версии: сверяйтесь с `CHANGELOG.md` крейта и примерами из репозитория именно для своей версии.

## Упражнения

1. Измените пример с `Vertex`, добавив поле `uv: [f32; 2]`. Каким станет размер вершины и смещение `uv`? Проверьте `offset_of!`.
2. Добавьте в шейдер uniform-буфер со временем и вращайте треугольник.
3. Нарисуйте квадрат из двух треугольников через индексный буфер (`set_index_buffer`, `draw_indexed`).

## Источники

- [Документация крейта wgpu](https://docs.rs/wgpu)
- [Learn Wgpu](https://sotrh.github.io/learn-wgpu/)
- [WebGPU Shading Language (WGSL)](https://www.w3.org/TR/WGSL/)
- [Примеры wgpu](https://github.com/gfx-rs/wgpu/tree/trunk/examples)
- [Справочник Rust: представление типов](https://doc.rust-lang.org/reference/type-layout.html)
