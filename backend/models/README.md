# ML Models Directory

This directory contains the trained machine learning models for nutrient deficiency detection.

## Required Model File

Place your trained Keras/TensorFlow model here:
- **Filename**: `nutriplot_model.h5`
- **Format**: Keras HDF5 format
- **Input shape**: (None, 224, 224, 3)
- **Output**: Softmax probabilities for deficiency classes

## Model Training

Your model should be trained to classify the following deficiency types:
1. Healthy
2. Nitrogen Deficiency
3. Phosphorus Deficiency
4. Potassium Deficiency
5. Magnesium Deficiency
6. Iron Deficiency
7. Calcium Deficiency

## Development Mode

If the model file is not found, the ML engine will automatically create a placeholder model using MobileNetV2 with random weights. This is ONLY for development and testing - predictions will be random!

⚠️ **Important**: Replace the placeholder with a properly trained model before production use!

## Model Architecture Recommendations

For nutrient deficiency detection, we recommend:
- **Base**: MobileNetV2 (pretrained on ImageNet)
- **Input size**: 224x224x3
- **Output**: 7 classes (softmax)
- **Training**: Fine-tune on leaf disease dataset
- **Augmentation**: Rotation, flip, brightness, contrast
- **Validation**: Use separate test set with real field images

## Example Model Training Code

```python
import tensorflow as tf
from tensorflow import keras

# Load base model
base_model = keras.applications.MobileNetV2(
    input_shape=(224, 224, 3),
    include_top=False,
    weights='imagenet',
    pooling='avg'
)

# Freeze base layers
base_model.trainable = False

# Build model
model = keras.Sequential([
    base_model,
    keras.layers.Dense(256, activation='relu'),
    keras.layers.Dropout(0.5),
    keras.layers.Dense(128, activation='relu'),
    keras.layers.Dropout(0.3),
    keras.layers.Dense(7, activation='softmax')  # 7 classes
])

# Compile
model.compile(
    optimizer=keras.optimizers.Adam(learning_rate=0.001),
    loss='categorical_crossentropy',
    metrics=['accuracy']
)

# Train
history = model.fit(
    train_dataset,
    validation_data=val_dataset,
    epochs=50,
    callbacks=[
        keras.callbacks.EarlyStopping(patience=5, restore_best_weights=True),
        keras.callbacks.ReduceLROnPlateau(patience=3)
    ]
)

# Save model
model.save('backend/models/nutriplot_model.h5')
```

## Testing Your Model

After placing your model file:

1. Run the ML test script:
   ```bash
   cd backend
   python test_ml.py
   ```

2. Check predictions with real images

3. Verify confidence scores are reasonable

4. Adjust `CONFIDENCE_THRESHOLD` in `services/ml_engine.py` if needed

## Model Version Management

Update `MODEL_VERSION` in `config.py` when you update the model:
```python
MODEL_VERSION: str = "1.0.0"  # Update this when model changes
```

This helps track which model version made each prediction.
