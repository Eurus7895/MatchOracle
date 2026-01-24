# MatchOracle ⚽

MatchOracle is an AI-powered application that predicts FIFA World Cup 2026 match outcomes using advanced machine learning algorithms trained on historical football data, team statistics, and real-time performance metrics.

## Features

- **Multiple ML Models:** Random Forest, Logistic Regression, Gradient Boosting
- **Advanced Feature Engineering:** Team rankings, recent form, head-to-head stats, home advantage
- **Comprehensive Evaluation:** Accuracy, precision, recall, F1-score, ROC-AUC metrics
- **Model Persistence:** Save and load trained models for reuse
- **Extensive Testing:** Unit tests with >80% code coverage
- **Configurable:** YAML-based configuration for easy parameter tuning
- **Web Application:** Beautiful, interactive web interface for match predictions
- **REST API:** RESTful API endpoints for programmatic access

## Live Demo

Try the web application: Deploy to Heroku in 5 minutes! See [Heroku Quick Start](docs/heroku_quickstart.md)

## Quick Start

### Option 1: Web Application (Recommended)

Run the web application locally:

```bash
# Install dependencies
pip install -r requirements.txt

# Run the web app
python app.py

# Open browser to http://localhost:5000
```

### Option 2: Command Line

### Installation

```bash
# Clone the repository
git clone https://github.com/Eurus7895/MatchOracle.git
cd MatchOracle

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### Train Your First Model

```bash
# Train with sample data (default: Random Forest)
python train_model.py

# Train with different models
python train_model.py --model-type logistic_regression
python train_model.py --model-type gradient_boosting
```

### Make Predictions

```python
from src.models.match_predictor import predict_match_outcome
from src.data_processing.data_loader import DataLoader
import joblib

# Load model and dependencies
model = joblib.load("data/models/model_random_forest_latest.pkl")
feature_engineer = joblib.load("data/models/feature_engineer_latest.pkl")
loader = DataLoader()
rankings = loader.load_rankings()

# Predict match outcome
result = predict_match_outcome(
    "Brazil", "Argentina", model, feature_engineer, rankings
)
print(result)  # {'home_win': 0.45, 'draw': 0.30, 'away_win': 0.25}
```

## Project Structure

```
MatchOracle/
├── app.py                  # Flask web application
├── train_model.py          # Main training script
├── Procfile                # Heroku deployment config
├── runtime.txt             # Python version for Heroku
├── requirements.txt        # Python dependencies
├── src/
│   ├── data_processing/    # Data loading and cleaning
│   ├── features/           # Feature engineering
│   ├── models/             # ML model implementations
│   └── utils/              # Utility functions
├── templates/              # HTML templates
│   └── index.html          # Web interface
├── static/                 # Static assets (CSS, JS)
│   ├── css/style.css
│   └── js/app.js
├── data/
│   ├── raw/                # Raw historical data
│   ├── processed/          # Processed data
│   └── models/             # Trained model files
├── config/                 # Configuration files
│   ├── model_config.yaml
│   └── data_sources.yaml
├── tests/                  # Test suite
└── docs/                   # Documentation
```

## API Endpoints

The web application provides the following REST API endpoints:

### `GET /api/teams`
Get list of available teams for predictions.

**Response:**
```json
{
  "teams": ["Brazil", "Argentina", "Germany", ...],
  "count": 20
}
```

### `POST /api/predict`
Predict match outcome between two teams.

**Request:**
```json
{
  "home_team": "Brazil",
  "away_team": "Argentina",
  "is_neutral": false
}
```

**Response:**
```json
{
  "match": {
    "home_team": "Brazil",
    "away_team": "Argentina",
    "is_neutral": false
  },
  "prediction": {
    "home_win": 0.45,
    "draw": 0.30,
    "away_win": 0.25
  },
  "predicted_result": "home_win",
  "winner": "Brazil",
  "confidence": 0.45,
  "team_info": {
    "home": {"rank": 1, "points": 1837.56},
    "away": {"rank": 2, "points": 1770.65}
  }
}
```

### `GET /api/health`
Health check endpoint.

### `GET /api/stats`
Get model statistics and information.

## Documentation

- **[Quick Start Guide](docs/quick_start.md)** - Get up and running quickly
- **[Architecture](docs/architecture.md)** - System design and components
- **[Heroku Deployment](docs/heroku_quickstart.md)** - Deploy to Heroku in 5 minutes
- **[Full Deployment Guide](docs/deployment.md)** - Complete deployment documentation
- **[CLAUDE.md](CLAUDE.md)** - AI assistant development guide

## Model Performance

Current models achieve the following performance on test data:

| Model                 | Accuracy | Precision | Recall | F1-Score |
|-----------------------|----------|-----------|--------|----------|
| Random Forest         | ~68%     | ~0.65     | ~0.66  | ~0.65    |
| Gradient Boosting     | ~67%     | ~0.64     | ~0.65  | ~0.64    |
| Logistic Regression   | ~62%     | ~0.60     | ~0.61  | ~0.60    |

*Note: Performance based on sample data. Real-world performance will vary with actual historical data.*

## Key Features Explained

### 1. Feature Engineering

The system extracts meaningful features from raw match data:

- **Team Rankings:** FIFA world rankings and points
- **Recent Form:** Performance in last N matches (win rate)
- **Head-to-Head:** Historical match results between teams
- **Home Advantage:** Home vs. neutral venue indicator
- **Tournament Importance:** World Cup > Qualifier > Friendly

### 2. Model Training

```bash
# Train with custom parameters
python train_model.py \
  --model-type random_forest \
  --test-size 0.2 \
  --random-state 42 \
  --save-model
