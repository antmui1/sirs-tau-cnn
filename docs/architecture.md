# Tau CNN architecture

The convolutional neural network (CNN) predicts the strain in one fluorescence photo. Class 0 is BR5486. Class 1 is BR6563. The GFP and mCherry models use the same architecture. Each model learns its own weights from one fluorescence channel. [Model definition](../sirs_tau/model.py)

## Image input

1. Pillow converts the photo to 8-bit grayscale.
2. The image loader uses bilinear interpolation to resize the photo to 256 × 256 pixels.
3. The loader converts each pixel value `p` to `p / 127.5 − 1`. The resulting values range from −1 to 1. [Image loader](../sirs_tau/data.py)

## Layers

Each row shows the output for one image. A feature map records the response of one learned filter at each spatial position.

| Layer | Operation | Output (channels × height × width) |
| --- | --- | --- |
| `attention` | Weight each pixel by its relative brightness | 1 × 256 × 256 |
| `conv1` | 3 × 3 convolution, stride 2, batch normalization, ReLU | 24 × 128 × 128 |
| `maxpool` | 3 × 3 max pooling, stride 2 | 24 × 64 × 64 |
| `stage2` | 4 ShuffleNet V2-style blocks | 116 × 32 × 32 |
| `stage3` | 8 blocks | 232 × 16 × 16 |
| `stage4` | 4 blocks | 464 × 8 × 8 |
| `conv5` | 1 × 1 convolution, batch normalization, ReLU | 1,024 × 8 × 8 |
| `globalpool` | Average each feature map across its 64 positions | 1,024 × 1 × 1 |
| `fc` | Flatten the pooled features and apply a linear classifier | 2 class scores |

The model has **1,255,222 trainable parameters**. The linear classifier computes a weighted sum of the 1,024 pooled features for each strain. It adds a separate bias to each sum. These two scores are the *logits*. Scoring applies softmax to the logits and records the BR6563 probability in `probability_1`. The larger logit determines `predicted`. [Scoring code](../sirs_tau/workflow.py)

## Lightness attention

Lightness attention weights each pixel using the brightness range of its own image. It acts before the first convolution.

```text
weight = (pixel − image_min) / max(image_max − image_min, epsilon)
output = pixel × weight
```

Here, `epsilon` prevents division by zero. The brightest pixel in a nonconstant 8-bit image keeps its value. A dimmer pixel receives a smaller weight, which moves its signed value toward zero. A constant image produces zeros throughout. The formula uses only pixel values and has zero trainable parameters.

The model can load weight dictionaries from the original ShuffleNet-style implementation. The original implementation calculated the brightness range across a batch. The per-image calculation can therefore give different predictions for the same weights. [Lightness attention code](../sirs_tau/model.py)

## ShuffleNet blocks

A **depthwise convolution** applies a separate 3 × 3 spatial filter to each feature map. A **pointwise convolution** combines channels at each position with a 1 × 1 filter. Batch normalization rescales the output of each convolution. Each pointwise convolution also uses a rectified linear unit (ReLU), which replaces negative values with zero.

| Block | First branch | Second branch |
| --- | --- | --- |
| First block in each stage (stride 2) | Read all input channels. Apply depthwise and then pointwise convolution. | Read all input channels. Apply pointwise, depthwise, and then pointwise convolution. |
| Remaining blocks (stride 1) | Pass half the input channels directly to the output. | Apply pointwise, depthwise, and then pointwise convolution to the other half. |

The stride-2 depthwise convolutions halve the height and width. Each branch produces half the output channels. Stride-1 blocks preserve the spatial dimensions. For example, each stride-1 block in stage 2 sends 58 of its 116 channels through each branch.

Both block types join the branch outputs. They shuffle the channels in two groups. The next block can then receive features from both branches. [Block implementation](../sirs_tau/model.py) · [ShuffleNet V2 paper](https://arxiv.org/abs/1807.11164)

## Training

Each fold starts with a fresh CNN for one fluorescence channel. Convolutional weights use Kaiming-normal initialization. The linear classifier starts with zero biases and normally distributed weights with a standard deviation of 0.01.

Adam updates the weights to minimize cross-entropy loss between the logits and strain labels. An epoch is one pass through the training views. The study uses 20 epochs, a learning rate of 0.001, batch size 8, and seed 42. Each training photo contributes eight views through rotations and reflections.

After the last epoch, the model scores each reserved original once. [Training loop](../sirs_tau/workflow.py) · [Fold implementation](../sirs_tau/cross_validation.py) · [Study results](../reports/grouped/README.md)

## Grad-CAM heatmaps

Grad-CAM shows which regions support the predicted class. When scoring uses `--grad-cam`, the code calculates one heatmap per photo.

1. Calculate the gradient of the predicted class logit with respect to the 1,024 feature maps from `conv5`.
2. Average the gradients across each 8 × 8 map. This gives one weight per map.
3. Multiply each feature map by its weight.
4. Sum the weighted maps.
5. Apply ReLU to keep positive contributions.
6. Use bilinear interpolation to enlarge the 8 × 8 result to 256 × 256.
7. Scale the heatmap to the range from 0 to 1 within the photo. A constant map becomes zero.
8. Blend the heatmap with the grayscale photo.

The overlay shows the spatial detail from the 8 × 8 layer. The CSV field `fraction_above_half` gives the fraction of enlarged heatmap pixels with a normalized value above 0.5. [Grad-CAM implementation](../sirs_tau/workflow.py) · [Grad-CAM paper](https://arxiv.org/abs/1610.02391)

## Software

| Library | Role |
| --- | --- |
| Pillow | Read and resize images. Apply rotations and reflections. |
| NumPy | Convert images to arrays and calculate summaries. |
| PyTorch | Build, train, and score the CNN. Compute gradients for Grad-CAM. |
| scikit-learn | Calculate ROC AUC and the confusion matrix. |
| Matplotlib | Plot validation curves and confusion matrices. Apply the heatmap color scale. |

[Package dependencies](../pyproject.toml)
