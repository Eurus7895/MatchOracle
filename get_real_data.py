#!/usr/bin/env python3
"""
Simple wrapper script to download real football data.

This script downloads historical match data and FIFA rankings,
then prepares them for use with MatchOracle.
"""

import sys
import subprocess
from pathlib import Path


def main():
    """Run the data download script."""
    print("=" * 60)
    print("MATCHORACLE - DOWNLOADING REAL DATA")
    print("=" * 60)
    print()
    print("This script will download:")
    print("  • International football results (1872-2024)")
    print("  • FIFA world rankings")
    print("  • World Cup historical data")
    print()
    print("Data will be saved to data/raw/ and data/processed/")
    print()

    # Check if scripts directory exists
    script_path = Path("scripts/download_real_data.py")
    if not script_path.exists():
        print(f"Error: {script_path} not found!")
        sys.exit(1)

    # Run the download script
    try:
        subprocess.run([sys.executable, str(script_path)], check=True)
        print()
        print("=" * 60)
        print("SUCCESS! Real data downloaded and processed.")
        print("=" * 60)
        print()
        print("Next steps:")
        print("  1. Train model with real data:")
        print("     python train_model.py")
        print()
        print("  2. Or run the web app (will auto-train if needed):")
        print("     python app.py")
        print()
    except subprocess.CalledProcessError as e:
        print(f"\nError: Data download failed with exit code {e.returncode}")
        sys.exit(1)
    except KeyboardInterrupt:
        print("\n\nDownload cancelled by user.")
        sys.exit(1)


if __name__ == "__main__":
    main()
