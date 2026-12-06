---
id: gpu-computing
type: lesson
title: "GPU computing"
level: advanced
status: review
prerequisites: [rendering-with-wgpu, parallel-patterns, async-basics]
edition: 2024
source_hash: "5534b20edecf"
---

# GPU computing

A graphics card has thousands of simple cores that run the same program over different data. Tasks where a million elements are processed the same way run noticeably faster on it than on the CPU: matrix multiplication, convolutions, particle simulations, image processing. Tasks with branching and dependencies between steps don't get faster on a GPU. In this lesson you'll run a compute shader through wgpu and look at what the trip of data to the graphics card and back costs.

## What you will learn

- Understand the execution model: invocations, workgroups, the grid.
- Write a compute shader in WGSL.
- Send data to the GPU and read the result back through wgpu.
- Estimate whether moving a task to the GPU will pay off.

## The invocation grid

A compute shader is a function the GPU calls many times in parallel. Invocations are grouped into workgroups of a fixed size, for example 64. You launch as many groups as needed to cover the data. Each invocation knows its global index and uses it to pick an element.

The element count rarely divides evenly by the group size, so the extra invocations must do nothing. Here's the same scheme on the CPU, where the "kernel" is a closure:

```rust
const WORKGROUP_SIZE: u32 = 64;

/// Simulating dispatch_workgroups: call kernel for every global index.
fn dispatch(groups: u32, mut kernel: impl FnMut(u32)) {
    for group in 0..groups {
        for local in 0..WORKGROUP_SIZE {
            kernel(group * WORKGROUP_SIZE + local); // global_invocation_id.x
        }
    }
}

fn main() {
    let input: Vec<f32> = (0..1000).map(|i| i as f32).collect();
    let mut output = vec![0.0_f32; input.len()];
    let n = input.len() as u32;

    let groups = n.div_ceil(WORKGROUP_SIZE);
    let mut idle = 0;
    dispatch(groups, |id| {
        if id >= n {
            idle += 1; // without this check we go out of the buffer bounds
            return;
        }
        let x = input[id as usize];
        output[id as usize] = x * x;
    });

    println!("групп: {groups}, вызовов: {}, лишних: {idle}", groups * WORKGROUP_SIZE);
    println!("output[999] = {}", output[999]);
}
```

```output
групп: 16, вызовов: 1024, лишних: 24
output[999] = 998001
```

On the GPU these 1024 invocations run simultaneously, not in a loop. Invocations of one group run on one compute unit and can exchange data through fast group-shared memory (`var<workgroup>`). Invocations from different groups can't communicate except through global buffers between launches.

## The shader

```wgsl
@group(0) @binding(0) var<storage, read> input: array<f32>;
@group(0) @binding(1) var<storage, read_write> output: array<f32>;

@compute @workgroup_size(64)
fn main(@builtin(global_invocation_id) id: vec3<u32>) {
    let i = id.x;
    if (i >= arrayLength(&input)) {
        return;
    }
    output[i] = input[i] * input[i];
}
```

`@group(0) @binding(N)` are the slots where the host attaches buffers. The `i >= arrayLength(&input)` check is the same as in the CPU version. WGSL guarantees that an out-of-bounds access won't corrupt someone else's memory, but the result of such a read or write is undefined, and you can't rely on it.

## The host with wgpu

<!-- editorial: ignore-reason needs the wgpu, bytemuck and pollster crates and a graphics card or software renderer; the example is written for wgpu 27 -->

