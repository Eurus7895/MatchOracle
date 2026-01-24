# Data Management Guide

This guide explains how MatchOracle handles data for development and production.

## Overview

MatchOracle uses a **download-on-demand** approach:
- Data is **not committed** to Git (too large)
- Scripts **download data** from public sources
- Data is cached locally after first download

## Data Sources

### Primary Sources

1. **International Football Results** (1872-2024)
   - Source: GitHub (martj42/international_results)
   - Size: ~6MB
   - Contains: 45,000+ international matches
   - URL: https://github.com/martj42/international_results

2. **FIFA World Rankings**
   - Source: GitHub (martj42/international_results)
   - Size: ~2MB
   - Contains: Historical rankings for 200+ teams
   - URL: https://github.com/martj42/international_results

3. **World Cup Data** (Optional)
   - Source: GitHub (jfjelstul/worldcup)
   - Size: ~1MB
   - Contains: All World Cup matches since 1930

### Why Not Commit Data?

❌ **Don't commit large data because:**
- Git repos become slow and bloated
- GitHub has 100MB file size limit
- Slows down clones for all users
- Version control is inefficient for binary data

✅ **Instead, download on demand:**
- Fast Git operations
- Always get latest data
- Easy to update data sources
- No Git LFS fees

## Local Development

### First Time Setup

```bash
# 1. Clone repository
git clone https://github.com/Eurus7895/MatchOracle
cd MatchOracle

# 2. Install dependencies
pip install -r requirements.txt

# 3. Download real data (one-time, ~30 seconds)
python get_real_data.py

# 4. Train model
python train_model.py

# 5. Run app
python app.py
```

### Data Directory Structure

```
data/
├── raw/                        # Raw downloaded data
│   ├── international_results.csv  (~6MB, gitignored)
│   ├── fifa_rankings.csv          (~2MB, gitignored)
│   └── world_cup_matches.csv      (~1MB, gitignored)
├── processed/                  # Cleaned data
│   ├── matches_clean.csv          (gitignored)
│   ├── rankings_clean.csv         (gitignored)
│   └── training_data.csv          (gitignored)
└── models/                     # Trained models
    ├── model_random_forest_*.pkl  (gitignored)
    └── feature_engineer_*.pkl     (gitignored)
```

### Updating Data

```bash
# Re-download latest data
python get_real_data.py

# Retrain with new data
python train_model.py
```

## Production Deployment

### Heroku Deployment

Heroku automatically handles data:

1. **On first deploy:**
   - App starts
   - No trained model found
   - `app.py` automatically runs `train_model.py`
   - Downloads data, trains model, starts server

2. **Startup time:**
   - First deploy: ~5-7 minutes (data download + training)
   - Subsequent restarts: ~30 seconds (model cached)

### Pre-training Models (Recommended)

To avoid Heroku timeouts, pre-train locally:

```bash
# 1. Download data and train locally
python get_real_data.py
python train_model.py

# 2. Commit the trained model (exception to the rule)
git add data/models/model_*.pkl
git add data/models/feature_engineer_*.pkl
git commit -m "Add pre-trained model"

# 3. Deploy
git push heroku main

# Now Heroku loads existing model (fast!)
```

**Update `.gitignore` to allow trained models:**
```gitignore
# Models
data/models/*.pkl
# But allow specific model files
!data/models/model_production_*.pkl
!data/models/feature_engineer_production_*.pkl
```

## Alternative: External Storage

For larger projects, use cloud storage:

### Option 1: AWS S3

```python
# scripts/download_from_s3.py
import boto3
import os

s3 = boto3.client('s3',
    aws_access_key_id=os.getenv('AWS_ACCESS_KEY_ID'),
    aws_secret_access_key=os.getenv('AWS_SECRET_ACCESS_KEY')
)

# Download data
s3.download_file(
    'matchoracle-data',
    'international_results.csv',
    'data/raw/international_results.csv'
)
```

**Heroku setup:**
```bash
heroku config:set AWS_ACCESS_KEY_ID=your_key
heroku config:set AWS_SECRET_ACCESS_KEY=your_secret
```

### Option 2: Google Cloud Storage

```python
from google.cloud import storage

client = storage.Client()
bucket = client.bucket('matchoracle-data')
blob = bucket.blob('international_results.csv')
blob.download_to_filename('data/raw/international_results.csv')
```

### Option 3: Dropbox/Google Drive

For smaller projects:
- Upload data to shared folder
- Get public download link
- Update download URLs in script

## Git LFS (Alternative Approach)

For medium-sized data (< 2GB):

```bash
# Install Git LFS
git lfs install

# Track data files
git lfs track "data/raw/*.csv"
git lfs track "data/models/*.pkl"

# Commit tracking file
git add .gitattributes
git commit -m "Add Git LFS tracking"

# Normal git operations
git add data/raw/international_results.csv
git commit -m "Add training data"
git push
```

