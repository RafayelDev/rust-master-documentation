---
id: rendering-with-wgpu
type: lesson
title: "Graphics with wgpu"
level: advanced
status: review
prerequisites: [game-loop, memory-layout, async-basics]
edition: 2024
source_hash: "a3988d3cca03"
---

# Graphics with wgpu

wgpu is a GPU library that implements the WebGPU API on top of Vulkan, Metal, DirectX 12 and OpenGL, and in the browser on top of WebGPU itself. The same code draws on Windows, macOS, Linux and the web. The renderers of Bevy and many other projects are built on wgpu. In this lesson you'll put a triangle on screen and see which objects make up any frame.

## What you will learn

- Tell apart the adapter, device, queue and surface.
- Prepare vertex data so the GPU reads it correctly.
- Write a simple shader in WGSL.
- Build a render pipeline and a frame from a render pass.

## How a frame works

The CPU and GPU run in parallel and communicate through commands. The program on the CPU records commands into a command buffer ("copy this data", "draw three vertices with this pipeline") and submits it to a queue. Execution happens later, on the GPU side. That's why wgpu has almost no calls that draw immediately: you describe the work and then hand it over as a whole.

The main objects:

| Object | What it is |
|---|---|
| `Instance` | The entry point: picks the backend (Vulkan, Metal, DX12, GL) |
| `Adapter` | A specific graphics card or software renderer |
| `Device` | A logical connection to the adapter: creates buffers, textures, pipelines |
| `Queue` | Accepts command buffers and buffer writes |
| `Surface` | The window the frame is presented to |
| `RenderPipeline` | Shaders plus a description of the vertex format and color blending |

## Vertex data

The GPU reads a vertex buffer as bytes. You describe the layout of those bytes yourself, and it must match how Rust placed the struct in memory. Without `#[repr(C)]` the compiler is free to reorder fields, so it's mandatory for data going to the GPU:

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
    // SAFETY: Vertex is #[repr(C)] of six f32 with no gaps between fields,
    // any f32 byte can be read as u8, and the length comes from size_of_val.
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

The number −0.5 as f32 is `0xBF000000`, and on a little-endian machine the high byte comes last. You'll pass the vertex size (24) and the color offset (12) to wgpu in the buffer description. In a real project, instead of manual `unsafe`, use the `bytemuck` crate: `#[derive(Pod, Zeroable)]` checks at compile time that the struct has no gaps and gives you a safe `bytemuck::cast_slice`.

## A WGSL shader

Shaders for wgpu are written in WGSL. The vertex shader runs for each vertex and returns its position on screen; the fragment shader runs for each pixel of the triangle and returns a color:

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

`@location(0)` and `@location(1)` connect shader inputs to vertex buffer attributes. Color is interpolated between vertices, so the triangle comes out as a gradient.

## The pipeline and the frame

<!-- editorial: ignore-reason needs the wgpu, winit and pollster crates plus a graphics card or software renderer; the code shows the key calls rather than a whole program, and is written for wgpu 27 -->

```rust,ignore
// Initialization: once at startup.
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
// device.create_render_pipeline(...) takes the shader, the layout and the surface format.

// Every frame.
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

`vertex_attr_array!` computes attribute offsets itself: the second attribute starts at byte 12, just as `offset_of!` showed. The render pass (`pass`) lives inside a block: while it exists it borrows `encoder`, and you can't call `finish`. That's a WebGPU rule expressed through Rust borrowing.

Initialization is asynchronous because in the browser requesting an adapter returns a Promise. In a native program it's usually run with `pollster::block_on`.

## Common mistakes

Forgetting `#[repr(C)]` on the vertex struct. The code compiles, and the screen shows garbage because fields aren't where the shader looks for them.

Not handling window resizes. After the window changes, the surface must be reconfigured (`surface.configure`) with the new width and height, or `get_current_texture` returns an error.

Creating buffers and pipelines every frame. These are expensive operations. Create them once, and in the frame only update data through `queue.write_buffer`.

Copying code from an example for a different wgpu version. The API changes from version to version: check the crate's `CHANGELOG.md` and the repository examples for your exact version.

## Exercises

1. Change the `Vertex` example by adding a `uv: [f32; 2]` field. What will the vertex size and the `uv` offset be? Check with `offset_of!`.
2. Add a uniform buffer with the time to the shader and rotate the triangle.
3. Draw a square from two triangles using an index buffer (`set_index_buffer`, `draw_indexed`).

## Sources

- [wgpu crate documentation](https://docs.rs/wgpu)
- [Learn Wgpu](https://sotrh.github.io/learn-wgpu/)
- [WebGPU Shading Language (WGSL)](https://www.w3.org/TR/WGSL/)
- [wgpu examples](https://github.com/gfx-rs/wgpu/tree/trunk/examples)
- [The Rust Reference: type layout](https://doc.rust-lang.org/reference/type-layout.html)
