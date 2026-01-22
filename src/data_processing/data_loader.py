"""Data loading and preprocessing module for MatchOracle."""

from typing import Tuple, Optional
import pandas as pd
import numpy as np
from pathlib import Path
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class DataLoader:
    """Load and preprocess football match data."""

    def __init__(self, data_dir: str = "data/raw"):
        """
        Initialize DataLoader.

        Args:
            data_dir: Directory containing raw data files
        """
        self.data_dir = Path(data_dir)

    def load_matches(self, filename: str = "matches.csv") -> pd.DataFrame:
        """
        Load historical match data.

        Args:
            filename: Name of the matches CSV file

        Returns:
            DataFrame with match data
        """
        filepath = self.data_dir / filename
        if not filepath.exists():
            logger.warning(f"File {filepath} not found. Generating sample data.")
            return self._generate_sample_matches()

        df = pd.read_csv(filepath)
        logger.info(f"Loaded {len(df)} matches from {filename}")
        return df

    def load_rankings(self, filename: str = "fifa_rankings.csv") -> pd.DataFrame:
        """
        Load FIFA rankings data.

        Args:
            filename: Name of the rankings CSV file

        Returns:
            DataFrame with rankings data
        """
        filepath = self.data_dir / filename
        if not filepath.exists():
            logger.warning(f"File {filepath} not found. Generating sample data.")
            return self._generate_sample_rankings()

        df = pd.read_csv(filepath)
        logger.info(f"Loaded rankings data from {filename}")
        return df

    def _generate_sample_matches(self, n_matches: int = 1000) -> pd.DataFrame:
        """
        Generate sample match data for testing.

        Args:
            n_matches: Number of sample matches to generate

        Returns:
            DataFrame with sample match data
        """
        np.random.seed(42)

        teams = [
            "Brazil", "Argentina", "Germany", "France", "Spain",
            "England", "Italy", "Portugal", "Netherlands", "Belgium",
            "Uruguay", "Croatia", "Mexico", "USA", "Japan",
            "South Korea", "Switzerland", "Denmark", "Sweden", "Poland"
        ]

        matches = []
        for _ in range(n_matches):
            home_team, away_team = np.random.choice(teams, size=2, replace=False)

            # Simulate match outcome with some logic
            home_advantage = np.random.random() * 0.3
            home_strength = np.random.random()
            away_strength = np.random.random()

            total_strength = home_strength + home_advantage + away_strength
            prob_home = (home_strength + home_advantage) / total_strength

            outcome_rand = np.random.random()
            if outcome_rand < prob_home * 0.5:
                result = "home_win"
                home_score = np.random.randint(1, 5)
                away_score = np.random.randint(0, home_score)
            elif outcome_rand < prob_home:
                result = "draw"
                score = np.random.randint(0, 4)
                home_score = away_score = score
            else:
                result = "away_win"
                away_score = np.random.randint(1, 5)
                home_score = np.random.randint(0, away_score)

            matches.append({
                "date": pd.Timestamp("2020-01-01") + pd.Timedelta(days=np.random.randint(0, 1095)),
                "home_team": home_team,
                "away_team": away_team,
                "home_score": home_score,
                "away_score": away_score,
                "result": result,
                "tournament": np.random.choice(["World Cup", "Friendly", "Qualifier"], p=[0.2, 0.5, 0.3]),
                "neutral_venue": np.random.choice([True, False], p=[0.2, 0.8])
            })

        df = pd.DataFrame(matches)
        logger.info(f"Generated {len(df)} sample matches")
        return df

    def _generate_sample_rankings(self) -> pd.DataFrame:
        """
        Generate sample FIFA rankings data.

        Returns:
            DataFrame with sample rankings data
        """
        np.random.seed(42)

        teams = [
            "Brazil", "Argentina", "Germany", "France", "Spain",
            "England", "Italy", "Portugal", "Netherlands", "Belgium",
            "Uruguay", "Croatia", "Mexico", "USA", "Japan",
            "South Korea", "Switzerland", "Denmark", "Sweden", "Poland"
        ]

        rankings = []
        for rank, team in enumerate(teams, 1):
            rankings.append({
                "team": team,
                "rank": rank,
                "points": 2000 - (rank * 50) + np.random.randint(-50, 50),
                "date": pd.Timestamp("2023-01-01")
            })

        df = pd.DataFrame(rankings)
        logger.info(f"Generated rankings for {len(df)} teams")
        return df

    def validate_data(self, df: pd.DataFrame, required_columns: list) -> bool:
        """
        Validate that DataFrame has required columns and no missing values.

        Args:
            df: DataFrame to validate
            required_columns: List of required column names

        Returns:
            True if data is valid, False otherwise
        """
        # Check for required columns
        missing_cols = set(required_columns) - set(df.columns)
        if missing_cols:
            logger.error(f"Missing required columns: {missing_cols}")
            return False

        # Check for missing values
        null_counts = df[required_columns].isnull().sum()
        if null_counts.any():
            logger.warning(f"Found missing values:\n{null_counts[null_counts > 0]}")

        return True

    def clean_data(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Clean and standardize data.

        Args:
            df: DataFrame to clean

        Returns:
            Cleaned DataFrame
        """
        df_clean = df.copy()

        # Remove duplicates
        initial_len = len(df_clean)
        df_clean = df_clean.drop_duplicates()
        if len(df_clean) < initial_len:
            logger.info(f"Removed {initial_len - len(df_clean)} duplicate rows")

        # Convert date columns
        if "date" in df_clean.columns:
            df_clean["date"] = pd.to_datetime(df_clean["date"])

        # Standardize team names (title case)
        for col in ["home_team", "away_team", "team"]:
            if col in df_clean.columns:
                df_clean[col] = df_clean[col].str.strip().str.title()

        return df_clean
