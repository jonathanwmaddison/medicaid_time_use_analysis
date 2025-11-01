"""
Parse the ATUS-CPS .dat file into CSV format
Extracts only the variables we need for the analysis
"""

import pandas as pd
import numpy as np
import logging
from pathlib import Path

from config import RAW_DATA_DIR

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def extract_column_specs_from_stata(do_file_path):
    """
    Extract column specifications from Stata .do file

    Returns:
        List of column names
    """
    with open(do_file_path, 'r') as f:
        content = f.read()

    # Extract variable names between "import delimited" and "using"
    import_section = content.split('import delimited')[1].split('using')[0]
    variables = [v.strip() for v in import_section.strip().split('\n') if v.strip()]

    logger.info(f"Found {len(variables)} variables in Stata .do file")
    return variables


def parse_atus_cps_chunked(dat_file, column_names, chunksize=100000):
    """
    Parse ATUS-CPS .dat file in chunks to handle 1GB file efficiently

    Args:
        dat_file: Path to .dat file
        column_names: List of column names
        chunksize: Number of rows per chunk

    Returns:
        DataFrame with parsed data
    """
    logger.info(f"Parsing {dat_file} with {len(column_names)} columns...")
    logger.info(f"Processing in chunks of {chunksize:,} rows...")

    # Read in chunks
    chunks = []
    total_rows = 0

    try:
        for i, chunk in enumerate(pd.read_csv(dat_file,
                                               names=column_names,
                                               chunksize=chunksize,
                                               low_memory=False,
                                               on_bad_lines='skip')):
            chunks.append(chunk)
            total_rows += len(chunk)

            if (i + 1) % 10 == 0:
                logger.info(f"  Processed {total_rows:,} rows ({len(chunks)} chunks)...")

        logger.info(f"Combining {len(chunks)} chunks...")
        df = pd.concat(chunks, ignore_index=True)
        logger.info(f"Loaded {len(df):,} total rows")

        return df

    except Exception as e:
        logger.error(f"Error parsing file: {e}")
        return None


def filter_key_variables(df):
    """
    Extract only the variables needed for our analysis

    Key variables:
    - tucaseid: ATUS case ID
    - tulineno: Line number (person within household)
    - hryear4: Year
    - hrmonth: Month
    - gestfips: State FIPS
    - gtco: County code
    - tufinlwgt: Final weight
    - teage: Age
    - tesex: Sex
    - peeduca: Education
    - ptdtrace: Race
    - pehspnon: Hispanic origin
    - teio1cow: Class of worker
    - telfs: Labor force status
    - trdpftpt: Full/part time status
    - temjot: Multiple jobs
    - trernwa: Weekly earnings
    - trchildnum: Number of own children
    - prchld: Presence of own children
    - pecohab: Cohabitation status
    - prcitshp: Citizenship status
    - peinusyr: Years in US
    - penatvty: Country of birth
    - pemntvty: Mother's country of birth
    - pefntvty: Father's country of birth
    - Medicaid/health insurance variables (if available)
    """

    # Core identification variables
    key_vars = {
        'tucaseid': 'case_id',
        'tulineno': 'line_no',
        'hryear4': 'year',
        'hrmonth': 'month',
        'gestfips': 'state_fips',
        'gtco': 'county_code',
        'tufinlwgt': 'weight',
    }

    # Demographics
    demo_vars = {
        'teage': 'age',
        'tesex': 'sex',
        'peeduca': 'education',
        'ptdtrace': 'race',
        'pehspnon': 'hispanic',
        'pemaritl': 'marital_status',
    }

    # Labor force
    labor_vars = {
        'telfs': 'labor_force_status',
        'temjot': 'multiple_jobs',
        'trdpftpt': 'fulltime_parttime',
        'trernwa': 'weekly_earnings',
        'teschenr': 'school_enrollment',
        'teschlvl': 'school_level',
    }

    # Household/family
    family_vars = {
        'trchildnum': 'num_own_children',
        'prchld': 'presence_children',
        'trnumhou': 'num_hh_members',
        'tryhhchild': 'youngest_child_age',
        'hefaminc': 'family_income',
    }

    # Disability indicators (look for these)
    disability_vars = {
        'pedisdrs': 'disability_difficulty_dressing',
        'pedisear': 'disability_difficulty_hearing',
        'pediseye': 'disability_difficulty_seeing',
        'pedisout': 'disability_difficulty_going_out',
        'pedisphy': 'disability_difficulty_physical',
        'pedisrem': 'disability_difficulty_remembering',
    }

    # Combine all
    all_vars = {**key_vars, **demo_vars, **labor_vars, **family_vars, **disability_vars}

    # Filter to available columns
    available_vars = {k: v for k, v in all_vars.items() if k in df.columns}

    logger.info(f"Filtering to {len(available_vars)} key variables...")
    logger.info(f"  Found: {list(available_vars.keys())[:10]}...")

    df_filtered = df[list(available_vars.keys())].copy()
    df_filtered.columns = list(available_vars.values())

    return df_filtered


def process_atus_cps_file():
    """
    Main function to process ATUS-CPS data
    """
    logger.info("="*80)
    logger.info("PROCESSING ATUS-CPS DATA FILE")
    logger.info("="*80)

    # File paths
    atus_dir = Path("/Users/jonathanmaddison/dev/medicaid_time_use_analysis/atuscps-0323")
    dat_file = atus_dir / "atuscps_0323.dat"
    do_file = atus_dir / "atuscps_0323.do"

    # Extract column names from Stata file
    logger.info("\n[1/4] Extracting column specifications...")
    column_names = extract_column_specs_from_stata(do_file)

    # Parse data file
    logger.info("\n[2/4] Parsing data file...")
    df = parse_atus_cps_chunked(dat_file, column_names, chunksize=100000)

    if df is None:
        logger.error("Failed to parse data file")
        return None

    # Filter to key variables
    logger.info("\n[3/4] Filtering to key variables...")
    df_filtered = filter_key_variables(df)

    # Filter to analysis years
    logger.info("\n[4/4] Filtering to analysis years (2019, 2021-2023)...")
    df_filtered = df_filtered[df_filtered['year'].isin([2019, 2021, 2022, 2023])].copy()
    logger.info(f"Filtered to {len(df_filtered):,} records in analysis years")

    # Save to CSV
    output_file = RAW_DATA_DIR / "atus_cps_real.csv"
    logger.info(f"\nSaving to {output_file}...")
    df_filtered.to_csv(output_file, index=False)

    # Print summary
    logger.info("\n" + "="*80)
    logger.info("DATA PROCESSING COMPLETE")
    logger.info("="*80)
    logger.info(f"Total records: {len(df_filtered):,}")
    logger.info(f"Years: {sorted(df_filtered['year'].unique())}")
    logger.info(f"Columns: {len(df_filtered.columns)}")
    logger.info(f"\nYear distribution:")
    print(df_filtered['year'].value_counts().sort_index())

    return df_filtered


if __name__ == "__main__":
    df = process_atus_cps_file()
