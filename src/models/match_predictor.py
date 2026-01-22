"""Match prediction models for MatchOracle."""

from typing import Dict, Tuple, Optional
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    classification_report,
    confusion_matrix,
    roc_auc_score
)
import joblib
import logging
from pathlib import Path
import yaml

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class MatchPredictor:
    """Base class for match outcome prediction models."""

    def __init__(self, model_type: str = "random_forest", config_path: str = "config/model_config.yaml"):
        """
        Initialize MatchPredictor.

        Args:
            model_type: Type of model ('random_forest', 'logistic_regression', 'gradient_boosting')
            config_path: Path to model configuration file
        """
        self.model_type = model_type
        self.model = None
        self.config = self._load_config(config_path)
        self._initialize_model()

    def _load_config(self, config_path: str) -> Dict:
        """Load model configuration from YAML file."""
        config_file = Path(config_path)
        if config_file.exists():
            with open(config_file, 'r') as f:
                return yaml.safe_load(f)
        else:
            logger.warning(f"Config file {config_path} not found. Using defaults.")
            return {}

    def _initialize_model(self):
        """Initialize the ML model based on model_type."""
        if self.model_type == "random_forest":
            params = self.config.get("random_forest", {})
            self.model = RandomForestClassifier(**params)
            logger.info("Initialized Random Forest model")

        elif self.model_type == "logistic_regression":
            params = self.config.get("logistic_regression", {})
            self.model = LogisticRegression(**params)
            logger.info("Initialized Logistic Regression model")

        elif self.model_type == "gradient_boosting":
            params = self.config.get("gradient_boosting", {})
            self.model = GradientBoostingClassifier(**params)
            logger.info("Initialized Gradient Boosting model")

        else:
            raise ValueError(f"Unknown model type: {self.model_type}")

    def train(self, X_train: np.ndarray, y_train: np.ndarray) -> None:
        """
        Train the model.

        Args:
            X_train: Training features
            y_train: Training labels
        """
        logger.info(f"Training {self.model_type} model...")
        self.model.fit(X_train, y_train)
        logger.info("Model training completed")

    def predict(self, X: np.ndarray) -> np.ndarray:
        """
        Predict match outcomes.

        Args:
            X: Features to predict

        Returns:
            Predicted class labels
        """
        if self.model is None:
            raise ValueError("Model not trained. Call train() first.")
        return self.model.predict(X)

    def predict_proba(self, X: np.ndarray) -> np.ndarray:
        """
        Predict match outcome probabilities.

        Args:
            X: Features to predict

        Returns:
            Predicted probabilities for each class
        """
        if self.model is None:
            raise ValueError("Model not trained. Call train() first.")
        return self.model.predict_proba(X)

    def evaluate(
        self,
        X_test: np.ndarray,
        y_test: np.ndarray,
        class_names: Optional[list] = None
    ) -> Dict[str, float]:
        """
        Evaluate model performance.

        Args:
            X_test: Test features
            y_test: True labels
            class_names: Names of target classes

        Returns:
            Dictionary of evaluation metrics
        """
        logger.info("Evaluating model performance...")

        y_pred = self.predict(X_test)
        y_pred_proba = self.predict_proba(X_test)

        metrics = {
            "accuracy": accuracy_score(y_test, y_pred),
            "precision_macro": precision_score(y_test, y_pred, average="macro", zero_division=0),
            "recall_macro": recall_score(y_test, y_pred, average="macro", zero_division=0),
            "f1_macro": f1_score(y_test, y_pred, average="macro", zero_division=0),
        }

        # Calculate ROC AUC for multiclass (one-vs-rest)
        try:
            metrics["roc_auc_ovr"] = roc_auc_score(
                y_test,
                y_pred_proba,
                multi_class="ovr",
                average="macro"
            )
        except Exception as e:
            logger.warning(f"Could not calculate ROC AUC: {e}")
            metrics["roc_auc_ovr"] = None

        # Log metrics
        logger.info("\n=== Model Evaluation Metrics ===")
        for metric_name, value in metrics.items():
            if value is not None:
                logger.info(f"{metric_name}: {value:.4f}")

        # Classification report
        logger.info("\n=== Classification Report ===")
        report = classification_report(y_test, y_pred, target_names=class_names, zero_division=0)
        logger.info(f"\n{report}")

        # Confusion matrix
        cm = confusion_matrix(y_test, y_pred)
        logger.info("\n=== Confusion Matrix ===")
        logger.info(f"\n{cm}")

        return metrics

    def save_model(self, filepath: str) -> None:
        """
        Save trained model to disk.

        Args:
            filepath: Path to save the model
        """
        if self.model is None:
            raise ValueError("No model to save. Train the model first.")

        Path(filepath).parent.mkdir(parents=True, exist_ok=True)
        joblib.dump(self.model, filepath)
        logger.info(f"Model saved to {filepath}")

    def load_model(self, filepath: str) -> None:
        """
        Load trained model from disk.

        Args:
            filepath: Path to the saved model
        """
        if not Path(filepath).exists():
            raise FileNotFoundError(f"Model file not found: {filepath}")

        self.model = joblib.load(filepath)
        logger.info(f"Model loaded from {filepath}")

    def get_feature_importance(self, feature_names: list) -> pd.DataFrame:
        """
        Get feature importance scores (for tree-based models).

        Args:
            feature_names: List of feature names

        Returns:
            DataFrame with feature importance scores
        """
        if not hasattr(self.model, "feature_importances_"):
            logger.warning("Model does not have feature_importances_ attribute")
            return pd.DataFrame()

        importance = pd.DataFrame({
            "feature": feature_names,
            "importance": self.model.feature_importances_
        }).sort_values("importance", ascending=False)

        logger.info("\n=== Top 10 Feature Importance ===")
        logger.info(f"\n{importance.head(10)}")

        return importance


def predict_match_outcome(
    team_a: str,
    team_b: str,
    model: MatchPredictor,
    feature_engineer,
    rankings_df: pd.DataFrame,
    is_neutral: bool = False
) -> Dict[str, float]:
    """
    Predict the outcome of a match between two teams.

    Args:
        team_a: Name of the home team
        team_b: Name of the away team
        model: Trained MatchPredictor model
        feature_engineer: FeatureEngineer instance
        rankings_df: DataFrame with team rankings
        is_neutral: Whether the match is at a neutral venue

    Returns:
        Dictionary with probabilities for each outcome
    """
    # Create a dummy match DataFrame
    match_data = pd.DataFrame([{
        "date": pd.Timestamp.now(),
        "home_team": team_a,
        "away_team": team_b,
        "home_score": 0,
        "away_score": 0,
        "result": "draw",  # Placeholder
        "tournament": "World Cup",
        "neutral_venue": is_neutral
    }])

    # Create features
    features, _ = feature_engineer.create_features(match_data, rankings_df)

    # Scale features
    features_scaled = feature_engineer.scaler.transform(features)

    # Predict probabilities
    probabilities = model.predict_proba(features_scaled)[0]
    class_names = feature_engineer.get_target_classes()

    # Create result dictionary
    result = {class_name: prob for class_name, prob in zip(class_names, probabilities)}

    logger.info(f"\nPrediction for {team_a} vs {team_b}:")
    for outcome, prob in result.items():
        logger.info(f"  {outcome}: {prob:.2%}")

    return result
