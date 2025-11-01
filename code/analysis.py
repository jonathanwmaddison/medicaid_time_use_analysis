"""
Main analysis module for Medicaid time-use study
Links ATUS + CPS + election data and computes stratified estimates
"""

import logging
import numpy as np
import pandas as pd
from pathlib import Path
from typing import Dict, Tuple, Optional
from scipy import stats

from config import (
    RAW_DATA_DIR, PROCESSED_DATA_DIR, TABLES_DIR,
    AGE_MIN, AGE_MAX, TRUMP_THRESHOLD, AEI_TARGETS
)

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class MedicaidTimeUseAnalysis:
    """Main analysis class for replicating AEI study with Trump county extension"""

    def __init__(self, use_synthetic: bool = True):
        """
        Initialize analysis

        Args:
            use_synthetic: If True, use synthetic data; if False, look for real IPUMS data
        """
        self.use_synthetic = use_synthetic
        self.cps_df: Optional[pd.DataFrame] = None
        self.atus_person_df: Optional[pd.DataFrame] = None
        self.atus_activity_df: Optional[pd.DataFrame] = None
        self.election_df: Optional[pd.DataFrame] = None
        self.linked_df: Optional[pd.DataFrame] = None
        self.analytic_df: Optional[pd.DataFrame] = None

    def load_data(self):
        """Load all required datasets"""
        logger.info("Loading data files...")

        # Load CPS-ASEC
        cps_file = RAW_DATA_DIR / ("cps_asec_synthetic.csv" if self.use_synthetic else "cps_asec_extract.csv")
        if not cps_file.exists():
            raise FileNotFoundError(f"CPS file not found: {cps_file}")
        self.cps_df = pd.read_csv(cps_file)
        logger.info(f"Loaded CPS: {len(self.cps_df):,} records")

        # Load ATUS person
        atus_person_file = RAW_DATA_DIR / ("atus_person_synthetic.csv" if self.use_synthetic else "atus_person_extract.csv")
        if not atus_person_file.exists():
            raise FileNotFoundError(f"ATUS person file not found: {atus_person_file}")
        self.atus_person_df = pd.read_csv(atus_person_file)
        logger.info(f"Loaded ATUS person: {len(self.atus_person_df):,} records")

        # Load ATUS activity
        atus_activity_file = RAW_DATA_DIR / ("atus_activity_synthetic.csv" if self.use_synthetic else "atus_activity_extract.csv")
        if not atus_activity_file.exists():
            raise FileNotFoundError(f"ATUS activity file not found: {atus_activity_file}")
        self.atus_activity_df = pd.read_csv(atus_activity_file)
        logger.info(f"Loaded ATUS activity: {len(self.atus_activity_df):,} records")

        # Load election data
        election_file = RAW_DATA_DIR / "county_trump_votes_2020.csv"
        if not election_file.exists():
            raise FileNotFoundError(f"Election file not found: {election_file}")
        self.election_df = pd.read_csv(election_file)
        # Ensure county_fips is string for merging
        self.election_df['county_fips'] = self.election_df['county_fips'].astype(str).str.zfill(5)
        logger.info(f"Loaded election data: {len(self.election_df):,} counties")

    def link_datasets(self):
        """Link ATUS to CPS and add election data"""
        logger.info("Linking datasets...")

        # Link ATUS person to CPS via CPSID/CPSIDP
        linked = self.atus_person_df.merge(
            self.cps_df,
            on=['CPSID', 'CPSIDP'],
            how='left',
            suffixes=('_atus', '_cps')
        )

        logger.info(f"ATUS-CPS linkage: {len(linked):,} records")
        # Check linkage using CPS columns (will be NaN for unlinked)
        linkage_rate = linked['AGE_cps'].notna().mean()
        logger.info(f"  Successful linkage rate: {linkage_rate*100:.1f}%")

        # Use CPS version of age for analysis (more complete)
        linked['AGE'] = linked['AGE_cps'].fillna(linked['AGE_atus'])

        # Create county FIPS code for election data merge (as string to match election data)
        linked['county_fips'] = (
            linked['STATEFIP_atus'].astype(int).astype(str).str.zfill(2) +
            linked['COUNTY_atus'].astype(int).astype(str).str.zfill(3)
        )

        # Merge election data
        self.linked_df = linked.merge(
            self.election_df[['county_fips', 'trump_pct', 'pro_trump']],
            on='county_fips',
            how='left'
        )

        county_linkage_rate = self.linked_df['trump_pct'].notna().mean()
        logger.info(f"  Election data linkage rate: {county_linkage_rate*100:.1f}%")

        if county_linkage_rate < 0.5:
            logger.warning("Low county linkage rate - results may be biased toward large metro areas")

    def define_analytic_population(self):
        """Define the analytic population following AEI methodology"""
        logger.info("Defining analytic population...")

        df = self.linked_df.copy()
        n_start = len(df)

        # Age 19-64
        df = df[(df['AGE'] >= AGE_MIN) & (df['AGE'] <= AGE_MAX)]
        logger.info(f"  Age {AGE_MIN}-{AGE_MAX}: {len(df):,} ({len(df)/n_start*100:.1f}%)")

        # Medicaid coverage (HIMCAID == 1)
        df = df[df['HIMCAID'] == 1]
        logger.info(f"  On Medicaid: {len(df):,} ({len(df)/n_start*100:.1f}%)")

        # Childless (NCHILD == 0)
        df = df[df['NCHILD'] == 0]
        logger.info(f"  Childless: {len(df):,} ({len(df)/n_start*100:.1f}%)")

        # "Non-disabled" per AEI definition
        # Exclude those receiving SSI or reporting work-limiting disability
        df['receives_ssi'] = df['INCSSI'] > 0
        df['work_disabled'] = df['WORKDIS'] == 1

        df = df[~df['receives_ssi'] & ~df['work_disabled']]
        logger.info(f"  'Non-disabled' (no SSI, no work disability): {len(df):,} ({len(df)/n_start*100:.1f}%)")

        # Define work status
        df['working'] = df['WORKED_TODAY'] == 1
        logger.info(f"  Working on diary day: {df['working'].sum():,} ({df['working'].mean()*100:.1f}%)")
        logger.info(f"  Not working on diary day: {(~df['working']).sum():,} ({(~df['working']).mean()*100:.1f}%)")

        self.analytic_df = df
        logger.info(f"Final analytic sample: {len(df):,}")

        # Save linked analytic file
        output_file = PROCESSED_DATA_DIR / "analytic_sample.csv"
        df.to_csv(output_file, index=False)
        logger.info(f"Saved analytic sample to {output_file}")

    def aggregate_time_use(self) -> pd.DataFrame:
        """Aggregate ATUS activities into key time-use categories"""
        logger.info("Aggregating time-use measures...")

        # Define activity code groups
        # Note: Specific codes must be mapped before broad ranges to avoid conflicts
        activity_groups = {
            'job_search': [50403, 50404],
            'housework': list(range(20101, 20200)),
            'shopping': list(range(70101, 70200)),
            'care_hh': list(range(30101, 30200)),
            'care_nonhh': list(range(30201, 30300)),
            'work': list(range(50101, 50200)),
            # These specific codes must come AFTER any ranges they might overlap with
            'tv_movies': [120303],
            'video_games': [120307, 120308],
        }

        # Flatten activity codes for mapping (build in order, but specific codes override ranges)
        activity_map = {}

        # First pass: map ranges
        for category, codes in activity_groups.items():
            if category not in ['tv_movies', 'video_games']:  # Skip specific codes
                for code in codes:
                    activity_map[code] = category

        # Second pass: map specific TV and games codes (override any previous mapping)
        for code in activity_groups['tv_movies']:
            activity_map[code] = 'tv_movies'
        for code in activity_groups['video_games']:
            activity_map[code] = 'video_games'

        # Map activities to categories
        activities = self.atus_activity_df.copy()
        activities['category'] = activities['ACTIVITY'].map(activity_map)

        # Aggregate minutes by person and category
        time_use = activities.groupby(['CASEID', 'category'])['DURATION'].sum().unstack(fill_value=0)

        # Create combined categories
        time_use['tv_games'] = time_use.get('tv_movies', 0) + time_use.get('video_games', 0)
        time_use['housework_errands'] = time_use.get('housework', 0) + time_use.get('shopping', 0)
        time_use['care_others'] = time_use.get('care_hh', 0) + time_use.get('care_nonhh', 0)

        # Keep only cases in analytic sample
        time_use = time_use.reset_index()
        time_use = time_use[time_use['CASEID'].isin(self.analytic_df['CASEID'])]

        logger.info(f"Aggregated time use for {len(time_use):,} persons")

        return time_use

    def compute_weighted_means(self, df: pd.DataFrame, group_vars: list,
                                time_vars: list, weight_var: str = 'TUFINLWGT') -> pd.DataFrame:
        """
        Compute weighted means by group

        Args:
            df: DataFrame with data
            group_vars: Variables to group by
            time_vars: Time-use variables to average
            weight_var: Weight variable name

        Returns:
            DataFrame with weighted means and standard errors
        """

        def weighted_mean(x, w):
            """Calculate weighted mean"""
            return np.average(x, weights=w)

        def weighted_se(x, w):
            """Calculate weighted standard error"""
            wm = weighted_mean(x, w)
            n = len(x)
            variance = np.average((x - wm)**2, weights=w)
            return np.sqrt(variance / n)

        results = []

        for group_name, group_df in df.groupby(group_vars):
            if not isinstance(group_name, tuple):
                group_name = (group_name,)

            row = dict(zip(group_vars, group_name))
            row['n_unweighted'] = len(group_df)
            row['n_weighted'] = group_df[weight_var].sum()

            for var in time_vars:
                if var in group_df.columns:
                    values = group_df[var].values
                    weights = group_df[weight_var].values

                    # Minutes per day
                    mean_minutes = weighted_mean(values, weights)
                    se_minutes = weighted_se(values, weights)

                    # Convert to hours
                    row[f'{var}_min_day'] = mean_minutes
                    row[f'{var}_hr_day'] = mean_minutes / 60
                    row[f'{var}_hr_month'] = (mean_minutes / 60) * 30
                    row[f'{var}_se_min'] = se_minutes

            results.append(row)

        return pd.DataFrame(results)

    def run_main_analysis(self) -> Dict[str, pd.DataFrame]:
        """
        Run main analysis: compute time-use by work status and Trump county

        Returns:
            Dictionary of result DataFrames
        """
        logger.info("="*80)
        logger.info("RUNNING MAIN ANALYSIS")
        logger.info("="*80)

        # Merge time-use data with analytic sample
        time_use = self.aggregate_time_use()

        analysis_df = self.analytic_df.merge(time_use, on='CASEID', how='inner')
        logger.info(f"Analysis sample with time use: {len(analysis_df):,}")

        # Define time-use variables
        time_vars = ['tv_games', 'job_search', 'housework_errands', 'care_others', 'work']

        results = {}

        # 1. Overall results by work status (replicating AEI)
        logger.info("\n[1] Computing estimates by work status (AEI replication)...")
        results['by_work_status'] = self.compute_weighted_means(
            analysis_df,
            group_vars=['working'],
            time_vars=time_vars
        )

        # 2. Stratified by work status AND Trump county
        logger.info("\n[2] Computing estimates by work status × Trump county...")

        # Only include cases with county match
        analysis_df_counties = analysis_df[analysis_df['pro_trump'].notna()].copy()
        logger.info(f"  Cases with county data: {len(analysis_df_counties):,} "
                    f"({len(analysis_df_counties)/len(analysis_df)*100:.1f}%)")

        results['by_work_and_county'] = self.compute_weighted_means(
            analysis_df_counties,
            group_vars=['working', 'pro_trump'],
            time_vars=time_vars
        )

        # 3. By Trump county only (combining work statuses)
        logger.info("\n[3] Computing estimates by Trump county (all persons)...")
        results['by_county'] = self.compute_weighted_means(
            analysis_df_counties,
            group_vars=['pro_trump'],
            time_vars=time_vars
        )

        return results

    def save_results(self, results: Dict[str, pd.DataFrame]):
        """Save results to CSV files"""
        logger.info("\nSaving results...")

        for name, df in results.items():
            output_file = TABLES_DIR / f"results_{name}.csv"
            df.to_csv(output_file, index=False)
            logger.info(f"  Saved {output_file}")

    def print_results_summary(self, results: Dict[str, pd.DataFrame]):
        """Print formatted results summary"""
        print("\n" + "="*80)
        print("ANALYSIS RESULTS SUMMARY")
        print("="*80)

        # By work status
        print("\n[1] TIME USE BY WORK STATUS (AEI Replication)")
        print("-"*80)
        df = results['by_work_status']

        for _, row in df.iterrows():
            status = "WORKING" if row['working'] else "NOT WORKING"
            print(f"\n{status} (n={row['n_unweighted']:,.0f}, weighted n={row['n_weighted']:,.0f})")
            print(f"  TV + video games: {row.get('tv_games_hr_day', 0):.2f} hrs/day "
                  f"({row.get('tv_games_hr_month', 0):.0f} hrs/month)")
            print(f"  Job search: {row.get('job_search_min_day', 0):.1f} min/day")
            print(f"  Housework + errands: {row.get('housework_errands_hr_day', 0):.2f} hrs/day")
            print(f"  Caring for others: {row.get('care_others_min_day', 0):.1f} min/day")

            if row['working']:
                print(f"  Work: {row.get('work_hr_day', 0):.2f} hrs/day "
                      f"({row.get('work_hr_month', 0):.0f} hrs/month)")

        # Compare to AEI targets
        print("\n" + "-"*80)
        print("COMPARISON TO AEI TARGETS:")
        print("-"*80)

        not_working = df[~df['working']].iloc[0] if len(df[~df['working']]) > 0 else None
        working = df[df['working']].iloc[0] if len(df[df['working']]) > 0 else None

        if not_working is not None:
            print("\nNOT WORKING:")
            print(f"  TV+games: {not_working.get('tv_games_hr_day', 0):.2f} hrs/day "
                  f"(Target: {AEI_TARGETS['not_working']['tv_games_hours']:.2f})")
            print(f"  Job search: {not_working.get('job_search_min_day', 0):.1f} min/day "
                  f"(Target: {AEI_TARGETS['not_working']['job_search_minutes']:.0f})")

        if working is not None:
            print("\nWORKING:")
            print(f"  TV+games: {working.get('tv_games_hr_day', 0):.2f} hrs/day "
                  f"(Target: {AEI_TARGETS['working']['tv_games_hours']:.2f})")

        # By work status and Trump county
        print("\n" + "="*80)
        print("[2] TIME USE BY WORK STATUS × TRUMP COUNTY")
        print("="*80)

        df_county = results['by_work_and_county']

        for _, row in df_county.iterrows():
            status = "WORKING" if row['working'] else "NOT WORKING"
            county_type = row['pro_trump']

            print(f"\n{status} - {county_type}")
            print(f"  (n={row['n_unweighted']:,.0f}, weighted n={row['n_weighted']:,.0f})")
            print(f"  TV + video games: {row.get('tv_games_hr_day', 0):.2f} hrs/day "
                  f"({row.get('tv_games_hr_month', 0):.0f} hrs/month)")
            print(f"  Job search: {row.get('job_search_min_day', 0):.1f} min/day")
            print(f"  Housework + errands: {row.get('housework_errands_hr_day', 0):.2f} hrs/day")

        # Calculate differences
        print("\n" + "-"*80)
        print("DIFFERENCES BY COUNTY TYPE (NOT WORKING ONLY):")
        print("-"*80)

        not_work_trump = df_county[(~df_county['working']) &
                                    (df_county['pro_trump'].str.contains('Pro-Trump'))]
        not_work_other = df_county[(~df_county['working']) &
                                    (~df_county['pro_trump'].str.contains('Pro-Trump'))]

        if len(not_work_trump) > 0 and len(not_work_other) > 0:
            trump_row = not_work_trump.iloc[0]
            other_row = not_work_other.iloc[0]

            tv_diff = trump_row.get('tv_games_hr_day', 0) - other_row.get('tv_games_hr_day', 0)
            job_diff = trump_row.get('job_search_min_day', 0) - other_row.get('job_search_min_day', 0)

            print(f"  TV+games difference: {tv_diff:+.2f} hrs/day "
                  f"({'more' if tv_diff > 0 else 'less'} in Pro-Trump counties)")
            print(f"  Job search difference: {job_diff:+.1f} min/day "
                  f"({'more' if job_diff > 0 else 'less'} in Pro-Trump counties)")


def run_complete_analysis(use_synthetic: bool = True):
    """
    Run complete analysis pipeline

    Args:
        use_synthetic: If True, use synthetic data; if False, use real IPUMS data
    """
    analysis = MedicaidTimeUseAnalysis(use_synthetic=use_synthetic)

    # Load data
    analysis.load_data()

    # Link datasets
    analysis.link_datasets()

    # Define analytic population
    analysis.define_analytic_population()

    # Run main analysis
    results = analysis.run_main_analysis()

    # Save results
    analysis.save_results(results)

    # Print summary
    analysis.print_results_summary(results)

    logger.info("\n" + "="*80)
    logger.info("ANALYSIS COMPLETE")
    logger.info("="*80)
    logger.info(f"Results saved to: {TABLES_DIR}")

    return analysis, results


if __name__ == "__main__":
    run_complete_analysis(use_synthetic=True)
