# Machine Learning Model Development Specification - NutriPlot AI

## Your Role: AI/ML Engineer and Computer Vision Specialist

You are responsible for developing, training, optimizing, and deploying the computer vision model that forms the intelligent core of NutriPlot AI. Your work transforms raw leaf images into actionable agricultural insights by detecting and classifying nutrient deficiencies. You will handle the complete machine learning pipeline from data acquisition and preprocessing through model architecture selection, training, validation, optimization, and finally integration with the backend API.

---

## Machine Learning Technology Stack

### Deep Learning Framework Selection

You will use TensorFlow with the Keras API as your primary deep learning framework. While PyTorch has gained significant popularity in research environments, TensorFlow maintains superior tooling for production deployment, particularly for web-based applications and edge devices.

TensorFlow version 2.x provides eager execution by default, making development and debugging significantly more intuitive than the graph-based execution of TensorFlow 1.x. The Keras API provides a high-level interface that abstracts complexity while maintaining access to low-level operations when needed.

Install TensorFlow with: pip install tensorflow

### Development Environment - Google Colab

You will not be training models on your local machine unless you have a high-end GPU. Instead, you will use Google Colab, which provides free access to cloud GPU resources specifically T4 GPUs that dramatically accelerate training.

Colab is a Jupyter notebook environment hosted by Google, allowing you to write and execute Python code in the browser. The free tier provides sufficient GPU hours for training your model multiple times during development and experimentation.

To access GPU acceleration, navigate to Runtime > Change runtime type > T4 GPU in the Colab interface before running training code.

### Model Architecture - MobileNetV2

Your base model architecture will be MobileNetV2, which is a convolutional neural network architecture specifically designed for mobile and resource-constrained environments. This choice is strategic for several reasons.

First, MobileNetV2 uses depthwise separable convolutions, which dramatically reduce the number of parameters and computational requirements compared to standard convolutional networks like ResNet or VGG. This makes inference fast enough to run on CPU-only servers or even directly in the browser.

Second, MobileNetV2 is small—typically 14 MB compared to 90+ MB for ResNet50—making it practical to download and load quickly in production environments.

Third, despite being lightweight, MobileNetV2 achieves competitive accuracy on image classification tasks, typically only 2-3 percentage points below heavier architectures for many datasets.

Fourth, MobileNetV2 is pre-trained on ImageNet, a dataset of 1.2 million images across 1000 categories. This pre-training provides a strong foundation of general image feature recognition that you will adapt to your specific task.

---

## Data Acquisition and Preparation

### Dataset Sourcing Strategy

Training machine learning models requires large quantities of labeled data. Since you cannot spend months photographing plants and waiting for nutrient deficiencies to develop, you will use existing open-source datasets.

The primary source is the PlantVillage dataset available on Kaggle, which contains over 54,000 images of healthy and diseased plant leaves across multiple crop species. While this dataset focuses on diseases rather than nutrient deficiencies, many disease symptoms visually resemble nutrient deficiencies—yellowing from bacterial blight looks similar to nitrogen deficiency, and brown spotting from fungal infections resembles potassium deficiency.

For your mini-project, you will strategically relabel a subset of this data to create three target classes:

Healthy: Select images showing uniformly green leaves with no discoloration or damage. This establishes your baseline for plant health.

Nitrogen Deficiency: Select images showing chlorosis—yellowing of leaves, particularly older leaves yellowing while newer leaves remain green. This pattern is characteristic of nitrogen deficiency because nitrogen is mobile in plants, moving from older to younger tissues.

Potassium Deficiency: Select images showing necrosis—brown or burnt-appearing edges and tips of leaves. This is characteristic of potassium deficiency, which causes cell death at leaf margins.

Download the dataset from Kaggle using their API or manual download. You should aim for at least 500 images per class, ideally 1000+ for more robust training.

### Data Management with Roboflow

Rather than manually managing image files and annotations, use Roboflow, a platform specifically designed for computer vision dataset management. Roboflow's free tier provides sufficient functionality for your project.

