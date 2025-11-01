"""
Data downloading module
Downloads election data and provides instructions for ATUS/CPS data
"""

import logging
import requests
import pandas as pd
from pathlib import Path
from typing import Optional
import time
from tqdm import tqdm

from config import RAW_DATA_DIR, ELECTION_DATA_URL

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def download_file(url: str, destination: Path, chunk_size: int = 8192) -> bool:
    """
    Download a file with progress bar

    Args:
        url: URL to download from
        destination: Path to save file
        chunk_size: Size of chunks for streaming download

    Returns:
        bool: True if successful, False otherwise
    """
    try:
        logger.info(f"Downloading from {url}")
        response = requests.get(url, stream=True, timeout=60)
        response.raise_for_status()

        total_size = int(response.headers.get('content-length', 0))

        with open(destination, 'wb') as f:
            with tqdm(total=total_size, unit='B', unit_scale=True, desc=destination.name) as pbar:
                for chunk in response.iter_content(chunk_size=chunk_size):
                    if chunk:
                        f.write(chunk)
                        pbar.update(len(chunk))

        logger.info(f"Successfully downloaded to {destination}")
        return True

    except Exception as e:
        logger.error(f"Failed to download {url}: {e}")
        return False


def download_election_data() -> Optional[pd.DataFrame]:
    """
    Download MIT Election Lab county-level presidential election data

    Returns:
        DataFrame with county-level election results or None if failed
    """
    election_file = RAW_DATA_DIR / "countypres_2000-2020.csv"

    if election_file.exists():
        logger.info(f"Election data already exists at {election_file}")
    else:
        success = download_file(ELECTION_DATA_URL, election_file)
        if not success:
            return None

    logger.info("Loading election data...")
    df = pd.read_csv(election_file, encoding='latin1')
    logger.info(f"Loaded {len(df):,} records from {df['year'].min()}-{df['year'].max()}")

    return df


def prepare_election_data(df: pd.DataFrame, year: int = 2020) -> pd.DataFrame:
    """
    Process election data to calculate Trump vote share by county

    Args:
        df: Raw election data
        year: Election year to use (default 2020)

    Returns:
        DataFrame with county_fips, trump_pct, and classification
    """
    logger.info(f"Processing {year} election data...")

    # Filter to specified year and major party candidates
    df_year = df[df['year'] == year].copy()

    # Standardize candidate names
    df_year['candidate_clean'] = df_year['candidate'].str.upper().str.strip()

    # Calculate two-party vote share by county
    # Group by county and calculate Trump percentage
    results = []

    for (state, county_fips), group in df_year.groupby(['state_po', 'county_fips']):
        if pd.isna(county_fips):
            continue

        # Get Trump and Biden votes
        trump_votes = group[group['candidate_clean'].str.contains('TRUMP', na=False)]['candidatevotes'].sum()
        biden_votes = group[group['candidate_clean'].str.contains('BIDEN', na=False)]['candidatevotes'].sum()
        total_votes = group['candidatevotes'].sum()

        if trump_votes + biden_votes > 0:
            trump_pct = (trump_votes / (trump_votes + biden_votes)) * 100

            results.append({
                'state': state,
                'county_fips': f"{int(county_fips):05d}",
                'trump_votes': trump_votes,
                'biden_votes': biden_votes,
                'total_votes': total_votes,
                'trump_pct': trump_pct,
                'trump_two_party_pct': trump_pct  # Same as trump_pct in two-party calculation
            })

    result_df = pd.DataFrame(results)
    logger.info(f"Processed {len(result_df):,} counties")
    logger.info(f"Mean Trump vote share: {result_df['trump_pct'].mean():.1f}%")

    return result_df


