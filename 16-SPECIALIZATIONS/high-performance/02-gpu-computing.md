---
id: gpu-computing
type: lesson
title: "Вычисления на GPU"
level: advanced
status: review
prerequisites: [rendering-with-wgpu, parallel-patterns, async-basics]
edition: 2024
---

# Вычисления на GPU

У видеокарты тысячи простых ядер, которые выполняют одну и ту же программу над разными данными. Задачи, где миллион элементов обрабатывается одинаково, на ней решаются заметно быстрее, чем на CPU: умножение матриц, свёртки, симуляции частиц, обработка изображений. Задачи с ветвлениями и зависимостями между шагами GPU не ускоряет. В этом уроке вы запустите вычислительный шейдер через wgpu и разберёте, сколько стоит путь данных до видеокарты и обратно.

## Что вы узнаете

- Понимать модель выполнения: вызовы, рабочие группы, сетка.
- Писать вычислительный шейдер на WGSL.
- Передавать данные на GPU и читать результат обратно через wgpu.
- Оценивать, окупится ли перенос задачи на GPU.

## Сетка вызовов

Вычислительный шейдер — функция, которую GPU вызывает много раз параллельно. Вызовы объединены в рабочие группы фиксированного размера, например по 64. Вы запускаете столько групп, сколько нужно, чтобы покрыть данные. Каждый вызов знает свой глобальный номер и по нему выбирает элемент.

Число элементов редко делится на размер группы, поэтому лишние вызовы должны ничего не делать. Вот та же схема на CPU, где «ядро» — замыкание:

```rust
const WORKGROUP_SIZE: u32 = 64;

/// Имитация dispatch_workgroups: вызвать kernel для каждого глобального номера.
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
            idle += 1; // без этой проверки — выход за границы буфера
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

На GPU эти 1024 вызова выполняются одновременно, а не в цикле. Вызовы одной группы работают на одном вычислительном блоке и могут обмениваться данными через быструю общую память группы (`var<workgroup>`). Вызовы из разных групп общаться не могут, кроме как через глобальные буферы между запусками.

## Шейдер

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

`@group(0) @binding(N)` — места, куда хост подключит буферы. Проверка `i >= arrayLength(&input)` та же, что в CPU-версии. WGSL гарантирует, что выход за границы не испортит чужую память, но результат такого чтения или записи не определён, и полагаться на него нельзя.

## Хост на wgpu

<!-- editorial: ignore-reason нужны крейты wgpu, bytemuck и pollster и видеокарта или программный рендерер; пример написан для wgpu 27 -->

```rust,ignore
use wgpu::util::DeviceExt;

async fn square_on_gpu(input: &[f32]) -> Vec<f32> {
    let instance = wgpu::Instance::default();
    let adapter = instance.request_adapter(&Default::default()).await.unwrap();
    let (device, queue) = adapter.request_device(&Default::default()).await.unwrap();

    let shader = device.create_shader_module(wgpu::include_wgsl!("square.wgsl"));
    let pipeline = device.create_compute_pipeline(&wgpu::ComputePipelineDescriptor {
        label: None,
        layout: None, // раскладку привязок wgpu выведет из шейдера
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
    // Буфер для чтения на CPU: в буфер STORAGE напрямую заглянуть нельзя.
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
    device.poll(wgpu::PollType::Wait).unwrap(); // дождаться GPU
    let result = bytemuck::cast_slice(&slice.get_mapped_range()).to_vec();
    result
}
```

Почти весь код — подготовка: буферы, привязки, конвейер. Само вычисление — одна строка `dispatch_workgroups`. В реальной программе устройство, конвейер и буферы создают один раз и переиспользуют, а меняют только данные.

## Окупится ли

Время задачи на GPU складывается из трёх частей: копирование входа в память видеокарты, вычисление, копирование результата обратно. Для поэлементного возведения в квадрат копирование дороже вычисления: на каждые 4 байта приходится одно умножение. GPU выигрывает, когда на каждый переданный байт приходится много арифметики (умножение матриц: O(n³) операций на O(n²) данных). Второй случай — данные уже лежат на видеокарте и остаются там между шагами, как в симуляциях и рендеринге.

Прежде чем переносить код на GPU, сравните его с хорошей CPU-версией на всех ядрах (Rayon) и SIMD. Разница часто меньше, чем ожидается. Сравнивайте полное время с копированием, а не только время шейдера.

## Другие инструменты

| Инструмент | Что это |
|---|---|
| `wgpu` | Переносимый API: Vulkan, Metal, DX12, WebGPU. Шейдеры на WGSL |
| `cudarc` | Привязки к CUDA: только NVIDIA, доступ к cuBLAS, cuDNN и ядрам на CUDA C |
| `rust-gpu` | Компилятор Rust в SPIR-V: шейдеры пишутся на Rust |
| `cubecl` | Вычислительные ядра на Rust для нескольких бэкендов; на нём построены GPU-бэкенды Burn |

## Типичные ошибки

Забыть проверку границ в шейдере. Число вызовов кратно размеру группы, и последние вызовы получают номера за концом данных.

Читать результат сразу после `submit`. Команды выполняются асинхронно. Сначала `map_async`, затем `poll`, и только потом `get_mapped_range`.

Пересылать данные на GPU и обратно на каждом шаге итеративного алгоритма. Держите данные на видеокарте, пока они нужны, и читайте только итог.

Ждать одинаковых результатов с плавающей точкой на CPU и GPU. Порядок операций и точность встроенных функций различаются, сравнивайте с допуском.

## Упражнения

1. Измените CPU-имитацию так, чтобы размер группы был 256, и посчитайте, сколько вызовов будет лишними для 1000 элементов.
2. Напишите шейдер, который считает `y = a * x + y` (SAXPY) с параметром `a` в uniform-буфере.
3. Сравните время `square_on_gpu` для 10⁴, 10⁶ и 10⁸ элементов с CPU-версией на Rayon и найдите, с какого размера GPU начинает выигрывать на вашей машине.

## Источники

- [Документация крейта wgpu](https://docs.rs/wgpu)
- [WebGPU Shading Language (WGSL)](https://www.w3.org/TR/WGSL/)
- [Примеры wgpu: hello_compute](https://github.com/gfx-rs/wgpu/tree/trunk/examples)
- [Rust GPU](https://rust-gpu.github.io/)
- [Документация крейта cudarc](https://docs.rs/cudarc)
