# CLAUDE.md - AI Assistant Guide for MatchOracle

## Project Overview

**MatchOracle** is an AI-powered application that predicts FIFA World Cup 2026 match outcomes using advanced machine learning algorithms trained on historical football data, team statistics, and real-time performance metrics.

### Key Objectives
- Predict match outcomes with high accuracy using ML models
- Process and analyze historical football data
- Integrate real-time team performance metrics
- Provide actionable insights for match predictions

---

## Codebase Structure (Planned Architecture)

### Recommended Directory Layout

```
MatchOracle/
├── README.md                  # Project overview and quick start
├── CLAUDE.md                  # This file - AI assistant guide
├── .gitignore                 # Git ignore patterns
├── requirements.txt           # Python dependencies (if Python)
├── package.json              # Node.js dependencies (if Node)
│
├── data/                     # Data storage
│   ├── raw/                  # Raw historical data
│   ├── processed/            # Cleaned and processed data
│   └── models/               # Trained model files
│
├── src/                      # Source code
│   ├── data_processing/      # Data collection and preprocessing
│   ├── features/             # Feature engineering
│   ├── models/               # ML model implementations
│   ├── api/                  # API endpoints (if applicable)
│   └── utils/                # Utility functions
│
├── notebooks/                # Jupyter notebooks for exploration
│   ├── data_exploration.ipynb
│   └── model_training.ipynb
│
├── tests/                    # Test suite
│   ├── unit/                 # Unit tests
│   └── integration/          # Integration tests
│
├── config/                   # Configuration files
│   ├── model_config.yaml
│   └── data_sources.yaml
│
└── docs/                     # Documentation
    ├── architecture.md
    ├── data_schema.md
    └── api_documentation.md
```

---

## Technology Stack Considerations

### Recommended Technologies

**Machine Learning & Data Science:**
- **Python 3.9+** - Primary language for ML
- **scikit-learn** - Traditional ML algorithms
- **TensorFlow/PyTorch** - Deep learning models
- **pandas** - Data manipulation
- **numpy** - Numerical computations
- **matplotlib/seaborn** - Data visualization

**Data Sources:**
- FIFA official statistics
- Historical match databases (Kaggle, football-data.co.uk)
- Real-time sports APIs (API-Football, TheSportsDB)

**Backend (if web application):**
- **Flask/FastAPI** - Python web frameworks
- **Node.js/Express** - Alternative backend option
- **PostgreSQL/MongoDB** - Database for storing predictions

**Frontend (if applicable):**
- **React/Next.js** - Modern web frameworks
- **Chart.js/D3.js** - Data visualization

**MLOps:**
- **MLflow** - Model tracking and versioning
- **Docker** - Containerization
- **GitHub Actions** - CI/CD pipelines

---

## Development Workflows

### Initial Setup

1. **Environment Setup**
   ```bash
   # Create virtual environment (Python)
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate

   # Install dependencies
   pip install -r requirements.txt
   ```

2. **Git Workflow**
   - Work on feature branches prefixed with `claude/`
   - Branch naming: `claude/feature-name-sessionid`
   - Commit frequently with clear messages
   - Push to remote: `git push -u origin branch-name`

### Development Phases

**Phase 1: Data Collection & Preprocessing**
1. Identify and document data sources
2. Create data collection scripts
3. Implement data cleaning and validation
4. Store processed data in standardized format

**Phase 2: Feature Engineering**
1. Define relevant features (team strength, player stats, historical performance)
2. Create feature extraction pipelines
3. Handle missing data and outliers
4. Normalize and scale features

**Phase 3: Model Development**
1. Start with baseline models (logistic regression, random forest)
2. Experiment with advanced models (neural networks, gradient boosting)
3. Implement cross-validation and evaluation metrics
4. Track experiments with MLflow or similar

**Phase 4: Model Evaluation & Selection**
1. Compare models using accuracy, precision, recall, F1-score
2. Analyze confusion matrices
3. Validate on hold-out test set
4. Select best performing model

**Phase 5: Deployment (if applicable)**
1. Create API endpoints for predictions
2. Build user interface
3. Implement model versioning
4. Set up monitoring and logging

---

## Coding Conventions

### Python Style Guide
- Follow **PEP 8** style guidelines
- Use **type hints** for function parameters and returns
- Maximum line length: 88 characters (Black formatter)
- Use **docstrings** for all functions, classes, and modules

### Example Code Structure

```python
from typing import List, Dict, Tuple
import pandas as pd
import numpy as np

def predict_match_outcome(
    team_a: str,
    team_b: str,
    historical_data: pd.DataFrame
) -> Dict[str, float]:
    """
    Predict the outcome of a match between two teams.

    Args:
        team_a: Name of the first team
        team_b: Name of the second team
        historical_data: DataFrame containing historical match data

    Returns:
        Dictionary with probabilities for win/draw/loss
    """
    # Implementation here
    pass
```

### File Naming
- Python files: `snake_case.py`
- Classes: `PascalCase`
- Functions/variables: `snake_case`
- Constants: `UPPER_SNAKE_CASE`

### Testing
- Write tests for all data processing functions
- Test edge cases and invalid inputs
- Aim for >80% code coverage
- Use `pytest` for testing framework

```python
def test_predict_match_outcome():
    """Test match prediction with known data."""
    result = predict_match_outcome("Brazil", "Argentina", sample_data)
    assert "win" in result
    assert 0 <= result["win"] <= 1
```

---

## Key Conventions for AI Assistants

### When Working on This Project

1. **Always Read Before Modifying**
   - Read existing files before making changes
   - Understand the data schema before processing
   - Review model architecture before training

