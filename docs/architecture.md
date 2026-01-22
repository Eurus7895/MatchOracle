# MatchOracle Architecture

## System Overview

MatchOracle is a machine learning-based system for predicting FIFA World Cup 2026 match outcomes. The system follows a modular architecture with clear separation of concerns.

## Architecture Diagram

```
┌─────────────────────────────────────────────────────────────┐
│                     MatchOracle System                       │
├─────────────────────────────────────────────────────────────┤
│                                                               │
│  ┌────────────────────────────────────────────────────────┐ │
│  │              Data Collection Layer                      │ │
│  │  - Historical match data                                │ │
│  │  - FIFA rankings                                        │ │
│  │  - Team statistics                                      │ │
│  └────────────────────────────────────────────────────────┘ │
│                          ↓                                   │
│  ┌────────────────────────────────────────────────────────┐ │
│  │           Data Processing Layer                         │ │
│  │  - Data cleaning                                        │ │
│  │  - Validation                                           │ │
│  │  - Standardization                                      │ │
│  └────────────────────────────────────────────────────────┘ │
│                          ↓                                   │
│  ┌────────────────────────────────────────────────────────┐ │
│  │          Feature Engineering Layer                      │ │
│  │  - Team rankings                                        │ │
│  │  - Recent form                                          │ │
│  │  - Head-to-head stats                                   │ │
│  │  - Home advantage                                       │ │
│  └────────────────────────────────────────────────────────┘ │
│                          ↓                                   │
│  ┌────────────────────────────────────────────────────────┐ │
│  │              Model Layer                                │ │
│  │  - Random Forest                                        │ │
│  │  - Logistic Regression                                  │ │
│  │  - Gradient Boosting                                    │ │
│  └────────────────────────────────────────────────────────┘ │
│                          ↓                                   │
│  ┌────────────────────────────────────────────────────────┐ │
│  │           Prediction & Evaluation                       │ │
│  │  - Match outcome probabilities                          │ │
│  │  - Model performance metrics                            │ │
│  │  - Feature importance analysis                          │ │
│  └────────────────────────────────────────────────────────┘ │
│                                                               │
└─────────────────────────────────────────────────────────────┘
```

## Core Components

### 1. Data Processing (`src/data_processing/`)

**Purpose:** Load, clean, and validate football match data.

**Key Classes:**
- `DataLoader`: Handles data loading from files and generates sample data for testing

**Responsibilities:**
- Load historical match data and FIFA rankings
- Validate data integrity
- Clean and standardize data
- Generate sample data for development

### 2. Feature Engineering (`src/features/`)

**Purpose:** Transform raw data into meaningful features for ML models.

**Key Classes:**
- `FeatureEngineer`: Creates and transforms features from match data

**Features Generated:**
- Team rankings (FIFA rank and points)
- Recent form (last N matches performance)
- Head-to-head statistics
- Home advantage indicator
- Tournament importance

### 3. Model Layer (`src/models/`)

**Purpose:** Implement and manage ML prediction models.

**Key Classes:**
- `MatchPredictor`: Base class for all prediction models
- Supports multiple model types:
  - Random Forest (default)
  - Logistic Regression (baseline)
  - Gradient Boosting (advanced)

**Capabilities:**
- Model training
- Prediction (both class labels and probabilities)
- Model evaluation with multiple metrics
- Feature importance analysis
- Model persistence (save/load)

### 4. Utilities (`src/utils/`)

**Purpose:** Provide common utilities and helpers.

**Modules:**
- `logger.py`: Logging configuration and utilities

## Data Flow

1. **Data Loading:**
   - Raw data loaded from CSV files or generated synthetically
   - Data validated for required columns and quality

2. **Feature Engineering:**
   - Historical matches merged with team rankings
   - Time-series features computed (recent form)
   - Contextual features added (home advantage, tournament)

3. **Model Training:**
   - Features scaled using StandardScaler
   - Target variable encoded (home_win, draw, away_win)
   - Model trained on historical data
   - Cross-validation performed

4. **Prediction:**
   - Input match details
   - Features extracted and scaled
   - Model predicts outcome probabilities
   - Results returned with confidence scores

## Model Training Pipeline

```python
# 1. Load data
data_loader = DataLoader()
matches = data_loader.load_matches()
rankings = data_loader.load_rankings()

# 2. Engineer features
feature_engineer = FeatureEngineer()
X, y = feature_engineer.create_features(matches, rankings)

# 3. Split and scale
X_train, X_test, y_train, y_test = train_test_split(X, y)
X_train_scaled, X_test_scaled = feature_engineer.scale_features(X_train, X_test)

# 4. Train model
model = MatchPredictor(model_type="random_forest")
model.train(X_train_scaled, y_train_encoded)

# 5. Evaluate
metrics = model.evaluate(X_test_scaled, y_test_encoded)

# 6. Save model
model.save_model("data/models/model_v1.pkl")
```

## Configuration

Models are configured via YAML files in `config/`:

- `model_config.yaml`: Model hyperparameters and training settings
- `data_sources.yaml`: Data source definitions and API configurations

## Extensibility

The architecture is designed for easy extension:

1. **Add new features:** Extend `FeatureEngineer` class
2. **Add new models:** Create new model type in `MatchPredictor`
3. **Add new data sources:** Extend `DataLoader` class
4. **Add API layer:** Create `src/api/` module for serving predictions

## Performance Considerations

- **Feature Caching:** Recent form calculations cached to avoid redundant computation
- **Batch Predictions:** Model supports batch prediction for efficiency
- **Model Selection:** Different models for different accuracy/speed tradeoffs
- **Scalability:** Modular design allows horizontal scaling

## Security & Privacy

- No personally identifiable information (PII) in datasets
- API keys stored in environment variables
- Model files excluded from version control
- Input validation on all external data

## Future Enhancements

1. Real-time data integration via APIs
2. Deep learning models (LSTM, Transformer)
3. Ensemble model combinations
4. Web dashboard for predictions
5. Continuous model retraining pipeline
6. A/B testing framework for model comparison
