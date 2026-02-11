# Dataset Documentation

## Overview
This folder contains datasets for training the nutrient deficiency detection model.

## Target Classes
1. **Healthy** - Normal, healthy plant leaves
2. **Nitrogen Deficiency** - Yellowing leaves, chlorosis
3. **Potassium Deficiency** - Brown edges, leaf necrosis

## Data Sources

### Recommended Datasets (Kaggle)
1. **PlantVillage Dataset**
   - URL: https://www.kaggle.com/datasets/emmarex/plantdisease
   - Classes to use: Healthy, diseases with yellowing (nitrogen proxy), diseases with browning (potassium proxy)
   
2. **Rice Leaf Disease Dataset**
   - URL: https://www.kaggle.com/datasets/minhhuy2810/rice-diseases-image-dataset
   - Focus on bacterial blight and blast patterns
   
3. **Corn/Maize Leaf Disease Dataset**
   - URL: https://www.kaggle.com/datasets/smaranjitghose/corn-or-maize-leaf-disease-dataset
   - Use gray leaf spot for potassium deficiency proxy

### Alternative: Create Your Own
- Use Roboflow Universe to find pre-labeled datasets
- Collect images from agricultural extension services
- Search Google Images with proper licensing

## Folder Structure

```
data/
├── raw/                          # Original downloaded datasets
│   ├── plantvillage/
│   ├── rice_diseases/
│   └── corn_diseases/
└── processed/                    # After Roboflow processing
    ├── train/
    │   ├── healthy/
    │   ├── nitrogen/
    │   └── potassium/
    ├── valid/
    │   ├── healthy/
    │   ├── nitrogen/
    │   └── potassium/
    └── test/
        ├── healthy/
        ├── nitrogen/
        └── potassium/
```

## Data Collection Steps

1. **Download from Kaggle**
   - Create Kaggle account
   - Search for datasets
   - Download ZIP files to `raw/`

2. **Manual Organization**
   - Extract datasets
   - Review images
   - Sort into 3 categories
   - Remove irrelevant/corrupted images

3. **Upload to Roboflow**
   - Create Roboflow project (Classification)
   - Upload organized images
   - Verify labels
   - Configure augmentation
   - Export with 70/20/10 split

4. **Download Processed Data**
   - Download from Roboflow
   - Extract to `processed/`
   - Verify split distribution

## Minimum Requirements

- **Total images**: 1000+ (aim for 2000+)
- **Per class**: 300+ images minimum
- **Balance**: Try to keep classes roughly equal
- **Quality**: Clear, focused leaf images
- **Diversity**: Multiple plant species, lighting conditions

## Data Augmentation (Roboflow)

Apply these augmentations to expand dataset:
- Rotation: ±15 degrees
- Brightness: ±20%
- Contrast: ±15%
- Saturation: ±15%
- Horizontal flip: Yes
- Augmentation multiplier: 3x

## License and Attribution

Document source datasets and their licenses:
- PlantVillage: CC0 Public Domain
- Other datasets: Check individual licenses
- Attribute properly in publications

## Current Status

- [ ] Kaggle account created
- [ ] Roboflow account created
- [ ] Datasets downloaded
- [ ] Images organized
- [ ] Uploaded to Roboflow
- [ ] Augmentation configured
- [ ] Dataset exported
- [ ] Downloaded to processed/