def classify_trump_counties(df: pd.DataFrame, threshold: float = 50.0) -> pd.DataFrame:
    """
    Classify counties as pro-Trump or not based on vote threshold

    Args:
        df: DataFrame with trump_pct column
        threshold: Percentage threshold for classification

    Returns:
        DataFrame with pro_trump classification column
    """
    df = df.copy()
    df['pro_trump'] = (df['trump_pct'] >= threshold).map({
        True: f'Pro-Trump (≥{threshold}%)',
        False: f'Biden/Other (<{threshold}%)'
    })

    logger.info(f"County classification at {threshold}% threshold:")
    logger.info(f"  Pro-Trump counties: {(df['pro_trump'].str.contains('Pro-Trump')).sum():,} "
                f"({(df['pro_trump'].str.contains('Pro-Trump')).mean()*100:.1f}%)")

    return df


def print_data_instructions():
    """
    Print instructions for obtaining ATUS and CPS data
    """
    instructions = """
    ================================================================================
    ATUS AND CPS-ASEC DATA DOWNLOAD INSTRUCTIONS
    ================================================================================

    Due to file size and terms of use, ATUS and CPS-ASEC data must be downloaded
    manually from IPUMS. Follow these steps:

    1. CREATE IPUMS ACCOUNT
       - Go to https://cps.ipums.org/ and https://www.atusdata.org/
       - Register for a free account (same login works for both)

    2. DOWNLOAD ATUS DATA
       - Go to https://www.atusdata.org/atus-action/variables/group
       - Select variables:
         * HOUSEHOLD: YEAR, CASEID, COUNTY, STATEFIP, METAREA
         * PERSON: AGE, SEX, EMPSTAT, UHRSWORKT
         * TIME USE: ACTIVITY, DURATION (minutes)
         * WEIGHTS: TUFINLWGT (final person weight)
       - Select years: 2019, 2021, 2022, 2023
       - Submit extract and download as CSV
       - Save to: {raw_data_dir}/atus_extract.csv

    3. DOWNLOAD CPS-ASEC DATA
       - Go to https://cps.ipums.org/cps-action/variables/group
       - Select variables:
         * CORE: YEAR, CPSID, CPSIDP, STATEFIP, COUNTY
         * PERSON: AGE, SEX, RACE, HISPAN, EDUC, EMPSTAT
         * ASEC HEALTH: HIMCAID (Medicaid coverage)
         * ASEC DISABILITY: GOTVDISA, VETDISAB
         * ASEC INCOME: INCSS, INCSSI (SSI receipt)
         * HOUSEHOLD: NCHILD (number of own children)
       - Select years: 2019, 2021, 2022, 2023
       - Submit extract and download as CSV
       - Save to: {raw_data_dir}/cps_asec_extract.csv

    4. LINKING GUIDE
       - ATUS cases can be linked to CPS via CPSID/CPSIDP variables
       - See: https://assets.ipums.org/_files/webinars/slides/cps_atus04-28-21.pdf

    ================================================================================

    FOR THIS DEMO: We'll create synthetic data that mimics the structure for
    testing the analysis pipeline. Replace with real IPUMS data for actual results.
    ================================================================================
    """.format(raw_data_dir=RAW_DATA_DIR)

    print(instructions)


if __name__ == "__main__":
    print("="*80)
    print("MEDICAID TIME-USE ANALYSIS: DATA DOWNLOAD")
    print("="*80)
    print()

    # Download election data
    print("[1/3] Downloading election data...")
    election_df = download_election_data()

    if election_df is not None:
        # Process and save
        processed = prepare_election_data(election_df, year=2020)
        classified = classify_trump_counties(processed, threshold=50.0)

        output_file = RAW_DATA_DIR / "county_trump_votes_2020.csv"
        classified.to_csv(output_file, index=False)
        logger.info(f"Saved processed election data to {output_file}")

        # Print summary statistics
        print("\n" + "="*80)
        print("ELECTION DATA SUMMARY")
        print("="*80)
        print(f"Total counties: {len(classified):,}")
        print(f"Trump vote share (mean): {classified['trump_pct'].mean():.1f}%")
        print(f"Trump vote share (median): {classified['trump_pct'].median():.1f}%")
        print(f"Counties won by Trump: {(classified['trump_pct'] >= 50).sum():,} "
              f"({(classified['trump_pct'] >= 50).mean()*100:.1f}%)")

    # Print instructions for ATUS/CPS data
    print("\n[2/3] ATUS and CPS-ASEC data...")
    print_data_instructions()