```rust,ignore
use wgpu::util::DeviceExt;

async fn square_on_gpu(input: &[f32]) -> Vec<f32> {
    let instance = wgpu::Instance::default();
    let adapter = instance.request_adapter(&Default::default()).await.unwrap();
    let (device, queue) = adapter.request_device(&Default::default()).await.unwrap();

    let shader = device.create_shader_module(wgpu::include_wgsl!("square.wgsl"));
    let pipeline = device.create_compute_pipeline(&wgpu::ComputePipelineDescriptor {
        label: None,
        layout: None, // wgpu infers the binding layout from the shader
        module: &shader,
        entry_point: Some("main"),
        compilation_options: Default::default(),
        cache: None,
    });

    let size = size_of_val(input) as u64;
    let input_buf = device.create_buffer_init(&wgpu::util::BufferInitDescriptor {
        label: None,
        contents: bytemuck::cast_slice(input),
        usage: wgpu::BufferUsages::STORAGE,
    });
    let output_buf = device.create_buffer(&wgpu::BufferDescriptor {
        label: None,
        size,
        usage: wgpu::BufferUsages::STORAGE | wgpu::BufferUsages::COPY_SRC,
        mapped_at_creation: false,
    });
    // A buffer for reading on the CPU: a STORAGE buffer can't be inspected directly.
    let readback = device.create_buffer(&wgpu::BufferDescriptor {
        label: None,
        size,
        usage: wgpu::BufferUsages::MAP_READ | wgpu::BufferUsages::COPY_DST,
        mapped_at_creation: false,
    });

    let bind_group = device.create_bind_group(&wgpu::BindGroupDescriptor {
        label: None,
        layout: &pipeline.get_bind_group_layout(0),
        entries: &[
            wgpu::BindGroupEntry { binding: 0, resource: input_buf.as_entire_binding() },
            wgpu::BindGroupEntry { binding: 1, resource: output_buf.as_entire_binding() },
        ],
    });

    let mut encoder = device.create_command_encoder(&Default::default());
    {
        let mut pass = encoder.begin_compute_pass(&Default::default());
        pass.set_pipeline(&pipeline);
        pass.set_bind_group(0, &bind_group, &[]);
        pass.dispatch_workgroups((input.len() as u32).div_ceil(64), 1, 1);
    }
    encoder.copy_buffer_to_buffer(&output_buf, 0, &readback, 0, size);
    queue.submit([encoder.finish()]);

    let slice = readback.slice(..);
    slice.map_async(wgpu::MapMode::Read, |r| r.unwrap());
    device.poll(wgpu::PollType::Wait).unwrap(); // wait for the GPU
    let result = bytemuck::cast_slice(&slice.get_mapped_range()).to_vec();
    result
}
```

Almost all of the code is setup: buffers, bindings, the pipeline. The computation itself is the single `dispatch_workgroups` line. In a real program the device, pipeline and buffers are created once and reused, and only the data changes.

## Will it pay off

A GPU task's time has three parts: copying the input into graphics memory, computing, copying the result back. For element-wise squaring, copying costs more than computing: there's one multiplication per 4 bytes. The GPU wins when there's a lot of arithmetic per transferred byte (matrix multiplication: O(n³) operations on O(n²) data). The other case is data that already lives on the graphics card and stays there between steps, as in simulations and rendering.

Before moving code to the GPU, compare it with a good CPU version on all cores (Rayon) and SIMD. The difference is often smaller than expected. Compare the full time including copies, not just the shader time.

## Other tools

| Tool | What it is |
|---|---|
| `wgpu` | A portable API: Vulkan, Metal, DX12, WebGPU. Shaders in WGSL |
| `cudarc` | CUDA bindings: NVIDIA only, access to cuBLAS, cuDNN and CUDA C kernels |
| `rust-gpu` | A Rust-to-SPIR-V compiler: shaders are written in Rust |
| `cubecl` | Compute kernels in Rust for several backends; Burn's GPU backends are built on it |

## Common mistakes

Forgetting the bounds check in the shader. The number of invocations is a multiple of the group size, and the last invocations get indices past the end of the data.

Reading the result right after `submit`. Commands run asynchronously. First `map_async`, then `poll`, and only then `get_mapped_range`.

Sending data to the GPU and back on every step of an iterative algorithm. Keep the data on the graphics card while you need it, and read back only the final result.

Expecting identical floating-point results on CPU and GPU. Operation order and the precision of built-in functions differ, so compare with a tolerance.

## Exercises

1. Change the CPU simulation to a group size of 256 and work out how many invocations will be extra for 1000 elements.
2. Write a shader that computes `y = a * x + y` (SAXPY) with the parameter `a` in a uniform buffer.
3. Compare the time of `square_on_gpu` for 10⁴, 10⁶ and 10⁸ elements with a Rayon CPU version and find the size at which the GPU starts winning on your machine.

## Sources

- [wgpu crate documentation](https://docs.rs/wgpu)
- [WebGPU Shading Language (WGSL)](https://www.w3.org/TR/WGSL/)
- [wgpu examples: hello_compute](https://github.com/gfx-rs/wgpu/tree/trunk/examples)
- [Rust GPU](https://rust-gpu.github.io/)
- [cudarc crate documentation](https://docs.rs/cudarc)
