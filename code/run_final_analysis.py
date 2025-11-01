"""
FINAL ANALYSIS: Complete Medicaid Time-Use Study with Trump County Stratification
Links all ATUS files with election data and runs full analysis
"""

import pandas as pd
import numpy as np
import logging
from pathlib import Path

from config import RAW_DATA_DIR, PROCESSED_DATA_DIR, TABLES_DIR, AGE_MIN, AGE_MAX

logging.basicConfig(level=logging.INFO, format='%(message)s')
logger = logging.getLogger(__name__)


def load_and_link_all_data():
    """Load and link ATUS respondent + activity + CPS + election data"""

    logger.info("="*80)
    logger.info("STEP 1: LOADING ALL DATA FILES")
    logger.info("="*80)

    # 1. Load ATUS respondent (already processed)
    logger.info("\n[1/5] Loading ATUS respondent data...")
    resp = pd.read_csv(RAW_DATA_DIR / "atus_respondent_real.csv")
    logger.info(f"  Loaded {len(resp):,} respondent records")

    # 2. Parse CPS file with ALL needed variables
    logger.info("\n[2/5] Parsing ATUS-CPS file with demographics...")
    cps_file = Path("atuscps-0323/atuscps_0323.dat")
    cps = pd.read_csv(cps_file, low_memory=False)
    cps.columns = cps.columns.str.lower()

    # Select needed CPS variables
    cps_vars = {
        'tucaseid': 'case_id',
        'prtage': 'age',
        'pesex': 'sex',
        'gestfips': 'state_fips',
        'gtco': 'county_code',
        'hefaminc': 'family_income',
        'ptdtrace': 'race',
        'pehspnon': 'hispanic',
        'peeduca': 'education',
    }

    cps_available = {k: v for k, v in cps_vars.items() if k in cps.columns}
    cps_filtered = cps[list(cps_available.keys())].copy()
    cps_filtered.columns = list(cps_available.values())

    # Convert case_id to string for merging
    cps_filtered['case_id'] = cps_filtered['case_id'].astype(str)

    logger.info(f"  Extracted {len(cps_filtered):,} CPS records with {len(cps_filtered.columns)} variables")

    # 3. Parse respondent file for weight
    logger.info("\n[3/5] Getting weights from respondent file...")
    resp_file = Path("data/atusresp_0323.dat")
    resp_full = pd.read_csv(resp_file, usecols=['TUCASEID', 'TUFNWGTP'], low_memory=False)
    resp_full.columns = ['case_id', 'weight']
    resp_full['case_id'] = resp_full['case_id'].astype(str)

    logger.info(f"  Extracted weights for {len(resp_full):,} records")

    # 4. Load already-processed time-use data
    logger.info("\n[4/5] Loading time-use data...")
    time_use = pd.read_csv(PROCESSED_DATA_DIR / "atus_complete_real.csv")
    time_use['case_id'] = time_use['case_id'].astype(str)

    logger.info(f"  Loaded time-use for {len(time_use):,} persons")

    # 5. Load election data
    logger.info("\n[5/5] Loading election data...")
    election = pd.read_csv(RAW_DATA_DIR / "county_trump_votes_2020.csv")
    # Ensure county_fips is string for merging
    election['county_fips'] = election['county_fips'].astype(str).str.zfill(5)

    logger.info(f"  Loaded {len(election):,} counties")

    # Link all files
    logger.info("\n" + "="*80)
    logger.info("STEP 2: LINKING ALL FILES")
    logger.info("="*80)

    # Start with time-use (filtered to analysis years)
    logger.info("\nLinking time-use → CPS...")
    combined = time_use.merge(cps_filtered, on='case_id', how='left')
    logger.info(f"  Result: {len(combined):,} records")

    logger.info("\nLinking → weights...")
    combined = combined.merge(resp_full, on='case_id', how='left')
    logger.info(f"  Result: {len(combined):,} records")

    # Create county FIPS for election merge
    combined['county_fips'] = (
        combined['state_fips'].astype(int).astype(str).str.zfill(2) +
        combined['county_code'].astype(int).astype(str).str.zfill(3)
    )

    logger.info("\nLinking → election data...")
    combined = combined.merge(
        election[['county_fips', 'trump_pct', 'pro_trump']],
        on='county_fips',
        how='left'
    )

    county_match_rate = combined['trump_pct'].notna().mean()
    logger.info(f"  Result: {len(combined):,} records")
    logger.info(f"  County linkage rate: {county_match_rate*100:.1f}%")

    # Save complete linked file
    output_file = PROCESSED_DATA_DIR / "atus_complete_linked_real.csv"
    combined.to_csv(output_file, index=False)
    logger.info(f"\nSaved complete linked data to {output_file}")

    return combined


