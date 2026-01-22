"""Unit tests for feature_engineering module."""

import pytest
import pandas as pd
import numpy as np
from src.features.feature_engineering import FeatureEngineer


class TestFeatureEngineer:
    """Test cases for FeatureEngineer class."""

    def setup_method(self):
        """Set up test fixtures."""
        self.feature_engineer = FeatureEngineer()

        # Create sample data
        self.matches_df = pd.DataFrame({
            "date": pd.date_range("2023-01-01", periods=10),
            "home_team": ["Brazil", "Argentina", "Germany"] * 3 + ["France"],
            "away_team": ["Germany", "France", "Brazil"] * 3 + ["Spain"],
            "home_score": [2, 1, 0, 3, 2, 1, 2, 0, 1, 2],
            "away_score": [1, 1, 2, 1, 2, 3, 0, 1, 2, 1],
            "result": ["home_win", "draw", "away_win"] * 3 + ["home_win"],
            "tournament": ["World Cup"] * 10,
            "neutral_venue": [False] * 10
        })

        self.rankings_df = pd.DataFrame({
            "team": ["Brazil", "Argentina", "Germany", "France", "Spain"],
            "rank": [1, 2, 3, 4, 5],
            "points": [2000, 1950, 1900, 1850, 1800],
            "date": [pd.Timestamp("2023-01-01")] * 5
        })

    def test_create_features(self):
        """Test feature creation."""
        features, target = self.feature_engineer.create_features(
            self.matches_df,
            self.rankings_df
        )

        assert len(features) == len(self.matches_df)
        assert len(target) == len(self.matches_df)
        assert "home_rank" in features.columns
        assert "away_rank" in features.columns
        assert "rank_difference" in features.columns

    def test_add_team_rankings(self):
        """Test adding team ranking features."""
        df = self.feature_engineer._add_team_rankings(
            self.matches_df.copy(),
            self.rankings_df
        )

        assert "home_rank" in df.columns
        assert "away_rank" in df.columns
        assert "home_points" in df.columns
        assert "away_points" in df.columns
        assert "rank_difference" in df.columns
        assert "points_difference" in df.columns

        # Check that rankings are correctly mapped
        brazil_rank = self.rankings_df[self.rankings_df["team"] == "Brazil"]["rank"].values[0]
        assert df[df["home_team"] == "Brazil"]["home_rank"].iloc[0] == brazil_rank

    def test_add_home_advantage(self):
        """Test adding home advantage features."""
        df = self.matches_df.copy()
        df = self.feature_engineer._add_home_advantage(df)

        assert "has_home_advantage" in df.columns
        assert df["has_home_advantage"].dtype == int
        assert all(df["has_home_advantage"] == 1)  # All non-neutral

    def test_add_tournament_features(self):
        """Test adding tournament features."""
        df = self.matches_df.copy()
        df = self.feature_engineer._add_tournament_features(df)

        assert "tournament_importance" in df.columns
        assert all(df["tournament_importance"] == 3)  # All World Cup matches

    def test_calculate_team_points(self):
        """Test team points calculation."""
        matches = self.matches_df.copy()
        points = self.feature_engineer._calculate_team_points(matches, "Brazil")

        assert points >= 0
        assert isinstance(points, (int, float))

    def test_encode_target(self):
        """Test target encoding."""
        target = pd.Series(["home_win", "draw", "away_win", "home_win"])
        encoded = self.feature_engineer.encode_target(target)

        assert len(encoded) == len(target)
        assert encoded.dtype == np.int64 or encoded.dtype == np.int32

    def test_get_target_classes(self):
        """Test getting target class names."""
        target = pd.Series(["home_win", "draw", "away_win"])
        self.feature_engineer.encode_target(target)
        classes = self.feature_engineer.get_target_classes()

        assert len(classes) == 3
        assert set(classes) == {"home_win", "draw", "away_win"}

    def test_scale_features(self):
        """Test feature scaling."""
        X_train = pd.DataFrame({
            "feature1": [1, 2, 3, 4, 5],
            "feature2": [10, 20, 30, 40, 50]
        })
        X_test = pd.DataFrame({
            "feature1": [6, 7],
            "feature2": [60, 70]
        })

        X_train_scaled, X_test_scaled = self.feature_engineer.scale_features(
            X_train,
            X_test
        )

        assert X_train_scaled.shape == X_train.shape
        assert X_test_scaled.shape == X_test.shape

        # Check that training data is centered (mean ~0)
        assert np.abs(X_train_scaled.mean()) < 1e-10
