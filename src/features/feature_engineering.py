"""Feature engineering for match prediction."""

from typing import Dict, List, Tuple
import pandas as pd
import numpy as np
from sklearn.preprocessing import StandardScaler, LabelEncoder
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class FeatureEngineer:
    """Extract and engineer features for match prediction."""

    def __init__(self):
        """Initialize FeatureEngineer."""
        self.scaler = StandardScaler()
        self.label_encoder = LabelEncoder()
        self.team_encoder = LabelEncoder()

    def create_features(
        self,
        matches_df: pd.DataFrame,
        rankings_df: pd.DataFrame
    ) -> Tuple[pd.DataFrame, pd.Series]:
        """
        Create features from match and ranking data.

        Args:
            matches_df: DataFrame with match history
            rankings_df: DataFrame with team rankings

        Returns:
            Tuple of (features DataFrame, target Series)
        """
        logger.info("Creating features from match data")

        df = matches_df.copy()

        # Add team rankings
        df = self._add_team_rankings(df, rankings_df)

        # Add recent form
        df = self._add_recent_form(df, lookback=5)

        # Add head-to-head statistics
        df = self._add_head_to_head_stats(df)

        # Add home advantage
        df = self._add_home_advantage(df)

        # Add tournament importance
        df = self._add_tournament_features(df)

        # Prepare target variable
        target = df["result"].copy()

        # Select feature columns
        feature_cols = [
            col for col in df.columns
            if col not in ["result", "date", "home_team", "away_team", "home_score", "away_score"]
        ]

        features = df[feature_cols].copy()

        logger.info(f"Created {len(feature_cols)} features")
        return features, target

    def _add_team_rankings(
        self,
        df: pd.DataFrame,
        rankings_df: pd.DataFrame
    ) -> pd.DataFrame:
        """Add team ranking features."""
        # Create ranking lookup
        rank_dict = rankings_df.set_index("team")["rank"].to_dict()
        points_dict = rankings_df.set_index("team")["points"].to_dict()

        df["home_rank"] = df["home_team"].map(rank_dict).fillna(100)
        df["away_rank"] = df["away_team"].map(rank_dict).fillna(100)
        df["home_points"] = df["home_team"].map(points_dict).fillna(1000)
        df["away_points"] = df["away_team"].map(points_dict).fillna(1000)

        # Ranking difference (positive means home team is better)
        df["rank_difference"] = df["away_rank"] - df["home_rank"]
        df["points_difference"] = df["home_points"] - df["away_points"]

        return df

    def _add_recent_form(self, df: pd.DataFrame, lookback: int = 5) -> pd.DataFrame:
        """Add recent form features for both teams."""
        df = df.sort_values("date").reset_index(drop=True)

        # Calculate points: 3 for win, 1 for draw, 0 for loss
        df["home_form"] = 0.0
        df["away_form"] = 0.0

        for idx, row in df.iterrows():
            home_team = row["home_team"]
            away_team = row["away_team"]
            current_date = row["date"]

            # Get recent matches for home team
            home_recent = df[
                ((df["home_team"] == home_team) | (df["away_team"] == home_team)) &
                (df["date"] < current_date)
            ].tail(lookback)

            home_points = self._calculate_team_points(home_recent, home_team)
            df.at[idx, "home_form"] = home_points / (lookback * 3) if len(home_recent) > 0 else 0.5

            # Get recent matches for away team
            away_recent = df[
                ((df["home_team"] == away_team) | (df["away_team"] == away_team)) &
                (df["date"] < current_date)
            ].tail(lookback)

            away_points = self._calculate_team_points(away_recent, away_team)
            df.at[idx, "away_form"] = away_points / (lookback * 3) if len(away_recent) > 0 else 0.5

        df["form_difference"] = df["home_form"] - df["away_form"]

        return df

    def _calculate_team_points(self, matches: pd.DataFrame, team: str) -> float:
        """Calculate total points for a team in given matches."""
        points = 0
        for _, match in matches.iterrows():
            if match["result"] == "draw":
                points += 1
            elif match["result"] == "home_win" and match["home_team"] == team:
                points += 3
            elif match["result"] == "away_win" and match["away_team"] == team:
                points += 3
        return points

    def _add_head_to_head_stats(self, df: pd.DataFrame) -> pd.DataFrame:
        """Add head-to-head statistics."""
        df["h2h_home_wins"] = 0
        df["h2h_away_wins"] = 0
        df["h2h_draws"] = 0

        for idx, row in df.iterrows():
            home_team = row["home_team"]
            away_team = row["away_team"]
            current_date = row["date"]

            # Get previous h2h matches
            h2h = df[
                (((df["home_team"] == home_team) & (df["away_team"] == away_team)) |
                 ((df["home_team"] == away_team) & (df["away_team"] == home_team))) &
                (df["date"] < current_date)
            ]

            if len(h2h) > 0:
                for _, match in h2h.iterrows():
                    if match["result"] == "draw":
                        df.at[idx, "h2h_draws"] += 1
                    elif (match["result"] == "home_win" and match["home_team"] == home_team) or \
                         (match["result"] == "away_win" and match["away_team"] == home_team):
                        df.at[idx, "h2h_home_wins"] += 1
                    else:
                        df.at[idx, "h2h_away_wins"] += 1

        return df

    def _add_home_advantage(self, df: pd.DataFrame) -> pd.DataFrame:
        """Add home advantage features."""
        # 1 for home advantage, 0 for neutral venue
        df["has_home_advantage"] = (~df["neutral_venue"]).astype(int)
        return df

    def _add_tournament_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """Add tournament type features."""
        tournament_importance = {
            "World Cup": 3,
            "Qualifier": 2,
            "Friendly": 1
        }
        df["tournament_importance"] = df["tournament"].map(tournament_importance).fillna(1)
        return df

    def encode_target(self, target: pd.Series) -> np.ndarray:
        """
        Encode target variable.

        Args:
            target: Series with outcome labels

        Returns:
            Encoded target array
        """
        return self.label_encoder.fit_transform(target)

    def get_target_classes(self) -> List[str]:
        """Get target class names."""
        return self.label_encoder.classes_.tolist()

    def scale_features(
        self,
        X_train: pd.DataFrame,
        X_test: pd.DataFrame
    ) -> Tuple[np.ndarray, np.ndarray]:
        """
        Scale features using StandardScaler.

        Args:
            X_train: Training features
            X_test: Test features

        Returns:
            Tuple of (scaled train features, scaled test features)
        """
        X_train_scaled = self.scaler.fit_transform(X_train)
        X_test_scaled = self.scaler.transform(X_test)

        logger.info("Features scaled using StandardScaler")
        return X_train_scaled, X_test_scaled
