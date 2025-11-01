"""
Process real ATUS respondent and activity files
Link with CPS data and election data for complete analysis
"""

import pandas as pd
import numpy as np
import logging
from pathlib import Path
import re

from config import RAW_DATA_DIR, PROCESSED_DATA_DIR, ANALYSIS_YEARS

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def extract_stata_columns(do_file):
    """Extract column names from Stata .do file"""
    with open(do_file, 'r') as f:
        content = f.read()

    # Extract variable names between "import delimited" and "using"
    import_section = content.split('import delimited')[1].split('using')[0]
    variables = [v.strip() for v in import_section.strip().split('\n') if v.strip()]

    return variables


def parse_respondent_file():
    """
    Parse ATUS respondent file to get key variables

    Key variables needed:
    - tucaseid: Case ID
    - tuyear: Year
    - tufinlwgt: Final person weight
    - teage: Age
    - tesex: Sex
    - telfs: Labor force status
    - trchildnum: Number of own children < 18
    - tryhhchild: Age of youngest household child
    - trnumhou: Number of household members
    - gestfips: State FIPS
    - gtco: County code
    - ptdtrace: Race
    - pehspnon: Hispanic origin
    - trernwa: Weekly earnings
    """
    logger.info("="*80)
    logger.info("PARSING ATUS RESPONDENT FILE")
    logger.info("="*80)

    data_dir = Path("data")
    dat_file = data_dir / "atusresp_0323.dat"
    do_file = data_dir / "atusresp_0323.do"

    # Extract column names
    logger.info("Extracting column specifications...")
    columns = extract_stata_columns(do_file)
    logger.info(f"Found {len(columns)} columns")

    # Parse data file (has headers)
    logger.info(f"Parsing {dat_file.name}...")
    df = pd.read_csv(dat_file, low_memory=False)
    logger.info(f"Loaded {len(df):,} records")

    # Lowercase column names for consistency
    df.columns = df.columns.str.lower()

    # Filter to analysis years
    df = df[df['tuyear'].isin(ANALYSIS_YEARS)].copy()
    logger.info(f"Filtered to {len(df):,} records in years {ANALYSIS_YEARS}")

    # Select key variables
    key_vars = {
        'tucaseid': 'case_id',
        'tuyear': 'year',
        'tufinlwgt': 'weight',
        'teage': 'age',
        'tesex': 'sex',
        'telfs': 'labor_force_status',
        'trchildnum': 'num_own_children',
        'tryhhchild': 'youngest_child_age',
        'trnumhou': 'num_hh_members',
        'gestfips': 'state_fips',
        'gtco': 'county_code',
        'ptdtrace': 'race',
        'pehspnon': 'hispanic',
        'trernwa': 'weekly_earnings',
        'gtmetsta': 'metro_status',
        'peeduca': 'education',
        'pemaritl': 'marital_status',
        'hefaminc': 'family_income',
    }

    available_vars = {k: v for k, v in key_vars.items() if k in df.columns}
    logger.info(f"Extracting {len(available_vars)} key variables...")

    df_filtered = df[list(available_vars.keys())].copy()
    df_filtered.columns = list(available_vars.values())

    # Save
    output_file = RAW_DATA_DIR / "atus_respondent_real.csv"
    df_filtered.to_csv(output_file, index=False)
    logger.info(f"Saved to {output_file}")

    return df_filtered


def parse_activity_file():
    """
    Parse ATUS activity file to get time-use data

    Key variables:
    - tucaseid: Case ID
    - tuactivity_n: Activity code (6-digit ATUS code)
    - tuactdur24: Duration in minutes
    """
    logger.info("\n" + "="*80)
    logger.info("PARSING ATUS ACTIVITY FILE")
    logger.info("="*80)

    data_dir = Path("data")
    dat_file = data_dir / "atusact_0323.dat"
    do_file = data_dir / "atusact_0323.do"

    # Extract column names
    logger.info("Extracting column specifications...")
    columns = extract_stata_columns(do_file)
    logger.info(f"Found {len(columns)} columns")

    # Parse in chunks due to size (509 MB) - file has headers
    logger.info(f"Parsing {dat_file.name} in chunks...")
    chunks = []

    for i, chunk in enumerate(pd.read_csv(dat_file, chunksize=500000, low_memory=False)):
        # Lowercase column names
        chunk.columns = chunk.columns.str.lower()
        chunks.append(chunk)
        if (i + 1) % 5 == 0:
            logger.info(f"  Processed {(i+1)*500000:,} rows...")

    df = pd.concat(chunks, ignore_index=True)
    logger.info(f"Loaded {len(df):,} activity records")

    # Select key variables
    key_vars = {
        'tucaseid': 'case_id',
        'trcodep': 'activity_code',  # TRCODEP is the 6-digit ATUS activity code
        'tuactdur24': 'duration_minutes',
    }

    available_vars = {k: v for k, v in key_vars.items() if k in df.columns}
    logger.info(f"Extracting {len(available_vars)} key variables...")

    df_filtered = df[list(available_vars.keys())].copy()
    df_filtered.columns = list(available_vars.values())

    # Save
    output_file = RAW_DATA_DIR / "atus_activity_real.csv"
    df_filtered.to_csv(output_file, index=False)
    logger.info(f"Saved to {output_file}")

    return df_filtered


