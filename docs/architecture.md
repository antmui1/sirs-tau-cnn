# Tau CNN architecture

The model takes one fluorescence photo and predicts its *C. elegans* strain, either BR5486 (anti-aggregation, class 0) or BR6563 (pro-aggregation, class 1). GFP and mCherry models use the same PyTorch architecture and learn separate weights. Each prediction uses a single grayscale image from one fluorescence channel. [Model definition](../sirs_tau/model.py)

## From image to class score

Pillow converts the photo to 8-bit grayscale and resizes it to 256 × 256 with bilinear interpolation. The loader transforms each pixel value `p` to `p / 127.5 − 1`, giving the network one input plane with values from −1 to 1. [Image loader](../sirs_tau/data.py)

| Layer | Operation | Output per image (channels × height × width) |
| --- | --- | --- |
| `attention` | Weight each pixel by its relative brightness | 1 × 256 × 256 |
| `conv1` | 3 × 3 convolution, stride 2, batch normalization, ReLU | 24 × 128 × 128 |
| `maxpool` | 3 × 3 max pooling, stride 2 | 24 × 64 × 64 |
| `stage2` | 4 ShuffleNet V2-style blocks | 116 × 32 × 32 |
| `stage3` | 8 blocks | 232 × 16 × 16 |
| `stage4` | 4 blocks | 464 × 8 × 8 |
| `conv5` | 1 × 1 convolution, batch normalization, ReLU | 1,024 × 8 × 8 |
| `globalpool` | Average each feature map over its 64 spatial locations | 1,024 × 1 × 1 |
| `fc` | Flatten, then apply a linear classifier | 2 class scores (logits) |

The CNN has **1,255,222 trainable parameters**. The linear classifier takes a weighted sum of the 1,024 pooled features for each strain and adds a class-specific bias. Scoring applies softmax to the two logits and writes the BR6563 probability to `probability_1`. The class with the larger logit becomes `predicted`. [Scoring code](../sirs_tau/workflow.py)

## What lightness attention does

Before the first convolution, the model finds the minimum and maximum pixel values within each image. It computes a weight at every pixel and multiplies the input by that weight.

```text
weight = (pixel − image_min) / max(image_max − image_min, epsilon)
output = pixel × weight
```

The brightest pixel in a nonconstant 8-bit image retains its value. Dimmer pixels receive smaller weights, which move their signed inputs toward zero. A constant image produces an all-zero output. This operation has no trainable parameters. [LightnessAttention implementation](../sirs_tau/model.py)

## How a ShuffleNet block works

A **depthwise 3 × 3 convolution** filters each feature map independently for local spatial patterns. A **pointwise 1 × 1 convolution** mixes features across channels at each position. Each convolution in the blocks is followed by batch normalization, and each pointwise convolution is followed by a ReLU activation. [Block implementation](../sirs_tau/model.py) · [ShuffleNet V2 paper](https://arxiv.org/abs/1807.11164)

- **First block of each stage (stride 2).** Both branches read the full input. One branch applies depthwise then pointwise convolution. The other applies pointwise, depthwise, then pointwise convolution. The depthwise layers halve the height and width. Each branch produces half of the stage’s output channels.
- **Remaining blocks (stride 1).** The block splits the input channels in half. One half passes through directly. The other goes through pointwise, depthwise, and pointwise convolutions at the same spatial resolution. For example, each stride-1 block in stage 2 sends 58 of its 116 channels down each path.

Both block types concatenate the two branches and shuffle the channels in two groups. This interleaves features from the two branches so the next block’s split can draw from both.

## How the weights are learned

For each channel and fold, training creates a fresh CNN. Convolutions use Kaiming-normal initialization. The linear layer starts with normally distributed weights (standard deviation 0.01) and zero biases. Adam updates the parameters from cross-entropy loss on the two logits and the strain label. The study uses 20 epochs, a learning rate of 0.001, batch size 8, and seed 42. Each training original contributes eight views from rotations and reflections. Each held-out original is scored once after the last epoch. [Training loop](../sirs_tau/workflow.py) · [Fold implementation](../sirs_tau/cross_validation.py) · [Study results](../reports/grouped/README.md)

## How Grad-CAM explains one prediction

With `--grad-cam`, scoring takes the gradient of the **predicted class logit** with respect to the 1,024 feature maps from `conv5`. It averages each map’s gradients over the 8 × 8 grid, uses those averages to weight the feature maps, sums them, and applies ReLU to keep positive contributions. This produces an 8 × 8 map showing where features support that class.

The code upsamples the map to 256 × 256 with bilinear interpolation, scales it from 0 to 1 within the image, and blends it with the grayscale photo. The overlay shows the spatial detail available at the 8 × 8 layer. In the prediction CSV, `fraction_above_half` is the fraction of upsampled pixels with a normalized heatmap value greater than 0.5. [Grad-CAM implementation](../sirs_tau/workflow.py) · [Grad-CAM paper](https://arxiv.org/abs/1610.02391)