**Pros:**
- Simple to use
- Works like regular Git
- Version control for data

**Cons:**
- Costs money beyond 1GB free tier
- Slower clones
- Not ideal for frequently changing data

## Data Versioning

### Option 1: DVC (Data Version Control)

```bash
# Install DVC
pip install dvc

# Initialize
dvc init

# Track data
dvc add data/raw/international_results.csv

# Commit DVC file (tiny)
git add data/raw/international_results.csv.dvc
git commit -m "Track data with DVC"

# Push data to remote storage
dvc push
```

### Option 2: MLflow

Already configured in `config/model_config.yaml`:

```python
import mlflow

# Log data
mlflow.log_artifact("data/raw/international_results.csv")

# Log model
mlflow.sklearn.log_model(model, "random_forest")

# Log metrics
mlflow.log_metrics({"accuracy": 0.72})
```

## Best Practices

### ✅ Do's

1. **Keep Git clean:** Don't commit large files
2. **Document sources:** Always document where data comes from
3. **Automate downloads:** Use scripts, not manual downloads
4. **Version schemas:** Commit data schemas, not data
5. **Cache locally:** Don't re-download unnecessarily
6. **Use .gitignore:** Properly configure ignored files

### ❌ Don'ts

1. **Don't commit raw data** (unless < 1MB)
2. **Don't commit trained models** (unless for production)
3. **Don't use manual downloads** (automate everything)
4. **Don't forget to document** (others need to reproduce)
5. **Don't ignore security** (never commit API keys in data)

## Security Considerations

### Sensitive Data

If your data contains sensitive information:

1. **Encrypt data at rest:**
   ```bash
   # Encrypt
   openssl enc -aes-256-cbc -salt -in data.csv -out data.csv.enc

   # Decrypt
   openssl enc -aes-256-cbc -d -in data.csv.enc -out data.csv
   ```

2. **Use environment variables:**
   ```python
   import os
   data_key = os.getenv('DATA_ENCRYPTION_KEY')
   ```

3. **Add to .gitignore:**
   ```gitignore
   # Sensitive data
   data/private/*
   *.key
   *.pem
   ```

## Team Collaboration

### Sharing Data with Team

**Option 1: Shared Script (Current)**
```bash
# Everyone runs the same script
python get_real_data.py
# Consistent data for everyone
```

**Option 2: Cloud Storage**
- Upload to S3/GCS once
- Team downloads from there
- Faster, more reliable

**Option 3: Local Network Share**
- For companies with shared drives
- Mount network drive
- Copy data locally

## Monitoring Data Quality

```python
# scripts/validate_data.py
import pandas as pd

def validate_data():
    """Validate data quality."""
    df = pd.read_csv('data/raw/international_results.csv')

    # Check for nulls
    assert df.isnull().sum().sum() == 0, "Data contains null values"

    # Check date range
    df['date'] = pd.to_datetime(df['date'])
    assert df['date'].max().year >= 2023, "Data is outdated"

    # Check for duplicates
    assert df.duplicated().sum() == 0, "Data contains duplicates"

    print("✅ Data validation passed")

if __name__ == "__main__":
    validate_data()
```

## Troubleshooting

### Problem: Download Fails

**Solution:**
```bash
# Check internet connection
ping github.com

# Check if URL changed
curl -I https://raw.githubusercontent.com/martj42/international_results/master/results.csv

# Use alternative source
# Update URLs in scripts/download_real_data.py
```

### Problem: Data Too Large for Heroku

**Solution:**
```bash
# Option 1: Filter data (use last N years only)
df = df[df['date'] >= '2010-01-01']

# Option 2: Use external storage (S3)
# See "External Storage" section above

# Option 3: Upgrade Heroku dyno
heroku ps:resize web=standard-1x
```

### Problem: Model Training Times Out

**Solution:**
```bash
# Pre-train locally and commit model
python train_model.py
git add data/models/model_production.pkl
git commit -m "Add pre-trained model"
git push heroku main
```

## Summary

**MatchOracle uses:**
- ✅ Download-on-demand approach
- ✅ Public data sources (GitHub)
- ✅ Automatic downloads via scripts
- ✅ .gitignore for large files
- ✅ Sample data fallback for testing

**For production:**
- Pre-train models locally
- Commit production models (exception)
- Or use external storage (S3/GCS)
- Cache aggressively

**Commands to remember:**
```bash
# Download real data
python get_real_data.py

# Train model
python train_model.py

# Deploy with pre-trained model
git add data/models/*.pkl
git commit -m "Add production model"
git push heroku main
```

---

**Last Updated:** 2026-01-24
