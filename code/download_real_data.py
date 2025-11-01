"""
Download real ATUS and CPS-ASEC microdata from BLS and Census
Based on methods from asdfree.com and BLS documentation
"""

import logging
import requests
import zipfile
import io
from pathlib import Path
from typing import List
import pandas as pd
import time

from config import RAW_DATA_DIR

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def download_atus_file(year: int, file_type: str) -> pd.DataFrame:
    """
    Download ATUS file from BLS

    Args:
        year: Survey year (e.g., 2023, 2022, 2021, 2019)
        file_type: One of 'resp' (respondent), 'act' (activity), 'rost' (roster), 'wgts' (weights)

    Returns:
        DataFrame with the data
    """
    base_url = "https://www.bls.gov/tus/datafiles"
    filename = f"atus{file_type}-{year}.zip"
    url = f"{base_url}/{filename}"

    logger.info(f"Downloading {filename} from BLS...")

    headers = {
        'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
        'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
        'Accept-Language': 'en-US,en;q=0.5',
        'Connection': 'keep-alive',
        'Upgrade-Insecure-Requests': '1',
    }

    try:
        response = requests.get(url, headers=headers, timeout=120)
        response.raise_for_status()

        # Check if we got a real ZIP file
        if len(response.content) < 10000 and b'<html' in response.content.lower():
            logger.error(f"Received HTML instead of ZIP file (likely blocked)")
            logger.error(f"Response size: {len(response.content)} bytes")
            return None

        logger.info(f"Downloaded {len(response.content):,} bytes")

        # Extract ZIP file in memory
        with zipfile.ZipFile(io.BytesIO(response.content)) as z:
            # Find the .dat file
            dat_files = [name for name in z.namelist() if name.endswith('.dat')]
            if not dat_files:
                logger.error(f"No .dat file found in ZIP")
                return None

            dat_file = dat_files[0]
            logger.info(f"Extracting {dat_file}...")

            with z.open(dat_file) as f:
                df = pd.read_csv(f)
                # Lowercase column names (as per asdfree pattern)
                df.columns = df.columns.str.lower()

        logger.info(f"Loaded {len(df):,} records with {len(df.columns)} columns")

        # Save to disk
        output_file = RAW_DATA_DIR / f"atus_{file_type}_{year}.csv"
        df.to_csv(output_file, index=False)
        logger.info(f"Saved to {output_file}")

        return df

    except Exception as e:
        logger.error(f"Failed to download {url}: {e}")
        return None


def download_all_atus_years(years: List[int] = [2019, 2021, 2022, 2023]):
    """
    Download ATUS respondent and activity files for multiple years

    Args:
        years: List of years to download
    """
    logger.info("="*80)
    logger.info(f"DOWNLOADING ATUS DATA FOR YEARS: {years}")
    logger.info("="*80)

    results = {
        'respondent': {},
        'activity': {},
    }

    for year in years:
        logger.info(f"\n{'='*80}")
        logger.info(f"YEAR {year}")
        logger.info(f"{'='*80}")

        # Download respondent file
        logger.info(f"\n[1/2] Respondent file...")
        resp_df = download_atus_file(year, 'resp')
        if resp_df is not None:
            results['respondent'][year] = resp_df
        else:
            logger.warning(f"Failed to download respondent file for {year}")

        time.sleep(2)  # Be polite to BLS servers

        # Download activity file
        logger.info(f"\n[2/2] Activity file...")
        act_df = download_atus_file(year, 'act')
        if act_df is not None:
            results['activity'][year] = act_df
        else:
            logger.warning(f"Failed to download activity file for {year}")

        time.sleep(2)  # Be polite to BLS servers

    return results


def combine_atus_years(results: dict) -> tuple:
    """
    Combine ATUS data from multiple years into single DataFrames

    Args:
        results: Dictionary with 'respondent' and 'activity' DataFrames by year

    Returns:
        Tuple of (combined_respondent_df, combined_activity_df)
    """
    logger.info("\nCombining years...")

    # Combine respondent files
    resp_dfs = list(results['respondent'].values())
    if resp_dfs:
        combined_resp = pd.concat(resp_dfs, ignore_index=True)
        logger.info(f"Combined respondent: {len(combined_resp):,} records")

        output_file = RAW_DATA_DIR / "atus_respondent_combined.csv"
        combined_resp.to_csv(output_file, index=False)
        logger.info(f"Saved to {output_file}")
    else:
        combined_resp = None

    # Combine activity files
    act_dfs = list(results['activity'].values())
    if act_dfs:
        combined_act = pd.concat(act_dfs, ignore_index=True)
        logger.info(f"Combined activity: {len(combined_act):,} records")

        output_file = RAW_DATA_DIR / "atus_activity_combined.csv"
        combined_act.to_csv(output_file, index=False)
        logger.info(f"Saved to {output_file}")
    else:
        combined_act = None

    return combined_resp, combined_act


if __name__ == "__main__":
    # Test download
    years = [2023, 2022, 2021, 2019]
    results = download_all_atus_years(years)

    # Combine years
    if results:
        combined_resp, combined_act = combine_atus_years(results)

        if combined_resp is not None and combined_act is not None:
            logger.info("\n" + "="*80)
            logger.info("SUCCESS! ATUS data downloaded and combined")
            logger.info("="*80)
            logger.info(f"Respondents: {len(combined_resp):,} records")
            logger.info(f"Activities: {len(combined_act):,} records")
        else:
            logger.error("\nFailed to download complete ATUS data")
    else:
        logger.error("\nNo data downloaded")