Upload your collected images to Roboflow, organizing them into your three classes. Roboflow provides several critical features that dramatically improve your model's performance with minimal effort.

#### Automatic Image Preprocessing

Roboflow can automatically resize all images to a consistent dimension. Set your target size to 224x224 pixels, which is the standard input size for MobileNetV2 and most ImageNet-pretrained models. This standardization is critical because neural networks require consistent input dimensions.

#### Data Augmentation

This is perhaps Roboflow's most valuable feature for your use case. Data augmentation creates synthetic variations of your training images by applying random transformations. This dramatically increases your effective dataset size and, more importantly, prevents overfitting—the situation where your model memorizes the training images rather than learning generalizable patterns.

Configure Roboflow to apply these augmentations randomly to your training images:

Rotation: Random rotation between -15 and +15 degrees. Leaves can appear at any orientation in field conditions.

Brightness: Random adjustment between -20% and +20%. Outdoor lighting conditions vary dramatically based on time of day, cloud cover, and shadows.

Contrast: Random adjustment between -15% and +15%. Camera sensors capture different contrast levels.

Saturation: Random adjustment between -15% and +15%. Color saturation affects how pronounced yellowing or browning appears.

Horizontal flip: Randomly flip images horizontally. Leaves have no inherent left-right orientation that affects diagnosis.

Do NOT apply vertical flips—leaves have a natural top-to-bottom orientation with stems at the bottom, and flipping this would create unrealistic training data.

Configure Roboflow to generate 3x augmentations, tripling your effective training data size. If you started with 500 images per class, you now effectively have 1500 per class.

#### Train/Validation/Test Split

Roboflow can automatically split your data into training, validation, and test sets with a 70/20/10 split:

Training set (70%): Used during model training to learn patterns.
Validation set (20%): Used during training to evaluate performance on unseen data and detect overfitting.
Test set (10%): Held completely separate until final evaluation to measure real-world performance.

This split is critical for honest evaluation. Never test on data the model has seen during training.

---

## Model Architecture Design - Transfer Learning

### Understanding Transfer Learning

You will not be training a model from scratch—this would require millions of images and weeks of GPU time. Instead, you will use transfer learning, which leverages a pre-trained model as a starting point.

MobileNetV2 has already been trained on ImageNet to recognize edges, textures, shapes, and complex patterns. These low-level features are universal across vision tasks. You will freeze these pre-trained layers and only train a new classification head specific to your three classes.

### Model Construction Architecture

Your model consists of two parts:

#### The Base Model - Frozen Pre-trained Layers

