"""Unit tests for match_predictor module."""

import pytest
import numpy as np
import pandas as pd
from sklearn.datasets import make_classification
from src.models.match_predictor import MatchPredictor, predict_match_outcome


class TestMatchPredictor:
    """Test cases for MatchPredictor class."""

    def setup_method(self):
        """Set up test fixtures."""
        # Create synthetic data for testing
        X, y = make_classification(
            n_samples=200,
            n_features=10,
            n_informative=8,
            n_redundant=2,
            n_classes=3,
            random_state=42
        )
        self.X_train = X[:150]
        self.y_train = y[:150]
        self.X_test = X[150:]
        self.y_test = y[150:]

    def test_initialize_random_forest(self):
        """Test Random Forest model initialization."""
        model = MatchPredictor(model_type="random_forest")
        assert model.model is not None
        assert model.model_type == "random_forest"

    def test_initialize_logistic_regression(self):
        """Test Logistic Regression model initialization."""
        model = MatchPredictor(model_type="logistic_regression")
        assert model.model is not None
        assert model.model_type == "logistic_regression"

    def test_initialize_gradient_boosting(self):
        """Test Gradient Boosting model initialization."""
        model = MatchPredictor(model_type="gradient_boosting")
        assert model.model is not None
        assert model.model_type == "gradient_boosting"

    def test_invalid_model_type(self):
        """Test that invalid model type raises error."""
        with pytest.raises(ValueError):
            MatchPredictor(model_type="invalid_model")

    def test_train_model(self):
        """Test model training."""
        model = MatchPredictor(model_type="random_forest")
        model.train(self.X_train, self.y_train)

        # Model should be fitted
        assert hasattr(model.model, "classes_")

    def test_predict(self):
        """Test making predictions."""
        model = MatchPredictor(model_type="random_forest")
        model.train(self.X_train, self.y_train)

        predictions = model.predict(self.X_test)

        assert len(predictions) == len(self.X_test)
        assert predictions.dtype in [np.int32, np.int64]

    def test_predict_proba(self):
        """Test predicting probabilities."""
        model = MatchPredictor(model_type="random_forest")
        model.train(self.X_train, self.y_train)

        probabilities = model.predict_proba(self.X_test)

        assert probabilities.shape[0] == len(self.X_test)
        assert probabilities.shape[1] == 3  # 3 classes
        assert np.allclose(probabilities.sum(axis=1), 1.0)  # Probabilities sum to 1

    def test_predict_without_training(self):
        """Test that predicting without training raises error."""
        model = MatchPredictor(model_type="random_forest")
        model.model = None  # Simulate untrained model

        with pytest.raises(ValueError):
            model.predict(self.X_test)

    def test_evaluate(self):
        """Test model evaluation."""
        model = MatchPredictor(model_type="random_forest")
        model.train(self.X_train, self.y_train)

        metrics = model.evaluate(
            self.X_test,
            self.y_test,
            class_names=["class_0", "class_1", "class_2"]
        )

        assert "accuracy" in metrics
        assert "precision_macro" in metrics
        assert "recall_macro" in metrics
        assert "f1_macro" in metrics

        # Check that metrics are in valid range
        assert 0 <= metrics["accuracy"] <= 1
        assert 0 <= metrics["precision_macro"] <= 1

    def test_get_feature_importance(self):
        """Test getting feature importance."""
        model = MatchPredictor(model_type="random_forest")
        model.train(self.X_train, self.y_train)

        feature_names = [f"feature_{i}" for i in range(10)]
        importance_df = model.get_feature_importance(feature_names)

        assert len(importance_df) == len(feature_names)
        assert "feature" in importance_df.columns
        assert "importance" in importance_df.columns

    def test_save_and_load_model(self, tmp_path):
        """Test saving and loading model."""
        model = MatchPredictor(model_type="random_forest")
        model.train(self.X_train, self.y_train)

        # Save model
        model_path = tmp_path / "test_model.pkl"
        model.save_model(str(model_path))

        assert model_path.exists()

        # Load model
        new_model = MatchPredictor(model_type="random_forest")
        new_model.load_model(str(model_path))

        # Check that predictions are the same
        pred1 = model.predict(self.X_test)
        pred2 = new_model.predict(self.X_test)

        assert np.array_equal(pred1, pred2)