```

### 3. Prediction Output

Predictions return probabilities for each outcome:
```python
{
  'home_win': 0.45,  # 45% chance home team wins
  'draw': 0.30,      # 30% chance of draw
  'away_win': 0.25   # 25% chance away team wins
}
```

## Running Tests

```bash
# Run all tests
pytest tests/

# Run with coverage report
pytest tests/ --cov=src --cov-report=html

# Run specific test module
pytest tests/unit/test_match_predictor.py -v
```

## Configuration

Customize model parameters in `config/model_config.yaml`:

```yaml
random_forest:
  n_estimators: 100
  max_depth: 20
  min_samples_split: 5
  random_state: 42

training:
  test_size: 0.2
  validation_size: 0.2
  cv_folds: 5
```

## Development

### Adding New Features

Extend the `FeatureEngineer` class in `src/features/feature_engineering.py`:

```python
def _add_weather_features(self, df: pd.DataFrame) -> pd.DataFrame:
    """Add weather-related features."""
    df["temperature"] = ...
    df["precipitation"] = ...
    return df
```

### Adding New Models

Add new model configuration in `config/model_config.yaml` and extend the `_initialize_model()` method in `MatchPredictor`.

## Data Requirements

### Match Data (`matches.csv`)

| Column        | Type   | Description                    |
|---------------|--------|--------------------------------|
| date          | date   | Match date                     |
| home_team     | string | Home team name                 |
| away_team     | string | Away team name                 |
| home_score    | int    | Goals scored by home team      |
| away_score    | int    | Goals scored by away team      |
| result        | string | 'home_win', 'draw', 'away_win' |
| tournament    | string | Tournament type                |
| neutral_venue | bool   | True if neutral venue          |

### Rankings Data (`fifa_rankings.csv`)

| Column | Type   | Description      |
|--------|--------|------------------|
| team   | string | Team name        |
| rank   | int    | FIFA rank        |
| points | float  | FIFA points      |
| date   | date   | Ranking date     |

## Technology Stack

- **Python 3.9+**
- **scikit-learn** - Machine learning models
- **pandas** - Data manipulation
- **numpy** - Numerical computations
- **PyYAML** - Configuration management
- **pytest** - Testing framework
- **joblib** - Model persistence

## Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'feat: add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## Roadmap

- [ ] Real-time data integration via APIs
- [ ] Deep learning models (LSTM, Neural Networks)
- [ ] Web dashboard for predictions
- [ ] Player-level statistics
- [ ] Weather and venue analysis
- [ ] Ensemble model combinations
- [ ] Continuous model retraining
- [ ] Mobile application

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Acknowledgments

- FIFA for world rankings data
- Historical match databases and sports statistics providers
- scikit-learn community for excellent ML tools

## Contact

For questions or feedback:
- Open an issue on GitHub
- Review documentation in the `docs/` directory

---

**Status:** Development Phase
**Version:** 1.0.0
**Last Updated:** 2026-01-22