Load MobileNetV2 with weights pre-trained on ImageNet, but remove its original classification head (the top layers that classified ImageNet's 1000 categories). This is accomplished by setting include_top=False when loading the model.

Set the input shape to (224, 224, 3)—224x224 pixel images with 3 color channels (RGB).

Freeze all layers in the base model by setting trainable=False. This prevents the pre-trained weights from being modified during your training, preserving the feature extraction capabilities while reducing training time and memory requirements.

#### The Classification Head - Custom Trainable Layers

Add several new layers on top of the frozen base:

Global Average Pooling layer: This reduces the spatial dimensions of the base model's output from a 7x7x1280 tensor to a single 1280-dimensional vector by averaging across spatial dimensions. This dramatically reduces the number of parameters in subsequent layers.

Dense layer with 128 units and ReLU activation: This fully connected layer learns to combine the features extracted by MobileNetV2 in ways specific to your classification task. The 128 units provide sufficient capacity for your three-class problem without excessive parameters that could lead to overfitting.

Optional Dropout layer with 0.3 dropout rate: This randomly sets 30% of inputs to zero during training, which acts as a powerful regularization technique preventing overfitting by ensuring the model doesn't rely too heavily on any specific neurons.

Output Dense layer with 3 units and softmax activation: This final layer produces three outputs corresponding to your three classes. The softmax activation ensures these outputs sum to 1.0, allowing interpretation as probabilities. The class with the highest probability is the model's prediction.

---

## Training Configuration

### Loss Function Selection

Use categorical cross-entropy as your loss function. This is the standard loss for multi-class classification problems where each sample belongs to exactly one class. Cross-entropy measures the difference between the model's predicted probability distribution and the true distribution (one-hot encoded labels), providing a strong training signal.

### Optimizer Configuration

Use the Adam optimizer, which is generally the best default choice for neural network training. Adam adapts the learning rate for each parameter based on estimates of first and second moments of the gradients, making it robust across different types of problems.

Set the initial learning rate to 0.001 (1e-3). This is a moderate learning rate that balances training speed with stability. Too high and training becomes unstable; too low and training is unnecessarily slow.

### Training Metrics

Track accuracy as your primary metric—the percentage of images correctly classified. While accuracy has limitations for imbalanced datasets, it's intuitive and sufficient for your balanced three-class problem.

Additionally track validation loss to monitor overfitting. If validation loss starts increasing while training loss continues decreasing, your model is overfitting and you should stop training.

### Training Duration

Train for 15-20 epochs initially. An epoch is one complete pass through your entire training dataset. For your dataset size and model architecture, 15-20 epochs typically provides sufficient training without overfitting.

Monitor validation accuracy after each epoch. If it stops improving for 3-4 consecutive epochs, you've reached the point of diminishing returns and can stop training early.

### Batch Size Configuration

Set batch size to 32. This means the model processes 32 images before updating weights. Larger batch sizes train faster but require more GPU memory. Smaller batch sizes provide noisier gradient estimates but often generalize better. 32 is a balanced compromise.

---

## Model Evaluation and Validation

### Accuracy Metrics

After training completes, evaluate the model on your held-out test set that was never seen during training. You should target validation accuracy of at least 85% for this to be useful in production. State-of-the-art models on similar tasks achieve 92-97% accuracy.

Don't just look at overall accuracy—examine per-class accuracy. If your model achieves 90% overall but only 60% on nitrogen deficiency while achieving 95%+ on the other classes, you have an imbalanced performance problem that needs addressing.

### Confusion Matrix Analysis

Generate a confusion matrix showing how often the model confuses one class for another. The matrix should be 3x3 with rows representing true classes and columns representing predicted classes.

Ideally, the diagonal should have the highest values (correct predictions) while off-diagonal elements are low (misclassifications). If you see high off-diagonal values, it indicates systematic confusion between specific classes.

For example, if the model frequently predicts "healthy" when the true class is "nitrogen deficiency", it suggests your nitrogen deficiency images might be mild cases that are difficult to distinguish from healthy plants.

### Confidence Score Distribution

Examine the distribution of confidence scores for correct and incorrect predictions. Strong models should be highly confident (>0.9) on correct predictions and less confident (<0.7) on incorrect predictions. If your model is highly confident about incorrect predictions, it indicates overconfidence that could be dangerous in production.

---

## Model Export and Serialization

### Keras H5 Format

Once training is complete and you're satisfied with performance, save the entire model to a file using Keras's native serialization format. This saves the model architecture, trained weights, optimizer state, and training configuration in a single file.

The file extension is .h5 (HDF5 format). Name your file descriptively, including version information: nutriplot_model_v1_acc87.h5 where "v1" indicates version 1 and "acc87" indicates 87% test accuracy.

Download this file from Google Colab to your local machine by using the Files panel in Colab's sidebar.

### TensorFlow Lite Format (Optional Optimization)

For maximum inference speed, you can also convert your model to TensorFlow Lite format (.tflite). This format is optimized for mobile and edge devices, using quantization to reduce model size and increase speed with minimal accuracy loss.

TFLite models typically run 2-4x faster than standard Keras models and are 4x smaller in file size. However, this conversion adds complexity, so start with the standard H5 format and optimize later if performance testing reveals it's necessary.

---

## Backend Integration - Inference Pipeline

### Model Loading Strategy

The saved model file will be placed in Person 1's backend project directory. Create a dedicated module, named ml_engine.py, that handles all machine learning operations.

Critical implementation detail: Load the model ONCE when the application server starts, storing it as a global variable. Do NOT reload the model for every prediction request—this would add 2-3 seconds of latency to every request and could exhaust server memory.

### Image Preprocessing Function

When the backend receives an image for classification, it must preprocess the image to match the format the model expects. This involves several steps:

First, decode the image bytes into a NumPy array representing pixel values.

Second, resize the image to exactly 224x224 pixels using bilinear interpolation. The dimensions must match exactly what the model was trained on.

Third, normalize pixel values. TensorFlow preprocessing functions expect pixel values in the 0-255 range, but MobileNetV2's pre-trained weights expect preprocessing according to ImageNet standards. Use tf.keras.applications.mobilenet_v2.preprocess_input() which applies the specific normalization that MobileNetV2 expects.

Fourth, add a batch dimension. Models expect input shape (batch_size, height, width, channels). Even though you're processing a single image, you need to add a dimension at the front, transforming (224, 224, 3) to (1, 224, 3).

### Prediction Execution

Pass the preprocessed image array to the model's predict() method. This returns a NumPy array of shape (1, 3) containing three probability scores.

Convert this to a standard Python list and identify the class with the highest probability using argmax().

Map the numeric prediction to your string labels:
0 -> "healthy"
1 -> "nitrogen"
2 -> "potassium"

Return a dictionary containing both the predicted class and the confidence score (the maximum probability value).

---

## Continuous Improvement Strategy

### Collecting Production Data

Implement logging of every prediction made in production, storing the image, prediction, confidence score, and ideally user feedback (did they agree with the diagnosis?).

This production data is vastly more valuable than any training dataset because it reflects real-world conditions, crop varieties, and camera characteristics your users actually have.

### Model Retraining Pipeline

Periodically retrain your model incorporating production data where users provided feedback. This creates a feedback loop that continuously improves accuracy.

Implement A/B testing infrastructure allowing you to deploy a new model version to a subset of users, comparing its performance to the existing model before full rollout.

### Versioning Strategy

Maintain version numbers for each model iteration. Store the version number with each prediction record in the database so you can later analyze which model versions performed well or poorly.

When deploying a new model, retain the old model file temporarily, allowing you to rollback if the new version performs worse in production.

---

## Error Handling and Edge Cases

### Low Confidence Predictions

When the model's highest confidence score is below 0.7, return a result indicating uncertainty rather than committing to a specific diagnosis. Display this to users as "Inconclusive - Consider retaking image" rather than giving potentially incorrect advice.

### Invalid Image Handling

Implement detection of completely invalid images—pure black images, pure white images, or images that fail to decode. These should be rejected with clear error messages before attempting inference.

### Adversarial Input Protection

While sophisticated adversarial attacks are unlikely in agricultural applications, implement basic sanity checks: images should have reasonable dimensions (at least 100x100 pixels) and reasonable file sizes (between 10KB and 10MB).

---

## Performance Optimization

### Batch Prediction

If the backend can accumulate multiple prediction requests, processing them as a batch is more efficient than individual predictions. The model can process a batch of 8 images nearly as fast as processing 1 image due to GPU parallelization.

Consider implementing a small queue that batches requests arriving within a 100-200ms window.

### Model Quantization

For production deployment, implement post-training quantization to convert the model's 32-bit floating point weights to 8-bit integers. This reduces model size by 75% and increases inference speed by 2-4x with typically less than 1% accuracy loss.

TensorFlow provides built-in quantization tools that handle this automatically.

---

## Documentation and Testing

### Model Card

Create a model card document describing your model's capabilities, limitations, training data characteristics, performance metrics, and appropriate use cases. This is critical for responsible AI deployment.

Include information about what your model was NOT trained on—for example, if all training data was from specific crop species, note that the model may not generalize to other crops.

### Test Suite

Implement automated tests that verify the model's predictions on a fixed set of test images remain consistent. This prevents silent degradation where a code change accidentally breaks the inference pipeline without obvious errors.

---

Your machine learning model is the intelligence that transforms NutriPlot AI from a simple mapping tool into an actionable agricultural advisory system. Every decision about architecture, training, and deployment must balance accuracy, speed, and reliability to create a model that farmers can trust with consequential decisions about their crops.
