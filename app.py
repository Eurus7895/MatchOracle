#!/usr/bin/env python3
"""Flask web application for MatchOracle match predictions."""

import os
import logging
from pathlib import Path
from flask import Flask, render_template, request, jsonify
from flask_cors import CORS
import joblib
import pandas as pd
import numpy as np

from src.data_processing.data_loader import DataLoader
from src.models.match_predictor import predict_match_outcome

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize Flask app
app = Flask(__name__)
CORS(app)

# Global variables for model and data
model = None
feature_engineer = None
rankings_df = None
teams_list = []


def load_model_and_data():
    """Load trained model and supporting data on startup."""
    global model, feature_engineer, rankings_df, teams_list

    logger.info("Loading model and data...")

    # Try to load existing model, or train a new one
    model_dir = Path("data/models")
    model_files = list(model_dir.glob("model_*.pkl"))

    if model_files:
        # Load the most recent model
        latest_model = sorted(model_files)[-1]
        logger.info(f"Loading model from {latest_model}")
        model = joblib.load(latest_model)

        # Load corresponding feature engineer
        fe_files = list(model_dir.glob("feature_engineer_*.pkl"))
        if fe_files:
            latest_fe = sorted(fe_files)[-1]
            logger.info(f"Loading feature engineer from {latest_fe}")
            feature_engineer = joblib.load(latest_fe)
    else:
        logger.warning("No trained model found. Training a new model...")
        # Train a default model
        from train_model import main
        import argparse

        args = argparse.Namespace(
            data_dir="data/raw",
            model_dir="data/models",
            config_path="config/model_config.yaml",
            model_type="random_forest",
            test_size=0.2,
            random_state=42,
            save_model=True
        )
        main(args)

        # Load the newly trained model
        model_files = list(model_dir.glob("model_*.pkl"))
        latest_model = sorted(model_files)[-1]
        model = joblib.load(latest_model)

        fe_files = list(model_dir.glob("feature_engineer_*.pkl"))
        latest_fe = sorted(fe_files)[-1]
        feature_engineer = joblib.load(latest_fe)

    # Load rankings data
    data_loader = DataLoader()
    rankings_df = data_loader.load_rankings()

    # Get list of available teams
    teams_list = sorted(rankings_df["team"].unique().tolist())

    logger.info(f"Loaded {len(teams_list)} teams")
    logger.info("Model and data loaded successfully!")


@app.route("/")
def home():
    """Render the home page."""
    return render_template("index.html")


@app.route("/api/teams", methods=["GET"])
def get_teams():
    """Get list of available teams."""
    return jsonify({
        "teams": teams_list,
        "count": len(teams_list)
    })


@app.route("/api/predict", methods=["POST"])
def predict():
    """Predict match outcome."""
    try:
        data = request.get_json()

        home_team = data.get("home_team")
        away_team = data.get("away_team")
        is_neutral = data.get("is_neutral", False)

        # Validate input
        if not home_team or not away_team:
            return jsonify({
                "error": "Both home_team and away_team are required"
            }), 400

        if home_team not in teams_list or away_team not in teams_list:
            return jsonify({
                "error": "Invalid team name. Use /api/teams to get valid teams."
            }), 400

        if home_team == away_team:
            return jsonify({
                "error": "Home team and away team cannot be the same"
            }), 400

        # Make prediction
        logger.info(f"Predicting: {home_team} vs {away_team} (neutral={is_neutral})")

        prediction = predict_match_outcome(
            home_team,
            away_team,
            model,
            feature_engineer,
            rankings_df,
            is_neutral=is_neutral
        )

        # Get team rankings for additional context
        home_rank = rankings_df[rankings_df["team"] == home_team]["rank"].values[0]
        away_rank = rankings_df[rankings_df["team"] == away_team]["rank"].values[0]
        home_points = rankings_df[rankings_df["team"] == home_team]["points"].values[0]
        away_points = rankings_df[rankings_df["team"] == away_team]["points"].values[0]

        # Determine predicted outcome
        max_prob = max(prediction["home_win"], prediction["draw"], prediction["away_win"])
        if prediction["home_win"] == max_prob:
            predicted_result = "home_win"
            winner = home_team
        elif prediction["away_win"] == max_prob:
            predicted_result = "away_win"
            winner = away_team
        else:
            predicted_result = "draw"
            winner = "Draw"

        response = {
            "match": {
                "home_team": home_team,
                "away_team": away_team,
                "is_neutral": is_neutral
            },
            "prediction": {
                "home_win": round(prediction["home_win"], 3),
                "draw": round(prediction["draw"], 3),
                "away_win": round(prediction["away_win"], 3)
            },
            "predicted_result": predicted_result,
            "winner": winner,
            "confidence": round(max_prob, 3),
            "team_info": {
                "home": {
                    "rank": int(home_rank),
                    "points": float(home_points)
                },
                "away": {
                    "rank": int(away_rank),
                    "points": float(away_points)
                }
            }
        }

        return jsonify(response)

    except Exception as e:
        logger.error(f"Error making prediction: {e}")
        return jsonify({
            "error": f"Prediction failed: {str(e)}"
        }), 500


@app.route("/api/health", methods=["GET"])
def health():
    """Health check endpoint."""
    return jsonify({
        "status": "healthy",
        "model_loaded": model is not None,
        "teams_loaded": len(teams_list) > 0
    })


@app.route("/api/stats", methods=["GET"])
def stats():
    """Get model and system statistics."""
    model_info = {
        "model_type": getattr(model, "model_type", "unknown"),
        "teams_count": len(teams_list),
        "features_used": len(feature_engineer.scaler.feature_names_in_) if hasattr(feature_engineer.scaler, "feature_names_in_") else "unknown"
    }

    return jsonify(model_info)


if __name__ == "__main__":
    # Load model and data before starting server
    load_model_and_data()

    # Get port from environment variable (for Heroku)
    port = int(os.environ.get("PORT", 5000))

    # Run the app
    app.run(host="0.0.0.0", port=port, debug=False)
