# Quick Start Guide

## Installation

### 1. Clone the Repository

```bash
git clone https://github.com/your-org/MatchOracle.git
cd MatchOracle
```

### 2. Set Up Python Environment

```bash
# Create virtual environment
python -m venv venv

# Activate virtual environment
# On Linux/Mac:
source venv/bin/activate
# On Windows:
venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

## Training Your First Model

### Using Sample Data

The system includes a sample data generator for quick testing:

```bash
python train_model.py
```

This will:
1. Generate sample match and ranking data
2. Engineer features
3. Train a Random Forest model
4. Evaluate performance
5. Save the trained model

### Training Different Models

```bash
# Train Random Forest (default)
python train_model.py --model-type random_forest

# Train Logistic Regression (baseline)
python train_model.py --model-type logistic_regression

# Train Gradient Boosting
python train_model.py --model-type gradient_boosting
```

### Using Your Own Data

1. Place your data files in `data/raw/`:
   - `matches.csv`: Historical match results
   - `fifa_rankings.csv`: Team rankings

2. Train the model:
```bash
python train_model.py --data-dir data/raw
```

## Making Predictions

After training a model, use it to predict match outcomes:

```python
from src.models.match_predictor import MatchPredictor, predict_match_outcome
from src.features.feature_engineering import FeatureEngineer
import pandas as pd
import joblib

# Load trained model and feature engineer
model = MatchPredictor(model_type="random_forest")
model.load_model("data/models/model_random_forest_20260122_120000.pkl")
feature_engineer = joblib.load("data/models/feature_engineer_20260122_120000.pkl")

# Load rankings
from src.data_processing.data_loader import DataLoader
loader = DataLoader()
rankings = loader.load_rankings()

# Predict match outcome
result = predict_match_outcome(
    team_a="Brazil",
    team_b="Argentina",
    model=model,
    feature_engineer=feature_engineer,
    rankings_df=rankings,
    is_neutral=False
)

print(result)
# Output: {'away_win': 0.25, 'draw': 0.30, 'home_win': 0.45}
```

## Running Tests

```bash
# Run all tests
pytest tests/

# Run with coverage
pytest tests/ --cov=src --cov-report=html

# Run specific test file
pytest tests/unit/test_data_loader.py
```

## Project Structure

```
MatchOracle/
├── src/
│   ├── data_processing/    # Data loading and cleaning
│   ├── features/           # Feature engineering
│   ├── models/             # ML models
│   └── utils/              # Utilities
├── data/
│   ├── raw/                # Raw data files
│   ├── processed/          # Processed data
│   └── models/             # Saved models
├── config/                 # Configuration files
├── tests/                  # Test suite
└── train_model.py          # Main training script
```

## Configuration

Modify model parameters in `config/model_config.yaml`:

```yaml
random_forest:
  n_estimators: 100
  max_depth: 20
  min_samples_split: 5
  random_state: 42
```

## Next Steps

1. **Explore Data:** Review sample data generation in `src/data_processing/data_loader.py`
2. **Add Features:** Extend `FeatureEngineer` class with new features
3. **Tune Models:** Adjust hyperparameters in `config/model_config.yaml`
4. **Add Real Data:** Replace sample data with actual historical data
5. **Deploy Model:** Create API endpoints for predictions

## Common Issues

### Import Errors

Make sure you're in the project root directory and have activated the virtual environment:

```bash
cd /path/to/MatchOracle
source venv/bin/activate  # or venv\Scripts\activate on Windows
export PYTHONPATH="${PYTHONPATH}:$(pwd)"  # Add current dir to Python path
```

### Missing Data Files

If you see warnings about missing data files, the system will automatically generate sample data. To use your own data, ensure files are in `data/raw/` with the correct format.

### Model Performance

Initial model performance depends on the data quality and quantity. With sample data, expect accuracy around 60-70%. Real historical data should improve this significantly.

## Getting Help

- Review documentation in `docs/`
- Check `CLAUDE.md` for development guidelines
- Open an issue on GitHub for bugs or feature requests
