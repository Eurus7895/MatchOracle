#!/usr/bin/env python3
"""Main training script for MatchOracle prediction models."""

import argparse
from pathlib import Path
from datetime import datetime
import pandas as pd
from sklearn.model_selection import train_test_split
import logging

from src.data_processing.data_loader import DataLoader
from src.features.feature_engineering import FeatureEngineer
from src.models.match_predictor import MatchPredictor

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def main(args):
    """Main training pipeline."""
    logger.info("=" * 60)
    logger.info("MatchOracle - FIFA World Cup 2026 Match Prediction")
    logger.info("=" * 60)

    # Step 1: Load data
    logger.info("\n[Step 1/6] Loading data...")
    data_loader = DataLoader(data_dir=args.data_dir)
    matches_df = data_loader.load_matches()
    rankings_df = data_loader.load_rankings()

    # Clean data
    matches_df = data_loader.clean_data(matches_df)
    rankings_df = data_loader.clean_data(rankings_df)

    logger.info(f"Loaded {len(matches_df)} matches and {len(rankings_df)} team rankings")

    # Step 2: Feature engineering
    logger.info("\n[Step 2/6] Engineering features...")
    feature_engineer = FeatureEngineer()
    X, y = feature_engineer.create_features(matches_df, rankings_df)

    logger.info(f"Created features shape: {X.shape}")
    logger.info(f"Target distribution:\n{pd.Series(y).value_counts()}")

    # Step 3: Split data
    logger.info("\n[Step 3/6] Splitting data...")
    X_train, X_test, y_train, y_test = train_test_split(
        X, y,
        test_size=args.test_size,
        random_state=args.random_state,
        stratify=y
    )

    logger.info(f"Training set size: {len(X_train)}")
    logger.info(f"Test set size: {len(X_test)}")

    # Step 4: Encode and scale
    logger.info("\n[Step 4/6] Encoding and scaling features...")
    y_train_encoded = feature_engineer.encode_target(y_train)
    y_test_encoded = feature_engineer.label_encoder.transform(y_test)

    X_train_scaled, X_test_scaled = feature_engineer.scale_features(X_train, X_test)

    # Step 5: Train model
    logger.info(f"\n[Step 5/6] Training {args.model_type} model...")
    model = MatchPredictor(
        model_type=args.model_type,
        config_path=args.config_path
    )

    model.train(X_train_scaled, y_train_encoded)

    # Step 6: Evaluate model
    logger.info("\n[Step 6/6] Evaluating model...")
    class_names = feature_engineer.get_target_classes()
    metrics = model.evaluate(X_test_scaled, y_test_encoded, class_names)

    # Get feature importance (for tree-based models)
    if args.model_type in ["random_forest", "gradient_boosting"]:
        importance = model.get_feature_importance(X.columns.tolist())

    # Save model
    if args.save_model:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        model_filename = f"model_{args.model_type}_{timestamp}.pkl"
        model_path = Path(args.model_dir) / model_filename
        model.save_model(str(model_path))

        # Save feature engineer
        feature_engineer_path = Path(args.model_dir) / f"feature_engineer_{timestamp}.pkl"
        import joblib
        joblib.dump(feature_engineer, feature_engineer_path)
        logger.info(f"Feature engineer saved to {feature_engineer_path}")

    # Example prediction
    logger.info("\n" + "=" * 60)
    logger.info("Example Prediction")
    logger.info("=" * 60)

    from src.models.match_predictor import predict_match_outcome

    example_matches = [
        ("Brazil", "Argentina", False),
        ("Germany", "France", False),
        ("England", "Spain", True),
    ]

    for home, away, neutral in example_matches:
        result = predict_match_outcome(
            home, away,
            model,
            feature_engineer,
            rankings_df,
            is_neutral=neutral
        )

    logger.info("\n" + "=" * 60)
    logger.info("Training completed successfully!")
    logger.info("=" * 60)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Train MatchOracle prediction model"
    )
    parser.add_argument(
        "--data-dir",
        type=str,
        default="data/raw",
        help="Directory containing raw data"
    )
    parser.add_argument(
        "--model-dir",
        type=str,
        default="data/models",
        help="Directory to save trained models"
    )
    parser.add_argument(
        "--config-path",
        type=str,
        default="config/model_config.yaml",
        help="Path to model configuration file"
    )
    parser.add_argument(
        "--model-type",
        type=str,
        default="random_forest",
        choices=["random_forest", "logistic_regression", "gradient_boosting"],
        help="Type of model to train"
    )
    parser.add_argument(
        "--test-size",
        type=float,
        default=0.2,
        help="Proportion of data to use for testing"
    )
    parser.add_argument(
        "--random-state",
        type=int,
        default=42,
        help="Random seed for reproducibility"
    )
    parser.add_argument(
        "--save-model",
        action="store_true",
        default=True,
        help="Save trained model to disk"
    )

    args = parser.parse_args()
    main(args)
