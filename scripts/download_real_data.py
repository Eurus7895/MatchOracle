#!/usr/bin/env python3
"""
Script to download and prepare real historical football data.

Data Sources:
1. International Football Results (1872-2024) - GitHub
2. FIFA World Rankings - Public datasets
3. World Cup Historical Data
"""

import os
import requests
import pandas as pd
from pathlib import Path
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def download_file(url: str, output_path: str) -> bool:
    """Download a file from URL."""
    try:
        logger.info(f"Downloading from {url}...")
        response = requests.get(url, timeout=30)
        response.raise_for_status()

        with open(output_path, 'wb') as f:
            f.write(response.content)

        logger.info(f"Saved to {output_path}")
        return True
    except Exception as e:
        logger.error(f"Failed to download {url}: {e}")
        return False


def download_international_results():
    """Download international football results dataset."""
    logger.info("=" * 60)
    logger.info("Downloading International Football Results Dataset")
    logger.info("=" * 60)

    # Source: Mart Jürisoo's dataset on GitHub
    url = "https://raw.githubusercontent.com/martj42/international_results/master/results.csv"
    output_path = "data/raw/international_results.csv"

    if download_file(url, output_path):
        # Load and preview
        df = pd.read_csv(output_path)
        logger.info(f"\nDataset shape: {df.shape}")
        logger.info(f"Date range: {df['date'].min()} to {df['date'].max()}")
        logger.info(f"Total matches: {len(df)}")
        logger.info(f"\nColumns: {df.columns.tolist()}")
        logger.info(f"\nFirst few rows:\n{df.head()}")
        return df
    return None


def download_fifa_rankings():
    """Download FIFA world rankings dataset."""
    logger.info("\n" + "=" * 60)
    logger.info("Downloading FIFA World Rankings Dataset")
    logger.info("=" * 60)

    # Try multiple sources
    sources = [
        {
            "name": "FIFA Rankings (GitHub)",
            "url": "https://raw.githubusercontent.com/martj42/international_results/master/fifa_ranking.csv",
            "output": "data/raw/fifa_rankings.csv"
        }
    ]

    for source in sources:
        logger.info(f"\nTrying {source['name']}...")
        if download_file(source['url'], source['output']):
            df = pd.read_csv(source['output'])
            logger.info(f"Dataset shape: {df.shape}")
            logger.info(f"Date range: {df['rank_date'].min()} to {df['rank_date'].max()}")
            logger.info(f"Unique teams: {df['country_full'].nunique()}")
            logger.info(f"\nColumns: {df.columns.tolist()}")
            logger.info(f"\nFirst few rows:\n{df.head()}")
            return df

    logger.warning("Could not download FIFA rankings")
    return None


def download_world_cup_data():
    """Download World Cup specific data."""
    logger.info("\n" + "=" * 60)
    logger.info("Downloading World Cup Historical Data")
    logger.info("=" * 60)

    sources = [
        {
            "name": "World Cup Matches",
            "url": "https://raw.githubusercontent.com/jfjelstul/worldcup/master/data-csv/matches.csv",
            "output": "data/raw/world_cup_matches.csv"
        }
    ]

    for source in sources:
        logger.info(f"\nTrying {source['name']}...")
        if download_file(source['url'], source['output']):
            df = pd.read_csv(source['output'])
            logger.info(f"Dataset shape: {df.shape}")
            logger.info(f"\nColumns: {df.columns.tolist()}")
            logger.info(f"\nFirst few rows:\n{df.head()}")
            return df

    logger.warning("Could not download World Cup data")
    return None


def process_international_results(df: pd.DataFrame) -> pd.DataFrame:
    """Process and clean international results data."""
    logger.info("\n" + "=" * 60)
    logger.info("Processing International Results")
    logger.info("=" * 60)

    # Create a copy
    processed = df.copy()

    # Convert date to datetime
    processed['date'] = pd.to_datetime(processed['date'])

    # Add result column
    def get_result(row):
        if row['home_score'] > row['away_score']:
            return 'home_win'
        elif row['home_score'] < row['away_score']:
            return 'away_win'
        else:
            return 'draw'

    processed['result'] = processed.apply(get_result, axis=1)

    # Standardize tournament names
    tournament_mapping = {
        'FIFA World Cup': 'World Cup',
        'FIFA World Cup qualification': 'Qualifier',
        'Friendly': 'Friendly',
        'UEFA Euro': 'Continental Championship',
        'Copa América': 'Continental Championship',
        'African Cup of Nations': 'Continental Championship',
        'AFC Asian Cup': 'Continental Championship',
        'CONCACAF Gold Cup': 'Continental Championship',
    }

    processed['tournament_type'] = processed['tournament'].apply(
        lambda x: tournament_mapping.get(x, 'Other')
    )

    # Filter for relevant matches (last 20 years, major tournaments)
    cutoff_date = pd.Timestamp.now() - pd.Timedelta(days=365*20)
    processed = processed[processed['date'] >= cutoff_date]

    # Focus on major teams (appeared in recent World Cups)
    major_tournaments = ['World Cup', 'Qualifier', 'Continental Championship']
    processed_major = processed[processed['tournament_type'].isin(major_tournaments)]

    logger.info(f"Filtered to {len(processed)} matches from last 20 years")
    logger.info(f"Major tournament matches: {len(processed_major)}")
    logger.info(f"\nTournament distribution:\n{processed['tournament_type'].value_counts()}")

    # Save processed data
    output_path = "data/processed/matches_clean.csv"
    processed.to_csv(output_path, index=False)
    logger.info(f"\nSaved processed data to {output_path}")

    return processed


