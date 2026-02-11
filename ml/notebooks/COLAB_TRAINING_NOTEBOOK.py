# =============================================================================
# NutriPlot AI - Complete Training Notebook for Google Colab
# =============================================================================
# 
# Instructions:
# 1. Copy each cell block below into separate cells in Google Colab
# 2. Run cells in order (Shift + Enter)
# 3. Wait for each cell to complete before moving to next
# 4. Cells are marked with: # CELL X: Description
#
# Requirements:
# - Google Colab with T4 GPU enabled
# - Dataset uploaded (train/valid/test folders)
#
# =============================================================================

# =============================================================================
# CELL 1: Setup and Verify GPU
# =============================================================================

# Check TensorFlow version
import tensorflow as tf
print(f"TensorFlow version: {tf.__version__}")

# Check GPU availability
print(f"\nGPU Available: {tf.config.list_physical_devices('GPU')}")

# Run nvidia-smi to see GPU details
!nvidia-smi

# Expected output: Should show T4 or other GPU


# =============================================================================
# CELL 2: Mount Google Drive
# =============================================================================

from google.colab import drive
drive.mount('/content/drive')

# Create workspace
!mkdir -p "/content/drive/MyDrive/NutriPlot_ML"
%cd "/content/drive/MyDrive/NutriPlot_ML"

print("\nCurrent directory:")
!pwd


# =============================================================================
# CELL 3: Import Required Libraries
# =============================================================================

import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from datetime import datetime
import json
import os

# TensorFlow and Keras
import tensorflow as tf
from tensorflow import keras
from tensorflow.keras import layers
from tensorflow.keras.applications import MobileNetV2
from tensorflow.keras.preprocessing.image import ImageDataGenerator
from tensorflow.keras.callbacks import ModelCheckpoint, EarlyStopping, ReduceLROnPlateau

# Metrics
from sklearn.metrics import classification_report, confusion_matrix

# Set random seeds for reproducibility
np.random.seed(42)
tf.random.set_seed(42)

print("All libraries imported successfully!")
print(f"Keras version: {keras.__version__}")


# =============================================================================
# CELL 4: Upload Dataset (Choose One Method)
# =============================================================================

# METHOD A: Upload ZIP file from your computer
from google.colab import files

print("Please upload your dataset ZIP file...")
uploaded = files.upload()

# Get the filename
zip_filename = list(uploaded.keys())[0]
print(f"\nUploaded: {zip_filename}")

# Unzip
!unzip -q {zip_filename} -d dataset/
print("Dataset extracted to 'dataset/' folder")

# METHOD B: If already in Google Drive, just specify the path
# dataset_path = "/content/drive/MyDrive/NutriPlot_ML/dataset"

# Verify structure
print("\nDataset structure:")
!ls -R dataset/ | head -30


# =============================================================================
# CELL 5: Configure Paths and Parameters
# =============================================================================

# Dataset paths (adjust if your structure is different)
TRAIN_DIR = 'dataset/train'
VALID_DIR = 'dataset/valid'
TEST_DIR = 'dataset/test'

# Verify paths exist
for path in [TRAIN_DIR, VALID_DIR, TEST_DIR]:
    if os.path.exists(path):
        print(f"✓ Found: {path}")
        # Count images
        total = sum([len(files) for r, d, files in os.walk(path)])
        print(f"  Images: {total}")
    else:
        print(f"✗ Missing: {path}")

# Model parameters
IMG_SIZE = (224, 224)  # MobileNetV2 input size
BATCH_SIZE = 32
EPOCHS = 20
LEARNING_RATE = 0.001
DROPOUT_RATE = 0.3

# Class names (should match your folder names)
CLASS_NAMES = ['healthy', 'nitrogen', 'potassium']
NUM_CLASSES = len(CLASS_NAMES)

