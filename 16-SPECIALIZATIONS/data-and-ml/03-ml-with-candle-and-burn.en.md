---
id: ml-with-candle-and-burn
type: lesson
title: "Machine learning: Candle and Burn"
level: advanced
status: review
prerequisites: [ndarray, generics, trait-bounds]
edition: 2024
source_hash: "6847ae3ea976"
---

# Machine learning: Candle and Burn

Models are usually trained in Python. More and more often, though, they need to run where Python is awkward: in a service with strict latency requirements, in a single executable, in the browser through Wasm, on a device without an interpreter. Rust has two main frameworks for this. Candle from Hugging Face is a compact tensor library for running ready-made models. Burn is a full framework for training and inference with swappable backends.

## What you will learn

- Understand what a framework does for you: tensors, automatic differentiation, optimizers.
- Train a simple model with Candle.
- Describe a model in Burn without tying it to a backend.
- Choose between Candle, Burn and running an ONNX model.

## Training without a framework

Linear regression on five points, trained with gradient descent. The derivatives of the loss function are written out by hand here:

```rust
let xs = [0.0_f32, 1.0, 2.0, 3.0, 4.0];
let ys = [1.0_f32, 3.0, 5.0, 7.0, 9.0]; // y = 2x + 1
let (mut w, mut b) = (0.0_f32, 0.0_f32);
let lr = 0.05;
let n = xs.len() as f32;

for epoch in 0..=100 {
    let (mut dw, mut db, mut loss) = (0.0, 0.0, 0.0);
    for (&x, &y) in xs.iter().zip(&ys) {
        let err = w * x + b - y; // forward pass
        loss += err * err / n;
        dw += 2.0 * err * x / n; // derivatives worked out on paper
        db += 2.0 * err / n;
    }
    if epoch % 25 == 0 {
        println!("эпоха {epoch:>3}: loss = {loss:.4}, w = {w:.3}, b = {b:.3}");
    }
    w -= lr * dw;
    b -= lr * db;
}
```

```output
эпоха   0: loss = 33.0000, w = 0.000, b = 0.000
эпоха  25: loss = 0.0052, w = 2.044, b = 0.875
эпоха  50: loss = 0.0011, w = 2.020, b = 0.942
эпоха  75: loss = 0.0003, w = 2.010, b = 0.973
эпоха 100: loss = 0.0001, w = 2.005, b = 0.987
```

Two parameters need two formulas. For a network with millions of parameters and a dozen layers you can't write the derivatives by hand. A framework provides three things: tensors with operations on CPU and GPU, automatic differentiation (computing gradients over the graph of operations), and ready-made layers and optimizers.

## Candle

```toml
[dependencies]
candle-core = "0.9"
candle-nn = "0.9"
```

<!-- editorial: ignore-reason needs the candle-core and candle-nn crates; the example is written for Candle 0.9 -->

```rust,ignore
use candle_core::{DType, Device, Tensor};
use candle_nn::{Module, Optimizer, SGD, VarBuilder, VarMap, linear, loss};

fn main() -> candle_core::Result<()> {
    let device = Device::Cpu; // or Device::new_cuda(0)?
    let xs = Tensor::new(&[[0f32], [1.], [2.], [3.], [4.]], &device)?;
    let ys = Tensor::new(&[[1f32], [3.], [5.], [7.], [9.]], &device)?;

    let varmap = VarMap::new();
    let vb = VarBuilder::from_varmap(&varmap, DType::F32, &device);
    let model = linear(1, 1, vb.pp("fc"))?; // the layer y = wx + b
    let mut opt = SGD::new(varmap.all_vars(), 0.05)?;

    for _ in 0..600 {
        let loss = loss::mse(&model.forward(&xs)?, &ys)?;
        opt.backward_step(&loss)?; // gradients and an optimizer step
    }
    println!("w = {}, b = {}", model.weight(), model.bias().unwrap());
    Ok(())
}
```

The loop is the same as in the manual version, but there are no derivatives: `backward_step` builds them from the graph of operations that `loss` went through. Candle's API deliberately resembles PyTorch.

Candle's main strength is running ready-made models. The `candle-transformers` crate contains implementations of popular architectures: language models, Whisper, Stable Diffusion. Weights load from `safetensors` files or quantized GGUF from the Hugging Face Hub. The program ends up as a single executable without Python or PyTorch. There are builds for CUDA, Metal and Wasm.

## Burn

Burn describes a model as generic over the backend. The same struct runs on the CPU through `ndarray`, on the GPU through `wgpu` or CUDA, and training is switched on with the `Autodiff<B>` wrapper:

<!-- editorial: ignore-reason needs the burn crate; the example shows a model description rather than a whole program -->

```rust,ignore
use burn::nn::{Linear, LinearConfig, Relu};
use burn::prelude::*;

#[derive(Module, Debug)]
pub struct Mlp<B: Backend> {
    fc1: Linear<B>,
    fc2: Linear<B>,
    act: Relu,
}

impl<B: Backend> Mlp<B> {
    pub fn new(device: &B::Device) -> Self {
        Self {
            fc1: LinearConfig::new(784, 128).init(device),
            fc2: LinearConfig::new(128, 10).init(device),
            act: Relu::new(),
        }
    }

    // The tensor rank is part of the type: Tensor<B, 2> is a [batch, features] matrix.
    pub fn forward(&self, x: Tensor<B, 2>) -> Tensor<B, 2> {
        let h = self.act.forward(self.fc1.forward(x));
        self.fc2.forward(h)
    }
}

// Inference on GPU: Mlp::<burn::backend::Wgpu>::new(&device)
// Training on GPU:  Mlp::<burn::backend::Autodiff<burn::backend::Wgpu>>::new(&device)
```

The tensor's number of axes is part of the type (`Tensor<B, 2>`), so the compiler won't let you pass a vector where a matrix is expected. In PyTorch that mistake shows up only at run time. Burn includes a training loop with metrics and checkpoints (`burn-train`), model import from ONNX and PyTorch, and saving to its own formats.

## Which to choose

| Task | Tool |
|---|---|
| Run a ready-made model from Hugging Face (LLM, Whisper, embeddings) | Candle and `candle-transformers` |
| Train your own model in Rust, switch between CPU and GPU | Burn |
| Run a model exported to ONNX from any framework | `ort` (ONNX Runtime bindings) |
| You need PyTorch itself and its kernels | `tch` (libtorch bindings) |

## Common mistakes

Building and running a model in the debug profile. Tensor operations without optimizations run orders of magnitude slower. For experiments, turn on `opt-level = 3` at least for dependencies (`[profile.dev.package."*"]`).

Expecting Rust frameworks to have PyTorch's entire model catalog. Many architectures are already implemented, but a new model from a paper may reach Rust with a delay. In that case it's simpler to export it to ONNX and run it through `ort`.

Mixing up tensor devices. An operation on a CPU tensor and a GPU tensor fails: both operands must be on the same device.

## Exercises

1. In the manual regression, replace gradient descent with a momentum version and compare how many epochs it takes for `loss` to drop below 0.001.
2. Repeat the Candle example and compare the `w` and `b` it finds with the manual version.
3. Run one of the `candle-examples` (for example, an embedding model) and measure the time on the CPU.

## Sources

- [Candle on GitHub](https://github.com/huggingface/candle)
- [candle-core crate documentation](https://docs.rs/candle-core)
- [The Burn Book](https://burn.dev/book/)
- [burn crate documentation](https://docs.rs/burn)
- [ort crate documentation](https://docs.rs/ort)
