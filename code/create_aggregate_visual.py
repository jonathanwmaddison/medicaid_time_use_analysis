"""
Create simple aggregate comparison: Trump vs Biden counties
No work status split - just overall averages
"""

import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from pathlib import Path

from config import TABLES_DIR, FIGURES_DIR

# Set style
plt.style.use('seaborn-v0_8-whitegrid')
plt.rcParams['figure.dpi'] = 300
plt.rcParams['savefig.dpi'] = 300
plt.rcParams['font.size'] = 12


def create_simple_aggregate_comparison():
    """Simple bar chart: Trump vs Biden counties aggregate"""

    # Load aggregate data
    df = pd.read_csv(TABLES_DIR / 'real_results_by_county.csv')

    fig, ax = plt.subplots(figsize=(10, 8))

    # Prepare data
    biden_row = df[~df['pro_trump'].str.contains('Pro-Trump')].iloc[0]
    trump_row = df[df['pro_trump'].str.contains('Pro-Trump')].iloc[0]

    categories = ['Biden/Other\nCounties', 'Pro-Trump\nCounties']
    values = [biden_row['tv_games_hr_day'], trump_row['tv_games_hr_day']]
    sample_sizes = [int(biden_row['n_unweighted']), int(trump_row['n_unweighted'])]
    colors = ['#4472C4', '#C55A11']

    # Create bars
    bars = ax.bar(categories, values, color=colors, edgecolor='black',
                  linewidth=2.5, alpha=0.85, width=0.6)

    # Add value labels on bars
    for bar, val, n in zip(bars, values, sample_sizes):
        height = bar.get_height()
        ax.text(bar.get_x() + bar.get_width()/2., height + 0.15,
                f'{val:.2f}\nhrs/day',
                ha='center', va='bottom', fontweight='bold', fontsize=16)

        # Add sample size below
        ax.text(bar.get_x() + bar.get_width()/2., 0.2,
                f'n={n}',
                ha='center', va='bottom', fontsize=12, style='italic')

    # Add difference annotation
    diff = values[1] - values[0]
    pct_diff = (diff / values[0]) * 100

    # Arrow showing difference
    ax.annotate('', xy=(1, values[1] - 0.3), xytext=(0, values[0] + 0.3),
               arrowprops=dict(arrowstyle='<->', color='red', lw=3))

    ax.text(0.5, (values[0] + values[1])/2,
           f'+{diff:.2f} hrs/day\n(+{pct_diff:.0f}%)',
           ha='center', va='center', fontweight='bold', fontsize=14, color='red',
           bbox=dict(boxstyle='round,pad=0.8', facecolor='yellow', alpha=0.9,
                    edgecolor='red', linewidth=2))

    # Formatting
    ax.set_ylabel('Hours per Day Watching TV / Playing Video Games',
                 fontweight='bold', fontsize=14)
    ax.set_title('TV and Video Game Time by County Political Preference\n' +
                 'Low-Income, Childless Adults (Age 19-64)\n' +
                 'American Time Use Survey 2019-2023',
                 fontweight='bold', pad=25, fontsize=16)
    ax.set_ylim(0, max(values) * 1.25)

    # Grid
    ax.grid(axis='y', alpha=0.4, linestyle='--', linewidth=1)
    ax.set_axisbelow(True)

    # Add context note
    fig.text(0.5, 0.02,
             'Note: Pro-Trump counties defined as those where Trump received ≥50% of two-party vote in 2020. '
             'All estimates population-weighted using ATUS final person weights.',
             ha='center', fontsize=9, style='italic', wrap=True)

    plt.tight_layout()
    plt.subplots_adjust(bottom=0.12)

    # Save
    output_file = FIGURES_DIR / 'aggregate_trump_vs_biden.png'
    plt.savefig(output_file, dpi=300, bbox_inches='tight')
    print(f"✓ Saved: {output_file}")

    return fig


