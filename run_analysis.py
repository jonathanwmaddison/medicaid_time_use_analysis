#!/usr/bin/env python3
"""
Main script to run complete Medicaid time-use analysis

Usage:
    python run_analysis.py --synthetic     # Use synthetic data (for testing)
    python run_analysis.py --real          # Use real IPUMS data (requires manual download)
"""

import sys
import argparse
from pathlib import Path

# Add code directory to path
sys.path.insert(0, str(Path(__file__).parent / 'code'))

from download_data import download_election_data, prepare_election_data, classify_trump_counties
from create_synthetic_data import save_synthetic_data
from analysis import run_complete_analysis
from config import RAW_DATA_DIR


def main():
    """Main execution function"""
    parser = argparse.ArgumentParser(
        description='Run Medicaid time-use analysis with Trump county stratification'
    )
    parser.add_argument(
        '--mode',
        choices=['synthetic', 'real'],
        default='synthetic',
        help='Use synthetic data (for testing) or real IPUMS data'
    )

    args = parser.parse_args()
    use_synthetic = (args.mode == 'synthetic')

    print("="*80)
    print("MEDICAID TIME-USE ANALYSIS")
    print("Replicating AEI Study with Trump County Stratification")
    print("="*80)
    print(f"Mode: {'SYNTHETIC DATA (for testing)' if use_synthetic else 'REAL IPUMS DATA'}")
    print("="*80)
    print()

    # Step 1: Download and process election data
    print("[STEP 1/5] Downloading election data...")
    print("-"*80)
    election_df = download_election_data()

    if election_df is not None:
        processed = prepare_election_data(election_df, year=2020)
        classified = classify_trump_counties(processed, threshold=50.0)

        output_file = RAW_DATA_DIR / "county_trump_votes_2020.csv"
        classified.to_csv(output_file, index=False)
        print(f"✓ Election data saved to {output_file}\n")
    else:
        print("✗ Failed to download election data")
        return 1

    # Step 2: Handle ATUS/CPS data
    if use_synthetic:
        print("[STEP 2/5] Generating synthetic ATUS and CPS data...")
        print("-"*80)
        save_synthetic_data()
        print("✓ Synthetic data generated\n")
    else:
        print("[STEP 2/5] Checking for real IPUMS data...")
        print("-"*80)
        required_files = [
            'cps_asec_extract.csv',
            'atus_person_extract.csv',
            'atus_activity_extract.csv'
        ]

        missing = []
        for filename in required_files:
            filepath = RAW_DATA_DIR / filename
            if filepath.exists():
                print(f"✓ Found: {filename}")
            else:
                print(f"✗ Missing: {filename}")
                missing.append(filename)

        if missing:
            print("\nMissing required data files!")
            print("Please download from IPUMS (see instructions in download_data.py)")
            return 1

        print("✓ All required data files found\n")

    # Step 3-5: Run main analysis
    print("[STEP 3-5/5] Running analysis pipeline...")
    print("-"*80)

    try:
        analysis, results = run_complete_analysis(use_synthetic=use_synthetic)
        print("\n✓ Analysis completed successfully!")

        print("\n" + "="*80)
        print("OUTPUT FILES:")
        print("="*80)
        print(f"  Tables: {Path('output/tables').absolute()}")
        print(f"  Logs: {Path('logs').absolute()}")

        return 0

    except Exception as e:
        print(f"\n✗ Analysis failed: {e}")
        import traceback
        traceback.print_exc()
        return 1


if __name__ == "__main__":
    sys.exit(main())