def aggregate_time_use(activity_df):
    """
    Aggregate activities into key time-use categories

    ATUS activity codes:
    - 120303: Watching TV
    - 120307: Playing games
    - 120308: Computer use for leisure
    - 050403-050404: Job search
    - 020101-020199: Housework
    - 070101-070199: Shopping
    - 030101-030199: Caring for HH children
    - 030201-030299: Caring for HH adults
    - 050101-050199: Work
    """
    logger.info("\n" + "="*80)
    logger.info("AGGREGATING TIME-USE CATEGORIES")
    logger.info("="*80)

    # Define activity categories
    def categorize_activity(code):
        # Convert to int if string
        try:
            code = int(code)
        except (ValueError, TypeError):
            return 'other'

        if code == 120303:
            return 'tv_movies'
        elif code in [120307, 120308]:
            return 'video_games'
        elif code in [50403, 50404]:
            return 'job_search'
        elif 20101 <= code <= 20199:
            return 'housework'
        elif 70101 <= code <= 70199:
            return 'shopping'
        elif 30101 <= code <= 30199:
            return 'care_hh_children'
        elif 30201 <= code <= 30299:
            return 'care_hh_adults'
        elif 50101 <= code <= 50199:
            return 'work'
        else:
            return 'other'

    logger.info("Categorizing activities...")
    activity_df['category'] = activity_df['activity_code'].apply(categorize_activity)

    # Aggregate by person and category
    logger.info("Aggregating by person and category...")
    time_use = activity_df.groupby(['case_id', 'category'])['duration_minutes'].sum().unstack(fill_value=0)

    # Create combined categories
    time_use['tv_games'] = time_use.get('tv_movies', 0) + time_use.get('video_games', 0)
    time_use['housework_errands'] = time_use.get('housework', 0) + time_use.get('shopping', 0)
    time_use['care_others'] = time_use.get('care_hh_children', 0) + time_use.get('care_hh_adults', 0)

    # Select key variables
    keep_cols = ['tv_games', 'job_search', 'housework_errands', 'care_others', 'work']
    time_use_final = time_use[[c for c in keep_cols if c in time_use.columns]].copy()

    logger.info(f"Aggregated time use for {len(time_use_final):,} persons")
    logger.info(f"Categories: {list(time_use_final.columns)}")

    return time_use_final.reset_index()


def main():
    """
    Main processing function
    """
    logger.info("\n" + "="*80)
    logger.info("COMPLETE ATUS DATA PROCESSING PIPELINE")
    logger.info("="*80)

    # 1. Parse respondent file
    respondent_df = parse_respondent_file()

    # 2. Parse activity file
    activity_df = parse_activity_file()

    # 3. Aggregate time use
    time_use_df = aggregate_time_use(activity_df)

    # 4. Link respondent and time use
    logger.info("\n" + "="*80)
    logger.info("LINKING RESPONDENT AND TIME-USE DATA")
    logger.info("="*80)

    combined = respondent_df.merge(time_use_df, on='case_id', how='inner')
    logger.info(f"Linked dataset: {len(combined):,} records")

    # 5. Save combined file
    output_file = PROCESSED_DATA_DIR / "atus_complete_real.csv"
    combined.to_csv(output_file, index=False)
    logger.info(f"Saved complete dataset to {output_file}")

    # Summary
    logger.info("\n" + "="*80)
    logger.info("DATA PROCESSING COMPLETE!")
    logger.info("="*80)
    logger.info(f"Total records: {len(combined):,}")
    logger.info(f"Years: {sorted(combined['year'].unique())}")
    logger.info(f"Variables: {len(combined.columns)}")
    logger.info(f"\nYear distribution:")
    print(combined['year'].value_counts().sort_index())

    logger.info(f"\nTime-use summary (mean minutes/day):")
    time_cols = ['tv_games', 'job_search', 'housework_errands', 'care_others', 'work']
    for col in time_cols:
        if col in combined.columns:
            mean_min = combined[col].mean()
            mean_hr = mean_min / 60
            logger.info(f"  {col}: {mean_min:.1f} min/day ({mean_hr:.2f} hrs/day)")

    return combined


if __name__ == "__main__":
    df = main()