print(f"\nConfiguration:")
print(f"Image Size: {IMG_SIZE}")
print(f"Batch Size: {BATCH_SIZE}")
print(f"Epochs: {EPOCHS}")
print(f"Learning Rate: {LEARNING_RATE}")
print(f"Number of Classes: {NUM_CLASSES}")
print(f"Classes: {CLASS_NAMES}")


# =============================================================================
# CELL 6: Create Data Generators
# =============================================================================

# Training data generator (with augmentation already done, just rescale)
train_datagen = ImageDataGenerator(
    rescale=1./255,
    # Optional: add more augmentation here if not done in Roboflow
    # rotation_range=15,
    # width_shift_range=0.1,
    # height_shift_range=0.1,
    # horizontal_flip=True,
    # brightness_range=[0.8, 1.2]
)

# Validation and test generators (no augmentation)
valid_datagen = ImageDataGenerator(rescale=1./255)
test_datagen = ImageDataGenerator(rescale=1./255)

# Create generators
train_generator = train_datagen.flow_from_directory(
    TRAIN_DIR,
    target_size=IMG_SIZE,
    batch_size=BATCH_SIZE,
    class_mode='categorical',
    shuffle=True,
    seed=42
)

valid_generator = valid_datagen.flow_from_directory(
    VALID_DIR,
    target_size=IMG_SIZE,
    batch_size=BATCH_SIZE,
    class_mode='categorical',
    shuffle=False
)

test_generator = test_datagen.flow_from_directory(
    TEST_DIR,
    target_size=IMG_SIZE,
    batch_size=BATCH_SIZE,
    class_mode='categorical',
    shuffle=False
)

print("Data generators created!")
print(f"\nClass indices: {train_generator.class_indices}")
print(f"Training batches: {len(train_generator)}")
print(f"Validation batches: {len(valid_generator)}")
print(f"Test batches: {len(test_generator)}")


# =============================================================================
# CELL 7: Visualize Sample Images
# =============================================================================

# Get a batch of training images
sample_images, sample_labels = next(train_generator)

# Plot 9 sample images
plt.figure(figsize=(12, 12))
for i in range(9):
    plt.subplot(3, 3, i + 1)
    plt.imshow(sample_images[i])
    class_idx = np.argmax(sample_labels[i])
    plt.title(f"Class: {CLASS_NAMES[class_idx]}")
    plt.axis('off')

plt.tight_layout()
plt.savefig('sample_images.png', dpi=150, bbox_inches='tight')
plt.show()

print("Sample images displayed and saved!")


# =============================================================================
# CELL 8: Build Model Architecture
# =============================================================================

# Load pre-trained MobileNetV2 as base model
base_model = MobileNetV2(
    input_shape=(224, 224, 3),
    include_top=False,  # Remove classification head
    weights='imagenet'   # Use ImageNet pre-trained weights
)

# Freeze base model layers
base_model.trainable = False

print(f"Base model loaded: MobileNetV2")
print(f"Base model has {len(base_model.layers)} layers")
print(f"Trainable: {base_model.trainable}")

# Build complete model
model = keras.Sequential([
    # Base model
    base_model,
    
    # Classification head
    layers.GlobalAveragePooling2D(),
    layers.Dense(128, activation='relu', name='dense_hidden'),
    layers.Dropout(DROPOUT_RATE, name='dropout'),
    layers.Dense(NUM_CLASSES, activation='softmax', name='output')
], name='NutriPlot_Model')

# Print model summary
model.summary()

print(f"\nTotal parameters: {model.count_params():,}")
trainable_params = sum([tf.size(w).numpy() for w in model.trainable_weights])
print(f"Trainable parameters: {trainable_params:,}")


# =============================================================================
# CELL 9: Compile Model
# =============================================================================

# Compile model
model.compile(
    optimizer=keras.optimizers.Adam(learning_rate=LEARNING_RATE),
    loss='categorical_crossentropy',
    metrics=['accuracy']
)