def define_analytic_population(df):
    """
    Define analytic population following AEI methodology

    Since we don't have ASEC Medicaid variable, use income proxy:
    - Medicaid income limits are ~138% FPL for expansion states, 100% for non-expansion
    - Use lowest income categories as proxy for Medicaid eligibility
    """

    logger.info("\n" + "="*80)
    logger.info("STEP 3: DEFINING ANALYTIC POPULATION")
    logger.info("="*80)

    n_start = len(df)

    # Age 19-64
    df = df[(df['age'] >= AGE_MIN) & (df['age'] <= AGE_MAX)].copy()
    logger.info(f"\n  Age {AGE_MIN}-{AGE_MAX}: {len(df):,} ({len(df)/n_start*100:.1f}%)")

    # Low income (Medicaid proxy - codes 1-4 are < $25k)
    # HEFAMINC codes: 1-16, with 1-4 being lowest incomes
    df['low_income'] = df['family_income'] <= 4
    df_medicaid = df[df['low_income']].copy()
    logger.info(f"  Low income (Medicaid proxy): {len(df_medicaid):,} ({len(df_medicaid)/n_start*100:.1f}%)")

    # Childless
    df_medicaid = df_medicaid[df_medicaid['num_own_children'] == 0].copy()
    logger.info(f"  Childless: {len(df_medicaid):,} ({len(df_medicaid)/n_start*100:.1f}%)")

    # Define work status (labor force status: 1-2 = employed/unemployed, 3-4 = NILF)
    df_medicaid['working'] = df_medicaid['labor_force_status'].isin([1, 2])

    logger.info(f"\nFinal analytic sample: {len(df_medicaid):,}")
    logger.info(f"  Working: {df_medicaid['working'].sum():,} ({df_medicaid['working'].mean()*100:.1f}%)")
    logger.info(f"  Not working: {(~df_medicaid['working']).sum():,} ({(~df_medicaid['working']).mean()*100:.1f}%)")

    return df_medicaid


def compute_weighted_estimates(df, group_vars, time_vars, weight_var='weight'):
    """Compute weighted means by group"""

    def wmean(x, w):
        return np.average(x, weights=w)

    results = []

    for group_name, group_df in df.groupby(group_vars):
        if not isinstance(group_name, tuple):
            group_name = (group_name,)

        row = dict(zip(group_vars, group_name))
        row['n_unweighted'] = len(group_df)
        row['n_weighted'] = group_df[weight_var].sum()

        for var in time_vars:
            if var in group_df.columns:
                mean_min = wmean(group_df[var].fillna(0), group_df[weight_var])
                row[f'{var}_min_day'] = mean_min
                row[f'{var}_hr_day'] = mean_min / 60
                row[f'{var}_hr_month'] = (mean_min / 60) * 30

        results.append(row)

    return pd.DataFrame(results)


def run_analysis(df):
    """Run complete stratified analysis"""

    logger.info("\n" + "="*80)
    logger.info("STEP 4: RUNNING STRATIFIED ANALYSIS")
    logger.info("="*80)

    time_vars = ['tv_games', 'job_search', 'housework_errands', 'care_others', 'work']

    results = {}

    # 1. By work status
    logger.info("\n[1/3] By work status (AEI replication)...")
    results['by_work_status'] = compute_weighted_estimates(df, ['working'], time_vars)

    # 2. By work status × Trump county (only those with county data)
    logger.info("\n[2/3] By work status × Trump county...")
    df_counties = df[df['pro_trump'].notna()].copy()
    logger.info(f"  Using {len(df_counties):,} records with county data ({len(df_counties)/len(df)*100:.1f}%)")

    if len(df_counties) > 0:
        results['by_work_and_county'] = compute_weighted_estimates(
            df_counties, ['working', 'pro_trump'], time_vars
        )

    # 3. By Trump county only
    logger.info("\n[3/3] By Trump county (all persons)...")
    if len(df_counties) > 0:
        results['by_county'] = compute_weighted_estimates(
            df_counties, ['pro_trump'], time_vars
        )

    return results


def save_and_display_results(results):
    """Save results and print summary"""

    logger.info("\n" + "="*80)
    logger.info("STEP 5: SAVING RESULTS")
    logger.info("="*80)

    for name, df in results.items():
        output_file = TABLES_DIR / f"real_results_{name}.csv"
        df.to_csv(output_file, index=False)
        logger.info(f"  Saved {output_file.name}")

    # Print summary
    print("\n" + "="*80)
    print("FINAL RESULTS: MEDICAID TIME-USE ANALYSIS")
    print("="*80)

    df_work = results['by_work_status']

    for _, row in df_work.iterrows():
        status = "WORKING" if row['working'] else "NOT WORKING"
        print(f"\n{status} (n={row['n_unweighted']:,.0f})")
        print(f"  TV + games: {row.get('tv_games_hr_day', 0):.2f} hrs/day ({row.get('tv_games_hr_month', 0):.0f} hrs/month)")
        print(f"  Job search: {row.get('job_search_min_day', 0):.1f} min/day")
        print(f"  Housework + errands: {row.get('housework_errands_hr_day', 0):.2f} hrs/day")
        print(f"  Caring for others: {row.get('care_others_min_day', 0):.1f} min/day")
        if row['working']:
            print(f"  Work: {row.get('work_hr_day', 0):.2f} hrs/day ({row.get('work_hr_month', 0):.0f} hrs/month)")

    if 'by_work_and_county' in results:
        print("\n" + "="*80)
        print("STRATIFICATION BY TRUMP COUNTY")
        print("="*80)

        df_county = results['by_work_and_county']
        for _, row in df_county.iterrows():
            status = "WORKING" if row['working'] else "NOT WORKING"
            print(f"\n{status} - {row['pro_trump']} (n={row['n_unweighted']:,.0f})")
            print(f"  TV + games: {row.get('tv_games_hr_day', 0):.2f} hrs/day")


def main():
    """Main execution function"""

    print("\n" + "="*100)
    print(" "*30 + "MEDICAID TIME-USE ANALYSIS")
    print(" "*20 + "WITH REAL ATUS DATA AND TRUMP COUNTY STRATIFICATION")
    print("="*100)

    # Load and link all data
    df = load_and_link_all_data()

    # Define analytic population
    df_analytic = define_analytic_population(df)

    # Run stratified analysis
    results = run_analysis(df_analytic)

    # Save and display
    save_and_display_results(results)

    print("\n" + "="*100)
    print("ANALYSIS COMPLETE!")
    print("="*100)
    print(f"Results saved to: {TABLES_DIR}")

    return df_analytic, results


if __name__ == "__main__":
    df_analytic, results = main()
