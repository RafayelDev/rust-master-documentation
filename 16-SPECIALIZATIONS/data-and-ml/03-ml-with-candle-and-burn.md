---
id: ml-with-candle-and-burn
type: lesson
title: "Машинное обучение: Candle и Burn"
level: advanced
status: review
prerequisites: [ndarray, generics, trait-bounds]
edition: 2024
---

# Машинное обучение: Candle и Burn

Обучать модели принято на Python, но запускать их всё чаще нужно там, где Python неудобен: в сервисе с жёсткими требованиями к задержке, в одном исполняемом файле, в браузере через Wasm, на устройстве без интерпретатора. В Rust для этого есть два основных фреймворка. Candle от Hugging Face — компактная библиотека тензоров для запуска готовых моделей. Burn — полноценный фреймворк для обучения и вывода с переключаемыми бэкендами.

## Что вы узнаете

- Понимать, что фреймворк делает за вас: тензоры, автоматическое дифференцирование, оптимизаторы.
- Обучать простую модель на Candle.
- Описывать модель на Burn, не привязываясь к бэкенду.
- Выбирать между Candle, Burn и запуском ONNX-модели.

## Обучение без фреймворка

Линейная регрессия на пяти точках, обученная градиентным спуском. Производные функции потерь здесь выписаны вручную:

```rust
let xs = [0.0_f32, 1.0, 2.0, 3.0, 4.0];
let ys = [1.0_f32, 3.0, 5.0, 7.0, 9.0]; // y = 2x + 1
let (mut w, mut b) = (0.0_f32, 0.0_f32);
let lr = 0.05;
let n = xs.len() as f32;

for epoch in 0..=100 {
    let (mut dw, mut db, mut loss) = (0.0, 0.0, 0.0);
    for (&x, &y) in xs.iter().zip(&ys) {
        let err = w * x + b - y; // прямой проход
        loss += err * err / n;
        dw += 2.0 * err * x / n; // производные посчитаны на бумаге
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

Для двух параметров хватает двух формул. Для сети с миллионами параметров и десятком слоёв производные вручную не выписать. Фреймворк даёт три вещи: тензоры с операциями на CPU и GPU, автоматическое дифференцирование (вычисление градиентов по графу операций) и готовые слои и оптимизаторы.

## Candle

```toml
[dependencies]
candle-core = "0.9"
candle-nn = "0.9"
```

<!-- editorial: ignore-reason нужны крейты candle-core и candle-nn; пример написан для Candle 0.9 -->

```rust,ignore
use candle_core::{DType, Device, Tensor};
use candle_nn::{Module, Optimizer, SGD, VarBuilder, VarMap, linear, loss};

fn main() -> candle_core::Result<()> {
    let device = Device::Cpu; // или Device::new_cuda(0)?
    let xs = Tensor::new(&[[0f32], [1.], [2.], [3.], [4.]], &device)?;
    let ys = Tensor::new(&[[1f32], [3.], [5.], [7.], [9.]], &device)?;

    let varmap = VarMap::new();
    let vb = VarBuilder::from_varmap(&varmap, DType::F32, &device);
    let model = linear(1, 1, vb.pp("fc"))?; // слой y = wx + b
    let mut opt = SGD::new(varmap.all_vars(), 0.05)?;

    for _ in 0..600 {
        let loss = loss::mse(&model.forward(&xs)?, &ys)?;
        opt.backward_step(&loss)?; // градиенты и шаг оптимизатора
    }
    println!("w = {}, b = {}", model.weight(), model.bias().unwrap());
    Ok(())
}
```

Цикл тот же, что в ручной версии, но производных нет: `backward_step` строит их по графу операций, через который прошёл `loss`. API Candle намеренно похож на PyTorch.

Главная сила Candle — запуск готовых моделей. Крейт `candle-transformers` содержит реализации популярных архитектур: языковых моделей, Whisper, Stable Diffusion. Веса загружаются из файлов `safetensors` или квантованных GGUF с Hugging Face Hub. Программа получается одним исполняемым файлом без Python и PyTorch. Есть сборки для CUDA, Metal и Wasm.

## Burn

Burn описывает модель обобщённо по бэкенду. Одна и та же структура работает на CPU через `ndarray`, на GPU через `wgpu` или CUDA, а обучение включается обёрткой `Autodiff<B>`:

<!-- editorial: ignore-reason нужен крейт burn; пример показывает описание модели, а не программу целиком -->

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

    // Ранг тензора — часть типа: Tensor<B, 2> — матрица [батч, признаки].
    pub fn forward(&self, x: Tensor<B, 2>) -> Tensor<B, 2> {
        let h = self.act.forward(self.fc1.forward(x));
        self.fc2.forward(h)
    }
}

// Вывод на GPU:     Mlp::<burn::backend::Wgpu>::new(&device)
// Обучение на GPU:  Mlp::<burn::backend::Autodiff<burn::backend::Wgpu>>::new(&device)
```

Число осей тензора записано в типе (`Tensor<B, 2>`), поэтому передать вектор туда, где ждут матрицу, не даст компилятор. В PyTorch такая ошибка проявляется только при выполнении. Burn включает цикл обучения с метриками и контрольными точками (`burn-train`), импорт моделей из ONNX и PyTorch и сохранение в собственные форматы.

## Что выбрать

| Задача | Инструмент |
|---|---|
| Запустить готовую модель с Hugging Face (LLM, Whisper, эмбеддинги) | Candle и `candle-transformers` |
| Обучать свою модель на Rust, переключать CPU и GPU | Burn |
| Запустить модель, экспортированную в ONNX из любого фреймворка | `ort` (привязки к ONNX Runtime) |
| Нужен именно PyTorch и его ядра | `tch` (привязки к libtorch) |

## Типичные ошибки

Собирать и запускать модель в отладочном профиле. Тензорные операции без оптимизаций работают на порядки медленнее. Для экспериментов включите `opt-level = 3` хотя бы для зависимостей (`[profile.dev.package."*"]`).

Ждать от Rust-фреймворков всего каталога моделей PyTorch. Многие архитектуры уже реализованы, но новая модель из статьи может появиться в Rust с задержкой. Тогда проще экспортировать её в ONNX и запускать через `ort`.

Путать устройства тензоров. Операция над тензорами с CPU и GPU завершится ошибкой: оба операнда должны быть на одном устройстве.

## Упражнения

1. В ручной регрессии замените градиентный спуск на версию с моментом и сравните, за сколько эпох `loss` падает ниже 0,001.
2. Повторите пример Candle и сравните найденные `w` и `b` с ручной версией.
3. Запустите один из примеров `candle-examples` (например, модель эмбеддингов) и измерьте время на CPU.

## Источники

- [Candle на GitHub](https://github.com/huggingface/candle)
- [Документация крейта candle-core](https://docs.rs/candle-core)
- [The Burn Book](https://burn.dev/book/)
- [Документация крейта burn](https://docs.rs/burn)
- [Документация крейта ort](https://docs.rs/ort)