print("Model compiled successfully!")
print(f"Optimizer: Adam (lr={LEARNING_RATE})")
print(f"Loss function: categorical_crossentropy")
print(f"Metrics: accuracy")


# =============================================================================
# CELL 10: Setup Callbacks
# =============================================================================

# Create callbacks directory
!mkdir -p checkpoints

# ModelCheckpoint - Save best model
checkpoint_callback = ModelCheckpoint(
    filepath='checkpoints/best_model.h5',
    monitor='val_accuracy',
    save_best_only=True,
    mode='max',
    verbose=1
)

# EarlyStopping - Stop if no improvement
early_stopping = EarlyStopping(
    monitor='val_accuracy',
    patience=5,
    restore_best_weights=True,
    verbose=1
)

# ReduceLROnPlateau - Reduce learning rate if plateauing
reduce_lr = ReduceLROnPlateau(
    monitor='val_loss',
    factor=0.5,
    patience=3,
    min_lr=1e-7,
    verbose=1
)

callbacks = [checkpoint_callback, early_stopping, reduce_lr]

print("Callbacks configured:")
print("✓ ModelCheckpoint - saves best model")
print("✓ EarlyStopping - stops if no improvement for 5 epochs")
print("✓ ReduceLROnPlateau - reduces LR if loss plateaus")


# =============================================================================
# CELL 11: Train Model (This takes ~15-20 minutes)
# =============================================================================

print("="*70)
print("STARTING TRAINING")
print("="*70)
print(f"Epochs: {EPOCHS}")
print(f"Training on: {len(train_generator) * BATCH_SIZE} images")
print(f"Validating on: {len(valid_generator) * BATCH_SIZE} images")
print("="*70)

# Train model
history = model.fit(
    train_generator,
    epochs=EPOCHS,
    validation_data=valid_generator,
    callbacks=callbacks,
    verbose=1
)

print("\n" + "="*70)
print("TRAINING COMPLETE!")
print("="*70)


# =============================================================================
# CELL 12: Plot Training History
# =============================================================================

# Extract history
train_acc = history.history['accuracy']
val_acc = history.history['val_accuracy']
train_loss = history.history['loss']
val_loss = history.history['val_loss']
epochs_range = range(1, len(train_acc) + 1)

# Create figure with 2 subplots
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 5))

# Plot accuracy
ax1.plot(epochs_range, train_acc, label='Training Accuracy', marker='o')
ax1.plot(epochs_range, val_acc, label='Validation Accuracy', marker='s')
ax1.set_xlabel('Epoch')
ax1.set_ylabel('Accuracy')
ax1.set_title('Training and Validation Accuracy')
ax1.legend()
ax1.grid(True, alpha=0.3)

# Plot loss
ax2.plot(epochs_range, train_loss, label='Training Loss', marker='o')
ax2.plot(epochs_range, val_loss, label='Validation Loss', marker='s')
ax2.set_xlabel('Epoch')
ax2.set_ylabel('Loss')
ax2.set_title('Training and Validation Loss')
ax2.legend()
ax2.grid(True, alpha=0.3)

plt.tight_layout()
plt.savefig('training_history.png', dpi=150, bbox_inches='tight')
plt.show()

# Print final metrics
print(f"\nFinal Training Accuracy: {train_acc[-1]:.4f} ({train_acc[-1]*100:.2f}%)")
print(f"Final Validation Accuracy: {val_acc[-1]:.4f} ({val_acc[-1]*100:.2f}%)")
print(f"Best Validation Accuracy: {max(val_acc):.4f} ({max(val_acc)*100:.2f}%)")
print(f"Best Epoch: {val_acc.index(max(val_acc)) + 1}")


# =============================================================================
# CELL 13: Evaluate on Test Set
# =============================================================================

print("="*70)
print("EVALUATING ON TEST SET")
print("="*70)

# Evaluate
test_loss, test_accuracy = model.evaluate(test_generator, verbose=1)

