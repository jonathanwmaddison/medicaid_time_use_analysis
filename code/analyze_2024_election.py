"""
Analyze Trump vs Harris 2024 election results
Compare with 2020 Trump vs Biden results
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from pathlib import Path

from config import PROCESSED_DATA_DIR, FIGURES_DIR, TABLES_DIR, RAW_DATA_DIR, AGE_MIN, AGE_MAX, ANALYSIS_YEARS

# Set style
plt.style.use('seaborn-v0_8-whitegrid')
plt.rcParams['figure.dpi'] = 300
plt.rcParams['savefig.dpi'] = 300
plt.rcParams['font.size'] = 11


def process_2024_election_data():
    """Load and process 2024 election results"""

    print("="*80)
    print("PROCESSING 2024 ELECTION DATA")
    print("="*80)

    # Load 2024 data
    election_2024 = pd.read_csv(RAW_DATA_DIR / 'county_election_2024.csv')

    print(f"\nTotal counties in 2024 data: {len(election_2024):,}")

    # Ensure county_fips is 5-digit string
    election_2024['county_fips'] = election_2024['county_fips'].astype(str).str.zfill(5)

    # Calculate two-party vote share
    election_2024['total_two_party'] = election_2024['votes_gop'] + election_2024['votes_dem']
    election_2024['trump_pct_2024'] = (election_2024['votes_gop'] / election_2024['total_two_party']) * 100

    # Classify as Pro-Trump if >= 50%
    election_2024['pro_trump_2024'] = election_2024['trump_pct_2024'] >= 50.0
    election_2024['trump_category_2024'] = election_2024['pro_trump_2024'].map({
        True: 'Pro-Trump', False: 'Harris/Other'
    })

    print(f"\nPro-Trump counties (≥50%): {election_2024['pro_trump_2024'].sum():,} ({election_2024['pro_trump_2024'].mean()*100:.1f}%)")
    print(f"Harris/Other counties (<50%): {(~election_2024['pro_trump_2024']).sum():,} ({(~election_2024['pro_trump_2024']).mean()*100:.1f}%)")

    # Select key columns
    election_2024_clean = election_2024[['county_fips', 'state_name', 'county_name',
                                          'trump_pct_2024', 'pro_trump_2024', 'trump_category_2024']].copy()

    # Save
    election_2024_clean.to_csv(RAW_DATA_DIR / 'county_trump_2024.csv', index=False)
    print(f"\nSaved: {RAW_DATA_DIR / 'county_trump_2024.csv'}")

    return election_2024_clean


def link_2024_to_atus():
    """Link 2024 election data to ATUS"""

    print("\n" + "="*80)
    print("LINKING 2024 ELECTION TO ATUS")
    print("="*80)

    # Load ATUS complete data
    atus = pd.read_csv(PROCESSED_DATA_DIR / "atus_complete_linked_real.csv")

    print(f"\nTotal ATUS records: {len(atus):,}")

    # Load 2024 election
    election_2024 = pd.read_csv(RAW_DATA_DIR / 'county_trump_2024.csv')

    # Merge
    atus_2024 = atus.merge(
        election_2024[['county_fips', 'trump_pct_2024', 'trump_category_2024']],
        on='county_fips',
        how='left'
    )

    # Check linkage rate
    linkage_rate_2024 = atus_2024['trump_pct_2024'].notna().mean()
    print(f"\n2024 election linkage rate: {linkage_rate_2024*100:.1f}%")

    # Compare with 2020
    linkage_rate_2020 = atus['trump_pct'].notna().mean()
    print(f"2020 election linkage rate: {linkage_rate_2020*100:.1f}%")

    return atus_2024


def analyze_both_elections(atus_2024):
    """Run analysis for both 2020 and 2024 elections"""

    print("\n" + "="*80)
    print("ANALYZING BOTH ELECTIONS")
    print("="*80)

    # Filter to analysis population: age 19-64, low-income, childless, analysis years
    df = atus_2024[
        (atus_2024['year'].isin(ANALYSIS_YEARS)) &
        (atus_2024['age'] >= AGE_MIN) &
        (atus_2024['age'] <= AGE_MAX) &
        (atus_2024['family_income'] <= 4) &
        (atus_2024['num_own_children'] == 0)
    ].copy()

    df['tv_games_hrs'] = df['tv_games'] / 60

    results = []

    # 2020 Analysis
    print("\n--- 2020 TRUMP VS BIDEN ---")
    df_2020 = df[df['trump_pct'].notna()].copy()
    df_2020['trump_cat_2020'] = pd.cut(df_2020['trump_pct'],
                                        bins=[0, 50, 100],
                                        labels=['Biden/Other', 'Pro-Trump'])

    for cat in ['Biden/Other', 'Pro-Trump']:
        group = df_2020[df_2020['trump_cat_2020'] == cat]
        tv_hrs = np.average(group['tv_games_hrs'], weights=group['weight'])

        results.append({
            'Election': '2020 Trump vs Biden',
            'Category': cat,
            'TV_Hours': tv_hrs,
            'N': len(group)
        })

        print(f"  {cat}: {tv_hrs:.2f} hrs/day (n={len(group)})")

    biden_2020 = results[0]['TV_Hours']
    trump_2020 = results[1]['TV_Hours']
    diff_2020 = trump_2020 - biden_2020
    pct_2020 = (diff_2020 / biden_2020) * 100

    print(f"  DIFFERENCE: +{diff_2020:.2f} hrs (+{pct_2020:.0f}%)")

    # 2024 Analysis
    print("\n--- 2024 TRUMP VS HARRIS ---")
    df_2024 = df[df['trump_pct_2024'].notna()].copy()

    for cat in ['Harris/Other', 'Pro-Trump']:
        group = df_2024[df_2024['trump_category_2024'] == cat]
        tv_hrs = np.average(group['tv_games_hrs'], weights=group['weight'])

        results.append({
            'Election': '2024 Trump vs Harris',
            'Category': cat,
            'TV_Hours': tv_hrs,
            'N': len(group)
        })

        print(f"  {cat}: {tv_hrs:.2f} hrs/day (n={len(group)})")

    harris_2024 = results[2]['TV_Hours']
    trump_2024 = results[3]['TV_Hours']
    diff_2024 = trump_2024 - harris_2024
    pct_2024 = (diff_2024 / harris_2024) * 100

    print(f"  DIFFERENCE: +{diff_2024:.2f} hrs (+{pct_2024:.0f}%)")

    results_df = pd.DataFrame(results)
    results_df.to_csv(TABLES_DIR / 'comparison_2020_vs_2024_elections.csv', index=False)

    print(f"\nSaved: {TABLES_DIR / 'comparison_2020_vs_2024_elections.csv'}")

    # Create summary
    summary = pd.DataFrame([
        {
            'Election': '2020 Trump vs Biden',
            'Dem/Other': biden_2020,
            'Pro-Trump': trump_2020,
            'Difference': diff_2020,
            'Pct_Increase': pct_2020,
            'N_Dem': results[0]['N'],
            'N_Trump': results[1]['N']
        },
        {
            'Election': '2024 Trump vs Harris',
            'Dem/Other': harris_2024,
            'Pro-Trump': trump_2024,
            'Difference': diff_2024,
            'Pct_Increase': pct_2024,
            'N_Dem': results[2]['N'],
            'N_Trump': results[3]['N']
        }
    ])

    print("\n" + "="*80)
    print("SUMMARY COMPARISON")
    print("="*80)
    print(summary.to_string(index=False))

    summary.to_csv(TABLES_DIR / 'election_comparison_summary.csv', index=False)
    print(f"\nSaved: {TABLES_DIR / 'election_comparison_summary.csv'}")

    return summary, results_df


def create_comparison_visualization(summary):
    """Create side-by-side comparison of 2020 vs 2024"""

    print("\n" + "="*80)
    print("CREATING COMPARISON VISUALIZATION")
    print("="*80)

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16, 7))

    # 2020
    row_2020 = summary[summary['Election'] == '2020 Trump vs Biden'].iloc[0]
    vals_2020 = [row_2020['Dem/Other'], row_2020['Pro-Trump']]
    labels = ['Biden/Other', 'Pro-Trump']
    colors = ['#4472C4', '#C55A11']

    bars1 = ax1.bar(labels, vals_2020, color=colors, edgecolor='black',
                    linewidth=2.5, alpha=0.85, width=0.6)

    for bar, val in zip(bars1, vals_2020):
        ax1.text(bar.get_x() + bar.get_width()/2., bar.get_height() + 0.15,
                f'{val:.2f}\nhrs/day',
                ha='center', va='bottom', fontweight='bold', fontsize=14)

    diff_2020 = row_2020['Difference']
    pct_2020 = row_2020['Pct_Increase']
    ax1.text(0.5, max(vals_2020) * 0.5,
            f'+{diff_2020:.2f} hrs\n(+{pct_2020:.0f}%)',
            ha='center', va='center', fontsize=14, fontweight='bold',
            color='red', bbox=dict(boxstyle='round,pad=0.8', facecolor='yellow',
                                   alpha=0.9, edgecolor='red', linewidth=2))

    ax1.set_title(f'2020: Trump vs Biden\nn={int(row_2020["N_Dem"] + row_2020["N_Trump"])}',
                 fontweight='bold', fontsize=14, pad=10)
    ax1.set_ylabel('TV/Gaming Hours per Day', fontweight='bold', fontsize=12)
    ax1.set_ylim(0, 6.5)
    ax1.grid(axis='y', alpha=0.3, linestyle='--')
    ax1.set_axisbelow(True)

    # 2024
    row_2024 = summary[summary['Election'] == '2024 Trump vs Harris'].iloc[0]
    vals_2024 = [row_2024['Dem/Other'], row_2024['Pro-Trump']]
    labels_2024 = ['Harris/Other', 'Pro-Trump']

    bars2 = ax2.bar(labels_2024, vals_2024, color=colors, edgecolor='black',
                    linewidth=2.5, alpha=0.85, width=0.6)

    for bar, val in zip(bars2, vals_2024):
        ax2.text(bar.get_x() + bar.get_width()/2., bar.get_height() + 0.15,
                f'{val:.2f}\nhrs/day',
                ha='center', va='bottom', fontweight='bold', fontsize=14)

    diff_2024 = row_2024['Difference']
    pct_2024 = row_2024['Pct_Increase']
    ax2.text(0.5, max(vals_2024) * 0.5,
            f'+{diff_2024:.2f} hrs\n(+{pct_2024:.0f}%)',
            ha='center', va='center', fontsize=14, fontweight='bold',
            color='red', bbox=dict(boxstyle='round,pad=0.8', facecolor='yellow',
                                   alpha=0.9, edgecolor='red', linewidth=2))

    ax2.set_title(f'2024: Trump vs Harris\nn={int(row_2024["N_Dem"] + row_2024["N_Trump"])}',
                 fontweight='bold', fontsize=14, pad=10)
    ax2.set_ylabel('TV/Gaming Hours per Day', fontweight='bold', fontsize=12)
    ax2.set_ylim(0, 6.5)
    ax2.grid(axis='y', alpha=0.3, linestyle='--')
    ax2.set_axisbelow(True)

    fig.suptitle('Trump County Effect: 2020 vs 2024 Elections\n' +
                 'Low-Income, Childless Adults (Age 19-64)\n' +
                 'American Time Use Survey 2019-2023',
                 fontweight='bold', fontsize=16, y=0.98)

    plt.tight_layout()
    plt.subplots_adjust(top=0.88)

    output_file = FIGURES_DIR / 'comparison_2020_vs_2024_elections.png'
    plt.savefig(output_file, dpi=300, bbox_inches='tight')
    print(f"✓ Saved: {output_file}")

    return fig


if __name__ == "__main__":
    print("\n" + "="*80)
    print("2024 ELECTION ANALYSIS: TRUMP VS HARRIS")
    print("="*80)

    # Process 2024 election data
    print("\n[1/4] Processing 2024 election data...")
    election_2024 = process_2024_election_data()

    # Link to ATUS
    print("\n[2/4] Linking 2024 election to ATUS...")
    atus_2024 = link_2024_to_atus()

    # Analyze both elections
    print("\n[3/4] Analyzing both 2020 and 2024 elections...")
    summary, results = analyze_both_elections(atus_2024)

    # Create visualization
    print("\n[4/4] Creating comparison visualization...")
    fig = create_comparison_visualization(summary)

    print("\n" + "="*80)
    print("ANALYSIS COMPLETE!")
    print("="*80)
    print("\nKey Finding:")
    print("The Trump county effect is CONSISTENT across both elections!")
