# NutriPlot AI - Step-by-Step Getting Started Guide

Welcome to NutriPlot AI Machine Learning module! This guide will walk you through every step.

## 📋 Prerequisites Checklist

Before starting, create these accounts (all free):

- [ ] **Google Account** - For Google Colab (free GPU)
- [ ] **Kaggle Account** - For downloading datasets (https://kaggle.com)
- [ ] **Roboflow Account** - For data preprocessing (https://roboflow.com)

---

## 🚀 Phase 1: Environment Setup (15 minutes)

### Step 1: Set Up Google Colab

1. Open your browser and go to: **https://colab.research.google.com**

2. Sign in with your Google account

3. Click **"File" → "New notebook"**

4. Rename the notebook:
   - Click on "Untitled0.ipynb" at the top
   - Rename to: **"NutriPlot_Training"**
   - This automatically saves to your Google Drive

5. Enable GPU acceleration (IMPORTANT!):
   - Click **"Runtime" → "Change runtime type"**
   - Under "Hardware accelerator", select **"T4 GPU"**
   - Click **"Save"**

6. Test GPU is working - In the first cell, paste:
   ```python
   !nvidia-smi
   ```
   - Press **Shift + Enter** to run
   - You should see GPU information displayed
   - Look for "T4" in the output

7. Mount Google Drive - In a new cell (click **"+ Code"**), paste:
   ```python
   from google.colab import drive
   drive.mount('/content/drive')
   ```
   - Press **Shift + Enter**
   - Click the link that appears and authorize access
   - You should see "Mounted at /content/drive"

8. Create workspace folder - In a new cell:
   ```python
   # Create NutriPlot workspace in Drive
   !mkdir -p "/content/drive/MyDrive/NutriPlot_ML"
   %cd "/content/drive/MyDrive/NutriPlot_ML"
   !pwd
   ```

✅ **Checkpoint:** You should see your working directory is now `/content/drive/MyDrive/NutriPlot_ML`

---

## 📊 Phase 2: Dataset Acquisition (1-2 hours)

### Step 2: Create Kaggle Account

1. Go to **https://kaggle.com**
2. Click **"Register"** or sign in with Google
3. Complete profile setup
4. Verify your phone number (required for datasets)

### Step 3: Download Kaggle API Token (Optional but recommended)

1. Click your profile picture (top right) → **"Settings"**
2. Scroll to **"API"** section
3. Click **"Create New Token"**
4. This downloads `kaggle.json` - keep it safe

### Step 4: Search for Datasets

Search Kaggle for these datasets:

**Option 1: PlantVillage Dataset** (Recommended)
- Search: "PlantVillage dataset"
- URL: https://www.kaggle.com/datasets/emmarex/plantdisease
- Size: ~500MB
- This has 38 classes, we'll filter the ones we need

**Option 2: Rice Leaf Disease**
- Search: "rice leaf disease dataset"
- Good for nitrogen/potassium proxies

**Option 3: Corn/Maize Leaf Disease**
- Search: "corn maize leaf disease"
- Multiple relevant classes

### Step 5: Download Dataset

Two methods:

**Method A: Direct Download (Easier)**
1. Open dataset page on Kaggle
2. Click **"Download"** button (top right)
3. Save ZIP file to your computer
4. Extract the ZIP file
5. Review folder structure

**Method B: Using Colab + Kaggle API (Faster for large datasets)**
```python
# In Colab, upload your kaggle.json
from google.colab import files
files.upload()  # Select kaggle.json

# Set up Kaggle API
!mkdir -p ~/.kaggle
!cp kaggle.json ~/.kaggle/
!chmod 600 ~/.kaggle/kaggle.json

# Download dataset (example)
!kaggle datasets download -d emmarex/plantdisease
!unzip plantdisease.zip -d raw_data/
```

### Step 6: Explore Dataset

```python
import os
from collections import Counter

# Explore structure
!ls raw_data/

# Count images per class
def count_images(directory):
    for root, dirs, files in os.walk(directory):
        if files:
            images = [f for f in files if f.lower().endswith(('.jpg', '.jpeg', '.png'))]
            if images:
                print(f"{root}: {len(images)} images")

count_images('raw_data/')
```

### Step 7: Map Classes to Target Categories

Review the classes and identify which map to:
- **Healthy** → Classes with "healthy" in name
- **Nitrogen Deficiency** → Classes with yellowing, chlorosis
- **Potassium Deficiency** → Classes with brown edges, necrosis

**Example mapping:**
```
PlantVillage → Our Classes
├── *Healthy → Healthy
├── *Early_blight (yellow spots) → Nitrogen
├── *Bacterial_spot (brown) → Potassium
└── ... (filter relevant ones)
```

✅ **Checkpoint:** You should have:
- Downloaded dataset (at least 1000+ images)
- Identified relevant classes
- Понял how to map to 3 target classes

---

## 🎨 Phase 3: Data Preparation with Roboflow (1-2 hours)

### Step 8: Create Roboflow Project

1. Go to **https://roboflow.com**
2. Sign up (free account) with Google
3. Click **"Create New Project"**
4. Project settings:
   - **Project Name:** "NutriPlot-Deficiency-Detection"
   - **Project Type:** Select **"Classification"** (NOT Object Detection!)
   - **Classification Type:** Single-label
   - Click **"Create Project"**

### Step 9: Upload Images

1. Click **"Upload Data"**
2. Two options:

**Option A: Upload from computer**
- Select your organized images
- Make sure each class is in its own folder:
  ```
  healthy/
  nitrogen/
  potassium/
  ```
- Drag and drop folders into Roboflow
- Roboflow will automatically label based on folder name

**Option B: Upload from web (if using Colab)**
- Use Roboflow's API or web upload

3. Wait for upload to complete
4. Review uploaded images in Roboflow

### Step 10: Review and Clean Data

1. Click on **"Annotate"** or **"Images"**
2. Review each image:
   - Check labels are correct
   - Remove blurry/corrupted images
   - Remove duplicates
   - Delete irrelevant images
3. Aim for:
   - Minimum 300 images per class
   - Balanced classes (similar counts)

### Step 11: Configure Preprocessing

1. Click **"Generate"** → **"Preprocessing"**
2. Applied these settings:
   - ✅ **Resize:** 224x224 (Stretch)
   - ✅ **Auto-Orient:** Yes (removes EXIF rotation)
   - ⬜ **Grayscale:** No
   - ⬜ **Auto-Adjust Contrast:** Optional (try both ways)
3. Click **"Continue"**

### Step 12: Configure Augmentation

1. In **"Augmentation"** section:
   - **Rotation:** ±15 degrees
   - **Brightness:** ±20%
   - **Exposure:** ±15%
   - **Blur:** Up to 1px (optional)
   - **Noise:** Up to 2% (optional)
   - **Saturation:** ±15%
   - **Hue:** ±5 degrees (optional)
   - **Flip:** Horizontal only
   - **Crop:** 0-5% (optional)

2. Set **Augmentation Multiplier:** 3x
   - This creates 3 augmented versions of each image
   - Effectively 3-4x more training data!

3. Click **"Continue"**

### Step 13: Train/Validation/Test Split

1. Set split ratios:
   - **Training:** 70%
   - **Validation:** 20%
   - **Test:** 10%

2. Click **"Generate"**

3. Wait for generation (~5-10 minutes)

### Step 14: Export Dataset

1. Once generated, click **"Export"**
2. Format options - select **"Folder Structure"**
3. Click **"Download ZIP"**
4. Save to your computer

5. Extract the ZIP file
6. Verify structure:
   ```
   train/
     ├── healthy/
     ├── nitrogen/
     └── potassium/
   valid/
     ├── healthy/
     ├── nitrogen/
     └── potassium/
   test/
     ├── healthy/
     ├── nitrogen/
     └── potassium/
   ```

✅ **Checkpoint:** You should have:
- Roboflow project created
- Dataset uploaded and cleaned
- Augmentation configured
- Dataset downloaded with train/valid/test splits

---

## 🤖 Phase 4: Model Training in Colab (30-45 minutes)

### Step 15: Upload Dataset to Colab

1. In Colab, upload the dataset ZIP:
   ```python
   from google.colab import files
   uploaded = files.upload()  # Select your Roboflow export ZIP
   ```

2. Unzip dataset:
   ```python
   !unzip [your-dataset-name].zip -d dataset/
   !ls dataset/
   ```

3. Verify structure:
   ```python
   !tree dataset/ -L 2  # or use ls -R
   ```

### Step 16: Install Dependencies

```python
# Already installed in Colab, but verify versions
import tensorflow as tf
print(f"TensorFlow version: {tf.__version__}")

import numpy as np
import matplotlib.pyplot as plt
from sklearn.metrics import classification_report, confusion_matrix
import seaborn as sns

print("All imports successful!")
```

### Step 17: Follow the Training Notebook

Now, open the training notebook file from this repository:
- File: **`ml/notebooks/COLAB_TRAINING_NOTEBOOK.md`**
- This has all the code cells ready to run
- Simply copy-paste each cell into Colab and run

OR download the complete notebook:
```python
# Download our training notebook template
!wget https://raw.githubusercontent.com/Govern0r111/NutriPlot-AI/main/ml/notebooks/training_template.ipynb
```

### Step 18: Monitor Training

- Watch accuracy increase each epoch
- Target: Validation accuracy > 85%
- Training takes ~15-20 minutes on T4 GPU
- Save the best model automatically

✅ **Checkpoint:** Training completed, model saved

---

## 📥 Phase 5: Download and Test Model (15 minutes)

### Step 19: Download Trained Model

From Colab:
```python
from google.colab import files

# Download the model
files.download('nutriplot_model_v1.h5')

# Download training history plots
files.download('training_history.png')
files.download('confusion_matrix.png')
```

### Step 20: Save Model to Your Local ML Folder

1. Move downloaded files to:
   ```
   ml/models/nutriplot_model_v1.h5
   ml/results/plots/training_history.png
   ml/results/plots/confusion_matrix.png
   ```

### Step 21: Test Inference Locally

Open terminal in your project root:

```powershell
cd ml
python scripts/inference.py --image [path-to-test-image.jpg] --model models/nutriplot_model_v1.h5
```

Example output:
```
==================================================
PREDICTION RESULTS
==================================================
Predicted Class: Nitrogen Deficiency
Confidence: 92.34%
Confident: ✓ Yes
Inference Time: 234.56 ms
...
==================================================
```

✅ **Checkpoint:** Model works locally!

---

## 🔗 Phase 6: Integration with Backend (Ask Person 1)

### Step 22: Copy Model to Backend

```powershell
# From project root
copy ml\models\nutriplot_model_v1.h5 backend\models\
```

### Step 23: Update Backend Configuration

The backend already has `ml_engine.py` set up. Coordinate with Person 1 (Backend) to:
1. Verify model path in `config.py`
2. Update class labels if needed
3. Test API endpoint

### Step 24: Test End-to-End

Once backend is running:
```powershell
# Test the API
curl -X POST http://localhost:8000/api/scans/ \
  -F "image=@test_leaf.jpg" \
  -H "Authorization: Bearer YOUR_TOKEN"
```

✅ **Complete!** Your ML model is trained and integrated!

---

## 📝 Phase 7: Documentation

### Step 25: Update Model Card

Edit `ml/docs/model_card.md` and fill in:
- Training date
- Dataset sizes
- Performance metrics
- Per-class accuracy

### Step 26: Log Training Experiment

Edit `ml/docs/training_log.md` and document:
- Hyperparameters used
- Results obtained
- Observations
- Issues encountered

✅ **All Done!** Your ML work is complete and documented.

---

## 🎯 Success Checklist

Mark off as you complete:

- [ ] Google Colab set up with GPU
- [ ] Kaggle account created
- [ ] Dataset downloaded (1000+ images)
- [ ] Roboflow project created
- [ ] Data cleaned and labeled
- [ ] Augmentation configured
- [ ] Dataset exported
- [ ] Model training completed
- [ ] Model accuracy ≥ 85%
- [ ] Model downloaded from Colab
- [ ] Local inference test successful
- [ ] Model copied to backend folder
- [ ] Backend integration tested
- [ ] Model card completed
- [ ] Training log updated

---

## ❓ Troubleshooting

### "GPU not available"
- Go to Runtime → Change runtime type → Select T4 GPU
- Restart runtime: Runtime → Restart runtime

### "Out of memory"
- Reduce batch_size from 32 to 16
- Restart runtime to clear memory

### "Model accuracy too low (<80%)"
- Check data quality - remove bad images
- Ensure classes are balanced
- Increase training epochs
- Add more augmentation
- See Phase 8 notes in [PROGRESS_TRACKER.md](PROGRESS_TRACKER.md)

### "Training very slow"
- Verify GPU is enabled (run !nvidia-smi)
- Check GPU usage: !nvidia-smi -l 1
- Reduce image size or batch size if needed

### "Cannot download from Colab"
- Files too large? Upload to Google Drive instead
- Right-click file in Colab file browser → Download

---

## 📚 Next Steps

After completing this guide:
1. Monitor model performance in production
2. Collect user feedback
3. Plan for retraining with more data
4. Consider expanding to more deficiency types

---

**Questions?** Check [PROGRESS_TRACKER.md](PROGRESS_TRACKER.md) for detailed phase-by-phase tracking.

**Need help?** Contact your teammates:
- Person 1 (Backend): For API integration
- Person 2 (Frontend): For UI integration
- Check ML documentation in [docs/](docs/)

Good luck! 🚀🌱