print(f"\nTest Loss: {test_loss:.4f}")
print(f"Test Accuracy: {test_accuracy:.4f} ({test_accuracy*100:.2f}%)")

if test_accuracy >= 0.85:
    print("✓ SUCCESS: Model meets target accuracy (≥85%)")
else:
    print("⚠ Warning: Model below target accuracy. Consider retraining with:")
    print("  - More data")
    print("  - More epochs")
    print("  - Different hyperparameters")


# =============================================================================
# CELL 14: Generate Predictions for Confusion Matrix
# =============================================================================

# Reset test generator
test_generator.reset()

# Generate predictions
print("Generating predictions on test set...")
predictions = model.predict(test_generator, verbose=1)
predicted_classes = np.argmax(predictions, axis=1)

# Get true labels
true_classes = test_generator.classes

# Get class labels
class_labels = list(test_generator.class_indices.keys())

print(f"\nTotal test samples: {len(true_classes)}")
print(f"Predictions shape: {predictions.shape}")


# =============================================================================
# CELL 15: Create Confusion Matrix
# =============================================================================

# Compute confusion matrix
cm = confusion_matrix(true_classes, predicted_classes)

# Plot confusion matrix
plt.figure(figsize=(10, 8))
sns.heatmap(
    cm, 
    annot=True, 
    fmt='d', 
    cmap='Blues',
    xticklabels=class_labels,
    yticklabels=class_labels,
    cbar_kws={'label': 'Count'}
)
plt.title('Confusion Matrix', fontsize=16, pad=20)
plt.ylabel('True Label', fontsize=12)
plt.xlabel('Predicted Label', fontsize=12)
plt.tight_layout()
plt.savefig('confusion_matrix.png', dpi=150, bbox_inches='tight')
plt.show()

# Print confusion matrix analysis
print("\nConfusion Matrix:")
print(cm)
print("\nInterpretation:")
for i, true_label in enumerate(class_labels):
    for j, pred_label in enumerate(class_labels):
        if i != j and cm[i][j] > 0:
            print(f"  {cm[i][j]} '{true_label}' samples misclassified as '{pred_label}'")


# =============================================================================
# CELL 16: Classification Report
# =============================================================================

# Generate detailed classification report
report = classification_report(
    true_classes, 
    predicted_classes, 
    target_names=class_labels,
    digits=4
)

print("="*70)
print("CLASSIFICATION REPORT")
print("="*70)
print(report)
print("="*70)

# Save report to file
with open('classification_report.txt', 'w') as f:
    f.write(report)

# Convert to dict for JSON
report_dict = classification_report(
    true_classes, 
    predicted_classes, 
    target_names=class_labels,
    output_dict=True
)


# =============================================================================
# CELL 17: Test Inference Speed
# =============================================================================

import time

# Get a single test image
test_image, test_label = next(test_generator)
single_image = test_image[0:1]  # Take first image

# Warm-up (first inference is slower)
_ = model.predict(single_image, verbose=0)

# Time multiple inferences
num_tests = 100
times = []

for _ in range(num_tests):
    start = time.time()
    _ = model.predict(single_image, verbose=0)
    times.append((time.time() - start) * 1000)  # Convert to ms

avg_time = np.mean(times)
std_time = np.std(times)

print(f"\nInference Speed Test ({num_tests} runs):")
print(f"Average: {avg_time:.2f} ms")
print(f"Std Dev: {std_time:.2f} ms")
print(f"Min: {min(times):.2f} ms")
print(f"Max: {max(times):.2f} ms")

if avg_time < 1000:
    print("✓ Inference speed meets target (<1 second)")


# =============================================================================
# CELL 18: Save Final Model
# =============================================================================

# Save model
final_model_path = 'nutriplot_model_v1.h5'
model.save(final_model_path)
print(f"✓ Model saved: {final_model_path}")