def process_fifa_rankings(df: pd.DataFrame) -> pd.DataFrame:
    """Process and clean FIFA rankings data."""
    logger.info("\n" + "=" * 60)
    logger.info("Processing FIFA Rankings")
    logger.info("=" * 60)

    # Create a copy
    processed = df.copy()

    # Rename columns for consistency
    column_mapping = {
        'rank_date': 'date',
        'country_full': 'team',
        'rank': 'rank',
        'total_points': 'points'
    }

    # Check which columns exist
    existing_cols = {k: v for k, v in column_mapping.items() if k in processed.columns}
    processed = processed.rename(columns=existing_cols)

    # Ensure required columns
    if 'date' not in processed.columns:
        logger.error("Date column not found in rankings data")
        return None

    if 'team' not in processed.columns:
        logger.error("Team column not found in rankings data")
        return None

    # Convert date
    processed['date'] = pd.to_datetime(processed['date'])

    # Get most recent rankings for each team
    latest_rankings = processed.sort_values('date').groupby('team').last().reset_index()

    logger.info(f"Total rankings records: {len(processed)}")
    logger.info(f"Unique teams: {processed['team'].nunique()}")
    logger.info(f"Date range: {processed['date'].min()} to {processed['date'].max()}")

    # Save processed rankings
    output_path = "data/processed/rankings_clean.csv"
    latest_rankings.to_csv(output_path, index=False)
    logger.info(f"\nSaved latest rankings to {output_path}")

    # Show top 20 teams
    logger.info(f"\nTop 20 teams:\n{latest_rankings.nsmallest(20, 'rank')[['team', 'rank', 'points']]}")

    return latest_rankings


def create_training_dataset(matches_df: pd.DataFrame, rankings_df: pd.DataFrame):
    """Create final training dataset by merging matches and rankings."""
    logger.info("\n" + "=" * 60)
    logger.info("Creating Training Dataset")
    logger.info("=" * 60)

    # Get list of teams in rankings
    ranked_teams = set(rankings_df['team'].unique())

    # Filter matches to only include ranked teams
    matches_filtered = matches_df[
        matches_df['home_team'].isin(ranked_teams) &
        matches_df['away_team'].isin(ranked_teams)
    ].copy()

    logger.info(f"Matches with ranked teams: {len(matches_filtered)}")

    # Save final training dataset
    output_path = "data/processed/training_data.csv"
    matches_filtered.to_csv(output_path, index=False)
    logger.info(f"Saved training dataset to {output_path}")

    # Statistics
    logger.info(f"\nDataset Statistics:")
    logger.info(f"Total matches: {len(matches_filtered)}")
    logger.info(f"Unique home teams: {matches_filtered['home_team'].nunique()}")
    logger.info(f"Unique away teams: {matches_filtered['away_team'].nunique()}")
    logger.info(f"Date range: {matches_filtered['date'].min()} to {matches_filtered['date'].max()}")
    logger.info(f"\nResult distribution:\n{matches_filtered['result'].value_counts()}")
    logger.info(f"\nTournament distribution:\n{matches_filtered['tournament_type'].value_counts()}")

    return matches_filtered


def main():
    """Main function to download and process all data."""
    logger.info("=" * 60)
    logger.info("MATCHORACLE - REAL DATA COLLECTION")
    logger.info("=" * 60)

    # Create directories
    Path("data/raw").mkdir(parents=True, exist_ok=True)
    Path("data/processed").mkdir(parents=True, exist_ok=True)

    # Download datasets
    logger.info("\n[Step 1/4] Downloading datasets...")
    results_df = download_international_results()
    rankings_df = download_fifa_rankings()

    if results_df is None:
        logger.error("Failed to download international results. Exiting.")
        return

    if rankings_df is None:
        logger.error("Failed to download FIFA rankings. Exiting.")
        return

    # Optional: World Cup specific data
    wc_df = download_world_cup_data()

    # Process datasets
    logger.info("\n[Step 2/4] Processing international results...")
    matches_clean = process_international_results(results_df)

    logger.info("\n[Step 3/4] Processing FIFA rankings...")
    rankings_clean = process_fifa_rankings(rankings_df)

    # Create training dataset
    logger.info("\n[Step 4/4] Creating final training dataset...")
    training_data = create_training_dataset(matches_clean, rankings_clean)

    logger.info("\n" + "=" * 60)
    logger.info("DATA COLLECTION COMPLETE!")
    logger.info("=" * 60)
    logger.info("\nFiles created:")
    logger.info("  - data/raw/international_results.csv")
    logger.info("  - data/raw/fifa_rankings.csv")
    logger.info("  - data/processed/matches_clean.csv")
    logger.info("  - data/processed/rankings_clean.csv")
    logger.info("  - data/processed/training_data.csv")
    logger.info("\nNext step: Run 'python train_model.py' to train with real data!")


if __name__ == "__main__":
    main()
