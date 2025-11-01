"""
Create synthetic ATUS and CPS data for testing the analysis pipeline

NOTE: This is for demonstration only. Replace with real IPUMS data for actual analysis.
The synthetic data mimics the structure and approximate distributions of real data.
"""

import logging
import numpy as np
import pandas as pd
from pathlib import Path
from typing import Tuple

from config import RAW_DATA_DIR, PROCESSED_DATA_DIR, ANALYSIS_YEARS

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

np.random.seed(42)  # For reproducibility


def generate_synthetic_cps(n_persons: int = 50000) -> pd.DataFrame:
    """
    Generate synthetic CPS-ASEC data mimicking real structure

    Args:
        n_persons: Number of person records to generate

    Returns:
        DataFrame with CPS person-level variables
    """
    logger.info(f"Generating {n_persons:,} synthetic CPS-ASEC records...")

    # Generate base demographics
    data = {
        'YEAR': np.random.choice(ANALYSIS_YEARS, n_persons),
        'CPSID': np.arange(1, n_persons + 1),
        'CPSIDP': np.arange(1, n_persons + 1),
        'AGE': np.random.randint(19, 65, n_persons),
        'SEX': np.random.choice([1, 2], n_persons),  # 1=Male, 2=Female
        'RACE': np.random.choice([100, 200, 300, 651], n_persons, p=[0.65, 0.12, 0.18, 0.05]),
    }

    # Generate state and county FIPS
    # Use real FIPS codes for counties that will match election data
    real_counties = [
        ('01', '073'),  # Alabama - Jefferson County (Birmingham)
        ('06', '037'),  # California - Los Angeles
        ('06', '073'),  # California - San Diego
        ('12', '086'),  # Florida - Miami-Dade
        ('17', '031'),  # Illinois - Cook (Chicago)
        ('36', '047'),  # New York - Kings (Brooklyn)
        ('48', '201'),  # Texas - Harris (Houston)
        ('48', '113'),  # Texas - Dallas
        ('53', '033'),  # Washington - King (Seattle)
        ('04', '013'),  # Arizona - Maricopa (Phoenix)
        ('13', '121'),  # Georgia - Fulton (Atlanta)
        ('42', '101'),  # Pennsylvania - Philadelphia
        ('39', '049'),  # Ohio - Franklin (Columbus)
        ('26', '163'),  # Michigan - Wayne (Detroit)
        ('47', '037'),  # Tennessee - Davidson (Nashville)
    ]

    # Assign counties
    county_assignments = np.random.choice(len(real_counties), n_persons)
    data['STATEFIP'] = [int(real_counties[i][0]) for i in county_assignments]
    data['COUNTY'] = [int(real_counties[i][1]) for i in county_assignments]

    # Generate Medicaid coverage (roughly 15% of working-age adults)
    data['HIMCAID'] = np.random.choice([1, 2], n_persons, p=[0.15, 0.85])  # 1=Yes, 2=No

    # Generate children in household (childless = 0)
    data['NCHILD'] = np.random.choice([0, 1, 2, 3], n_persons, p=[0.5, 0.25, 0.15, 0.1])

    # Generate disability indicators
    # SSI receipt (roughly 5% of Medicaid recipients)
    data['INCSSI'] = np.where(data['HIMCAID'] == 1,
                               np.random.choice([0, 1], n_persons, p=[0.95, 0.05]) * np.random.randint(500, 1000, n_persons),
                               0)

    # Work-limiting disability
    data['WORKDIS'] = np.where(data['HIMCAID'] == 1,
                                np.random.choice([1, 2], n_persons, p=[0.10, 0.90]),  # 1=Yes, 2=No
                                2)

    # Employment status (1=Employed, 2=Unemployed, 3=NILF)
    # Medicaid recipients less likely to be employed
    data['EMPSTAT'] = np.where(data['HIMCAID'] == 1,
                                np.random.choice([1, 2, 3], n_persons, p=[0.40, 0.10, 0.50]),
                                np.random.choice([1, 2, 3], n_persons, p=[0.75, 0.05, 0.20]))

    df = pd.DataFrame(data)

    logger.info(f"CPS summary: {(df['HIMCAID']==1).sum():,} on Medicaid "
                f"({(df['HIMCAID']==1).mean()*100:.1f}%)")
    logger.info(f"  Childless: {((df['NCHILD']==0) & (df['HIMCAID']==1)).sum():,}")
    logger.info(f"  Working: {((df['EMPSTAT']==1) & (df['HIMCAID']==1)).sum():,}")

    return df