# Check file size
model_size_mb = os.path.getsize(final_model_path) / (1024 * 1024)
print(f"Model size: {model_size_mb:.2f} MB")

# Create model metadata
metadata = {
    "model_name": "NutriPlot Nutrient Deficiency Detector",
    "version": "v1.0",
    "training_date": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
    "architecture": "MobileNetV2 + Custom Head",
    "input_shape": [224, 224, 3],
    "num_classes": NUM_CLASSES,
    "class_labels": {i: name for i, name in enumerate(class_labels)},
    "hyperparameters": {
        "batch_size": BATCH_SIZE,
        "epochs": EPOCHS,
        "learning_rate": LEARNING_RATE,
        "dropout_rate": DROPOUT_RATE
    },
    "performance": {
        "test_accuracy": float(test_accuracy),
        "test_loss": float(test_loss),
        "best_val_accuracy": float(max(val_acc)),
        "avg_inference_time_ms": float(avg_time)
    },
    "dataset_info": {
        "train_samples": len(train_generator) * BATCH_SIZE,
        "val_samples": len(valid_generator) * BATCH_SIZE,
        "test_samples": len(test_generator) * BATCH_SIZE
    },
    "classification_report": report_dict
}

# Save metadata
with open('model_info.json', 'w') as f:
    json.dump(metadata, f, indent=2)

print("✓ Model metadata saved: model_info.json")


# =============================================================================
# CELL 19: Download Model Files
# =============================================================================

from google.colab import files

print("Downloading files to your computer...")
print("(This may take a minute for the model file)")

# Download main files
files.download(final_model_path)
files.download('model_info.json')
files.download('training_history.png')
files.download('confusion_matrix.png')
files.download('classification_report.txt')
files.download('sample_images.png')

print("\n✓ All files downloaded!")
print("\nNext steps:")
print("1. Save the model to your project: ml/models/nutriplot_model_v1.h5")
print("2. Save plots to: ml/results/plots/")
print("3. Test locally with: python ml/scripts/inference.py")
print("4. Copy to backend: backend/models/nutriplot_model_v1.h5")


# =============================================================================
# CELL 20: Summary and Next Steps
# =============================================================================

print("\n" + "="*70)
print("TRAINING SESSION COMPLETE!")
print("="*70)

print(f"\n📊 Final Results:")
print(f"   Test Accuracy: {test_accuracy*100:.2f}%")
print(f"   Test Loss: {test_loss:.4f}")
print(f"   Inference Speed: {avg_time:.2f} ms")
print(f"   Model Size: {model_size_mb:.2f} MB")

print(f"\n📁 Files Created:")
print(f"   ✓ nutriplot_model_v1.h5 - Trained model")
print(f"   ✓ model_info.json - Model metadata")
print(f"   ✓ training_history.png - Training curves")
print(f"   ✓ confusion_matrix.png - Confusion matrix")
print(f"   ✓ classification_report.txt - Detailed metrics")

print(f"\n✅ Next Steps:")
print(f"   1. Review classification report and confusion matrix")
print(f"   2. Test model with new images using inference script")
print(f"   3. Copy model to backend folder for API integration")
print(f"   4. Update model_card.md with results")
print(f"   5. Log experiment in training_log.md")

print(f"\n🎯 Success Criteria:")
criteria = [
    ("Test Accuracy ≥ 85%", test_accuracy >= 0.85),
    ("Inference Time < 1s", avg_time < 1000),
    ("Model Size < 50 MB", model_size_mb < 50),
]

for criterion, passed in criteria:
    status = "✓" if passed else "✗"
    print(f"   {status} {criterion}")

if all([c[1] for c in criteria]):
    print("\n🎉 All success criteria met! Ready for production!")
else:
    print("\n⚠️  Some criteria not met. Review and consider retraining.")

print("\n" + "="*70)
print("Thank you for training with NutriPlot AI! 🌱")
print("="*70)

# =============================================================================
# END OF NOTEBOOK
# =============================================================================
