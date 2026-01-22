"""Unit tests for data_loader module."""

import pytest
import pandas as pd
import numpy as np
from src.data_processing.data_loader import DataLoader


class TestDataLoader:
    """Test cases for DataLoader class."""

    def setup_method(self):
        """Set up test fixtures."""
        self.data_loader = DataLoader(data_dir="data/raw")

    def test_generate_sample_matches(self):
        """Test sample match data generation."""
        df = self.data_loader._generate_sample_matches(n_matches=100)

        assert len(df) == 100
        assert "home_team" in df.columns
        assert "away_team" in df.columns
        assert "result" in df.columns
        assert "home_score" in df.columns
        assert "away_score" in df.columns

        # Check that results are valid
        valid_results = {"home_win", "draw", "away_win"}
        assert set(df["result"].unique()).issubset(valid_results)

    def test_generate_sample_rankings(self):
        """Test sample rankings generation."""
        df = self.data_loader._generate_sample_rankings()

        assert len(df) > 0
        assert "team" in df.columns
        assert "rank" in df.columns
        assert "points" in df.columns

        # Check that ranks are unique and sequential
        assert df["rank"].nunique() == len(df)

    def test_validate_data_success(self):
        """Test data validation with valid data."""
        df = pd.DataFrame({
            "home_team": ["Brazil", "Argentina"],
            "away_team": ["Germany", "France"],
            "result": ["home_win", "draw"]
        })

        required_cols = ["home_team", "away_team", "result"]
        assert self.data_loader.validate_data(df, required_cols) is True

    def test_validate_data_missing_columns(self):
        """Test data validation with missing columns."""
        df = pd.DataFrame({
            "home_team": ["Brazil"],
            "away_team": ["Germany"]
        })

        required_cols = ["home_team", "away_team", "result"]
        assert self.data_loader.validate_data(df, required_cols) is False

    def test_clean_data_removes_duplicates(self):
        """Test that clean_data removes duplicate rows."""
        df = pd.DataFrame({
            "home_team": ["Brazil", "Brazil", "Argentina"],
            "away_team": ["Germany", "Germany", "France"],
            "date": ["2023-01-01", "2023-01-01", "2023-01-02"]
        })

        df_clean = self.data_loader.clean_data(df)
        assert len(df_clean) == 2  # One duplicate removed

    def test_clean_data_converts_dates(self):
        """Test that clean_data converts date strings to datetime."""
        df = pd.DataFrame({
            "home_team": ["Brazil"],
            "away_team": ["Germany"],
            "date": ["2023-01-01"]
        })

        df_clean = self.data_loader.clean_data(df)
        assert pd.api.types.is_datetime64_any_dtype(df_clean["date"])

    def test_clean_data_standardizes_team_names(self):
        """Test that clean_data standardizes team names."""
        df = pd.DataFrame({
            "home_team": ["  brazil  ", "ARGENTINA"],
            "away_team": ["germany", "France  "]
        })

        df_clean = self.data_loader.clean_data(df)
        assert df_clean["home_team"].tolist() == ["Brazil", "Argentina"]
        assert df_clean["away_team"].tolist() == ["Germany", "France"]