def generate_synthetic_atus(cps_df: pd.DataFrame, linkage_rate: float = 0.70) -> Tuple[pd.DataFrame, pd.DataFrame]:
    """
    Generate synthetic ATUS data linked to CPS

    Args:
        cps_df: CPS-ASEC DataFrame to link from
        linkage_rate: Proportion of CPS cases that link to ATUS

    Returns:
        Tuple of (ATUS person-level DataFrame, ATUS activity-level DataFrame)
    """
    # Select subset of CPS cases for ATUS (simulating linkage)
    n_atus = int(len(cps_df) * linkage_rate)
    atus_sample_idx = np.random.choice(cps_df.index, n_atus, replace=False)
    atus_sample = cps_df.loc[atus_sample_idx].copy()

    logger.info(f"Generating {n_atus:,} synthetic ATUS records ({linkage_rate*100:.0f}% linkage)...")

    # Create ATUS person-level data
    atus_person = atus_sample[['YEAR', 'CPSID', 'CPSIDP', 'AGE', 'SEX', 'STATEFIP', 'COUNTY']].copy()
    atus_person['CASEID'] = np.arange(1, len(atus_person) + 1)
    atus_person['TUFINLWGT'] = np.random.uniform(500, 5000, len(atus_person))  # Final person weight

    # Determine if person worked on diary day
    # Use EMPSTAT from CPS to inform work probability
    work_probs = atus_sample['EMPSTAT'].map({1: 0.60, 2: 0.10, 3: 0.05})
    atus_person['WORKED_TODAY'] = np.random.binomial(1, work_probs)

    # Generate activity-level data (multiple activities per person per day)
    activities = []
    activity_codes = {
        'sleep': 10101,
        'personal_care': 10199,
        'eating': 11001,
        'housework': 20101,
        'shopping': 70101,
        'care_hh': 30101,
        'care_nonhh': 30201,
        'work': 50101,
        'job_search': 50403,
        'tv': 120303,
        'games': 120307,
        'socializing': 120101,
        'sports': 130101,
        'religious': 140101,
        'volunteer': 150101,
        'travel': 180101,
    }

    for idx, row in atus_person.iterrows():
        caseid = row['CASEID']
        worked = row['WORKED_TODAY']

        # Generate realistic time allocation (24 hours = 1440 minutes)
        remaining_minutes = 1440

        # Sleep (7-9 hours)
        sleep_mins = np.random.randint(420, 540)
        activities.append({'CASEID': caseid, 'ACTIVITY': activity_codes['sleep'], 'DURATION': sleep_mins})
        remaining_minutes -= sleep_mins

        # Personal care (1-2 hours)
        personal_mins = np.random.randint(60, 120)
        activities.append({'CASEID': caseid, 'ACTIVITY': activity_codes['personal_care'], 'DURATION': personal_mins})
        remaining_minutes -= personal_mins

        # Eating (1-2 hours)
        eating_mins = np.random.randint(60, 120)
        activities.append({'CASEID': caseid, 'ACTIVITY': activity_codes['eating'], 'DURATION': eating_mins})
        remaining_minutes -= eating_mins

        # Work (if worked today)
        if worked:
            work_mins = np.random.randint(180, 600)  # 3-10 hours
            activities.append({'CASEID': caseid, 'ACTIVITY': activity_codes['work'], 'DURATION': work_mins})
            remaining_minutes -= work_mins

        # Allocate remaining time
        # Non-workers spend more time on leisure
        if not worked:
            # TV time (non-workers: 2-6 hours; workers: 1-3 hours)
            tv_mins = np.random.randint(120, 360)
            activities.append({'CASEID': caseid, 'ACTIVITY': activity_codes['tv'], 'DURATION': tv_mins})
            remaining_minutes -= tv_mins

            # Video games (0-3 hours for non-workers)
            if np.random.random() < 0.4:  # 40% play games
                game_mins = np.random.randint(0, 180)
                activities.append({'CASEID': caseid, 'ACTIVITY': activity_codes['games'], 'DURATION': game_mins})
                remaining_minutes -= game_mins

            # Job search (non-workers: 0-1 hour)
            if np.random.random() < 0.3:  # 30% search for jobs
                search_mins = np.random.randint(10, 60)
                activities.append({'CASEID': caseid, 'ACTIVITY': activity_codes['job_search'], 'DURATION': search_mins})
                remaining_minutes -= search_mins
        else:
            # Workers have less leisure time
            tv_mins = np.random.randint(60, 180)
            activities.append({'CASEID': caseid, 'ACTIVITY': activity_codes['tv'], 'DURATION': tv_mins})
            remaining_minutes -= tv_mins

        # Housework (2-4 hours)
        house_mins = np.random.randint(120, 240)
        activities.append({'CASEID': caseid, 'ACTIVITY': activity_codes['housework'], 'DURATION': house_mins})
        remaining_minutes -= house_mins

        # Shopping/errands (0-2 hours)
        if np.random.random() < 0.5:
            shop_mins = np.random.randint(30, 120)
            activities.append({'CASEID': caseid, 'ACTIVITY': activity_codes['shopping'], 'DURATION': shop_mins})
            remaining_minutes -= shop_mins

        # Care activities (0-2 hours)
        if np.random.random() < 0.3:
            care_mins = np.random.randint(30, 120)
            act_code = activity_codes['care_hh'] if np.random.random() < 0.7 else activity_codes['care_nonhh']
            activities.append({'CASEID': caseid, 'ACTIVITY': act_code, 'DURATION': care_mins})
            remaining_minutes -= care_mins

        # Fill remaining time with miscellaneous (travel, socializing, etc.)
        if remaining_minutes > 0:
            activities.append({'CASEID': caseid, 'ACTIVITY': activity_codes['travel'], 'DURATION': max(0, remaining_minutes)})

    atus_activity = pd.DataFrame(activities)

    logger.info(f"Generated {len(atus_activity):,} activity records ({len(atus_activity)/len(atus_person):.1f} per person)")

    return atus_person, atus_activity