2. **Data Handling**
   - Never commit large datasets to git (use `.gitignore`)
   - Document data sources and collection dates
   - Validate data quality before training
   - Use reproducible random seeds

3. **Model Development**
   - Track all experiments with clear documentation
   - Save model hyperparameters in config files
   - Version trained models (e.g., `model_v1.pkl`, `model_v2.pkl`)
   - Document model performance metrics

4. **Security & Privacy**
   - Don't commit API keys or credentials
   - Use environment variables for sensitive data
   - Sanitize any personal data in datasets

5. **Code Quality**
   - Write modular, reusable code
   - Avoid hardcoded values - use configuration files
   - Add logging for debugging and monitoring
   - Handle errors gracefully with try-except blocks

6. **Documentation**
   - Update README.md with setup instructions
   - Document all data preprocessing steps
   - Explain feature engineering decisions
   - Describe model architecture and rationale

### Common Tasks

**Adding a New Data Source:**
1. Document source in `config/data_sources.yaml`
2. Create scraper/fetcher in `src/data_processing/`
3. Add data validation tests
4. Update data schema documentation

**Training a New Model:**
1. Create experiment config in `config/model_config.yaml`
2. Implement model in `src/models/`
3. Log training metrics and parameters
4. Save trained model with version number
5. Update model comparison documentation

**Adding API Endpoint:**
1. Define endpoint in `src/api/routes.py`
2. Add input validation
3. Implement error handling
4. Write API documentation
5. Add integration tests

---

## Git Workflow

### Branch Strategy
- `main` - Production-ready code (future)
- `claude/*` - AI assistant working branches
- Feature branches should be descriptive

### Commit Messages
Follow conventional commits format:
```
feat: add data preprocessing pipeline
fix: correct feature scaling issue
docs: update API documentation
test: add unit tests for prediction model
refactor: simplify data loading logic
```

### Pushing Changes
```bash
# Always push to your specific claude branch
git add .
git commit -m "feat: implement match prediction model"
git push -u origin claude/your-branch-name
```

---

## Data Considerations

### Required Data Features
- **Team Statistics:** FIFA rankings, recent form, head-to-head records
- **Player Data:** Key player availability, injuries, suspensions
- **Match Context:** Home/away, tournament stage, weather conditions
- **Historical Results:** Past World Cup performance, qualifying results

### Data Quality Checklist
- [ ] Missing values handled appropriately
- [ ] Outliers identified and addressed
- [ ] Features normalized/standardized
- [ ] Data split into train/validation/test sets
- [ ] Class imbalance addressed (if applicable)

---

## Model Evaluation Metrics

### Primary Metrics
- **Accuracy:** Overall prediction correctness
- **Precision/Recall:** For each outcome class (win/draw/loss)
- **F1-Score:** Harmonic mean of precision and recall
- **ROC-AUC:** For binary classifications
- **Log Loss:** Probability calibration

### Model Comparison Template
```python
metrics = {
    "model_name": "Random Forest v1",
    "accuracy": 0.72,
    "precision": 0.68,
    "recall": 0.70,
    "f1_score": 0.69,
    "training_date": "2026-01-22",
    "dataset_size": 5000
}
```

---

## Environment Variables

Create a `.env` file (never commit this):
```bash
# API Keys
FOOTBALL_API_KEY=your_api_key_here
FIFA_API_KEY=your_fifa_key

# Database
DB_HOST=localhost
DB_PORT=5432
DB_NAME=matchoracle
DB_USER=your_username
DB_PASSWORD=your_password

# Model Settings
MODEL_VERSION=1.0.0
PREDICTION_THRESHOLD=0.5
```

---

## Troubleshooting Common Issues

### Data Loading Issues
- Check file paths are correct
- Verify data format (CSV, JSON, etc.)
- Ensure proper encoding (UTF-8)

### Model Training Issues
- Check for NaN values in features
- Verify train/test split is appropriate
- Monitor for overfitting (compare train vs. validation metrics)

### API Issues
- Validate API response formats
- Implement rate limiting for external APIs
- Cache frequently accessed data

---

## Future Enhancements

### Potential Features
- Real-time odds comparison
- Player form tracking
- Weather impact analysis
- Sentiment analysis from news/social media
- Interactive visualization dashboard
- Mobile application
- Multi-tournament support

### Scalability Considerations
- Model serving infrastructure
- Database optimization
- Caching strategies
- Load balancing
- Microservices architecture

---

## Resources & References

### Documentation
- [FIFA Official Website](https://www.fifa.com)
- [scikit-learn Documentation](https://scikit-learn.org/stable/)
- [TensorFlow Documentation](https://www.tensorflow.org/api_docs)
- [Pandas Documentation](https://pandas.pydata.org/docs/)

### Datasets
- [Kaggle Football Datasets](https://www.kaggle.com/datasets?search=football)
- [Football-Data.co.uk](https://www.football-data.co.uk/)
- [API-Football](https://www.api-football.com/)

### Research Papers
- "Predicting Football Results Using Machine Learning Techniques"
- "Deep Learning for Soccer Match Outcome Prediction"
- "Feature Engineering for Sports Analytics"

---

## Contact & Support

For questions or issues related to this codebase:
1. Review this CLAUDE.md file first
2. Check existing documentation in `/docs`
3. Review code comments and docstrings
4. Consult the README.md for quick start guide

---

## Version History

| Version | Date       | Changes                           |
|---------|------------|-----------------------------------|
| 1.0.0   | 2026-01-22 | Initial CLAUDE.md creation        |

---

**Last Updated:** 2026-01-22
**Repository:** MatchOracle
**Status:** Initial Development Phase