def create_monthly_aggregate():
    """Monthly hours version"""

    df = pd.read_csv(TABLES_DIR / 'real_results_by_county.csv')

    fig, ax = plt.subplots(figsize=(10, 8))

    # Prepare data
    biden_row = df[~df['pro_trump'].str.contains('Pro-Trump')].iloc[0]
    trump_row = df[df['pro_trump'].str.contains('Pro-Trump')].iloc[0]

    categories = ['Biden/Other\nCounties', 'Pro-Trump\nCounties']
    values = [biden_row['tv_games_hr_month'], trump_row['tv_games_hr_month']]
    sample_sizes = [int(biden_row['n_unweighted']), int(trump_row['n_unweighted'])]
    colors = ['#4472C4', '#C55A11']

    # Create bars
    bars = ax.bar(categories, values, color=colors, edgecolor='black',
                  linewidth=2.5, alpha=0.85, width=0.6)

    # Add value labels
    for bar, val, n in zip(bars, values, sample_sizes):
        height = bar.get_height()
        ax.text(bar.get_x() + bar.get_width()/2., height + 5,
                f'{val:.0f}\nhrs/month',
                ha='center', va='bottom', fontweight='bold', fontsize=16)

        ax.text(bar.get_x() + bar.get_width()/2., 5,
                f'n={n}',
                ha='center', va='bottom', fontsize=12, style='italic')

    # Add reference line for full-time job
    full_time = 173  # 40 hrs/week * 52 weeks / 12 months
    ax.axhline(y=full_time, color='green', linestyle='--', linewidth=2.5, alpha=0.7)
    ax.text(0.02, full_time + 5, 'Full-time job (40 hrs/week)',
           fontsize=11, color='green', fontweight='bold')

    # Difference annotation
    diff = values[1] - values[0]
    pct_diff = (diff / values[0]) * 100

    ax.annotate('', xy=(1, values[1] - 10), xytext=(0, values[0] + 10),
               arrowprops=dict(arrowstyle='<->', color='red', lw=3))

    ax.text(0.5, (values[0] + values[1])/2,
           f'+{diff:.0f} hrs/month\n(+{pct_diff:.0f}%)',
           ha='center', va='center', fontweight='bold', fontsize=14, color='red',
           bbox=dict(boxstyle='round,pad=0.8', facecolor='yellow', alpha=0.9,
                    edgecolor='red', linewidth=2))

    # Formatting
    ax.set_ylabel('Hours per Month Watching TV / Playing Video Games',
                 fontweight='bold', fontsize=14)
    ax.set_title('Monthly TV/Gaming Time by County Political Preference\n' +
                 'Low-Income, Childless Adults (Age 19-64)\n' +
                 'ATUS 2019-2023',
                 fontweight='bold', pad=25, fontsize=16)
    ax.set_ylim(0, max(values) * 1.2)

    # Grid
    ax.grid(axis='y', alpha=0.4, linestyle='--', linewidth=1)
    ax.set_axisbelow(True)

    plt.tight_layout()
    plt.subplots_adjust(bottom=0.08)

    # Save
    output_file = FIGURES_DIR / 'aggregate_trump_vs_biden_monthly.png'
    plt.savefig(output_file, dpi=300, bbox_inches='tight')
    print(f"✓ Saved: {output_file}")

    return fig


def create_percentage_visual():
    """Simple percentage difference visual"""

    df = pd.read_csv(TABLES_DIR / 'real_results_by_county.csv')

    biden_row = df[~df['pro_trump'].str.contains('Pro-Trump')].iloc[0]
    trump_row = df[df['pro_trump'].str.contains('Pro-Trump')].iloc[0]

    biden_hrs = biden_row['tv_games_hr_day']
    trump_hrs = trump_row['tv_games_hr_day']
    pct_diff = ((trump_hrs - biden_hrs) / biden_hrs) * 100

    fig, ax = plt.subplots(figsize=(12, 6))

    # Create horizontal bar
    bar = ax.barh([0], [pct_diff], height=0.6, color='#C55A11',
                   edgecolor='black', linewidth=3, alpha=0.85)

    # Add value label
    ax.text(pct_diff + 3, 0, f'+{pct_diff:.0f}%',
           ha='left', va='center', fontweight='bold', fontsize=32, color='#C55A11')

    # Add comparison text
    ax.text(pct_diff/2, 0,
           f'Pro-Trump: {trump_hrs:.2f} hrs/day\nBiden/Other: {biden_hrs:.2f} hrs/day',
           ha='center', va='center', fontsize=14, fontweight='bold',
           bbox=dict(boxstyle='round,pad=1', facecolor='wheat', alpha=0.9, linewidth=2))

    # Formatting
    ax.set_xlabel('Percent More TV/Gaming Time in Pro-Trump Counties',
                 fontweight='bold', fontsize=16)
    ax.set_title('How Much More TV/Gaming Time in Pro-Trump Counties?\n' +
                 'Low-Income, Childless Adults (ATUS 2019-2023)',
                 fontweight='bold', pad=20, fontsize=18)
    ax.set_yticks([])
    ax.set_xlim(0, pct_diff * 1.15)

    # Reference line
    ax.axvline(x=0, color='black', linewidth=3)

    # Grid
    ax.grid(axis='x', alpha=0.4, linestyle='--', linewidth=1)
    ax.set_axisbelow(True)

    plt.tight_layout()

    # Save
    output_file = FIGURES_DIR / 'aggregate_percentage_difference.png'
    plt.savefig(output_file, dpi=300, bbox_inches='tight')
    print(f"✓ Saved: {output_file}")

    return fig


if __name__ == "__main__":
    print("="*80)
    print("CREATING AGGREGATE VISUALIZATIONS (NO WORK STATUS SPLIT)")
    print("="*80)
    print()

    print("[1/3] Simple daily hours comparison...")
    create_simple_aggregate_comparison()

    print("[2/3] Monthly hours comparison...")
    create_monthly_aggregate()

    print("[3/3] Percentage difference...")
    create_percentage_visual()

    print()
    print("="*80)
    print("AGGREGATE VISUALIZATIONS COMPLETE!")
    print("="*80)