def save_synthetic_data():
    """Generate and save all synthetic data files"""
    logger.info("="*80)
    logger.info("GENERATING SYNTHETIC DATA FOR ANALYSIS PIPELINE TESTING")
    logger.info("="*80)

    # Generate CPS data
    cps_df = generate_synthetic_cps(n_persons=50000)
    cps_file = RAW_DATA_DIR / "cps_asec_synthetic.csv"
    cps_df.to_csv(cps_file, index=False)
    logger.info(f"Saved synthetic CPS data to {cps_file}")

    # Generate ATUS data
    atus_person, atus_activity = generate_synthetic_atus(cps_df, linkage_rate=0.70)

    atus_person_file = RAW_DATA_DIR / "atus_person_synthetic.csv"
    atus_person.to_csv(atus_person_file, index=False)
    logger.info(f"Saved synthetic ATUS person data to {atus_person_file}")

    atus_activity_file = RAW_DATA_DIR / "atus_activity_synthetic.csv"
    atus_activity.to_csv(atus_activity_file, index=False)
    logger.info(f"Saved synthetic ATUS activity data to {atus_activity_file}")

    logger.info("\n" + "="*80)
    logger.info("SYNTHETIC DATA GENERATION COMPLETE")
    logger.info("="*80)
    logger.info("Replace these files with real IPUMS data for actual analysis")


if __name__ == "__main__":
    save_synthetic_data()
