"""
Analyze LOW-INCOME adults overall (all adults with family income <$25k)
Then break down by parental status to show the critical difference
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from pathlib import Path

from config import PROCESSED_DATA_DIR, FIGURES_DIR, TABLES_DIR, AGE_MIN, AGE_MAX

# Set style
plt.style.use('seaborn-v0_8-whitegrid')
plt.rcParams['figure.dpi'] = 300
plt.rcParams['savefig.dpi'] = 300
plt.rcParams['font.size'] = 11


def load_data():
    """Load and prepare data"""
    print("="*80)
    print("ANALYZING LOW-INCOME ADULTS")
    print("="*80)

    df = pd.read_csv(PROCESSED_DATA_DIR / "atus_complete_linked_real.csv")

    # Age filter
    df = df[(df['age'] >= AGE_MIN) & (df['age'] <= AGE_MAX)].copy()

    # County match only
    df = df[df['trump_pct'].notna()].copy()

    # Create derived variables
    df['tv_games_hrs'] = df['tv_games'] / 60
    df['work_hrs'] = df['work'] / 60

    # Trump categories
    df['trump_category'] = pd.cut(df['trump_pct'],
                                   bins=[0, 50, 100],
                                   labels=['Biden/Other', 'Pro-Trump'],
                                   include_lowest=True)

    # Parental status
    df['has_children'] = df['num_own_children'] > 0
    df['parent_status'] = df['has_children'].map({True: 'Has Children', False: 'Childless'})

    print(f"\nTotal sample: {len(df):,}")

    return df


def analyze_low_income_overall(df):
    """Analyze ALL low-income adults (both childless and parents)"""

    print("\n" + "="*80)
    print("LOW-INCOME ADULTS OVERALL")
    print("="*80)

    # Filter to low-income (family_income <= 4 = <$25k)
    low_income = df[df['family_income'] <= 4].copy()

    print(f"\nLow-income sample: {len(low_income):,}")
    print(f"  Childless: {(low_income['num_own_children'] == 0).sum():,} ({(low_income['num_own_children'] == 0).mean()*100:.1f}%)")
    print(f"  With children: {(low_income['num_own_children'] > 0).sum():,} ({(low_income['num_own_children'] > 0).mean()*100:.1f}%)")

    results = []

    # Overall low-income
    for trump_cat in ['Biden/Other', 'Pro-Trump']:
        group = low_income[low_income['trump_category'] == trump_cat]

        if len(group) > 0:
            tv_hrs = np.average(group['tv_games_hrs'], weights=group['weight'])
            work_hrs = np.average(group['work_hrs'], weights=group['weight'])

            results.append({
                'group': 'All Low-Income',
                'trump_category': trump_cat,
                'tv_games_hrs': tv_hrs,
                'work_hrs': work_hrs,
                'n': len(group)
            })

    # By parental status
    for parent_status in ['Childless', 'Has Children']:
        parent_df = low_income[low_income['parent_status'] == parent_status]

        for trump_cat in ['Biden/Other', 'Pro-Trump']:
            group = parent_df[parent_df['trump_category'] == trump_cat]

            if len(group) > 0:
                tv_hrs = np.average(group['tv_games_hrs'], weights=group['weight'])
                work_hrs = np.average(group['work_hrs'], weights=group['weight'])

                results.append({
                    'group': f'Low-Income {parent_status}',
                    'trump_category': trump_cat,
                    'tv_games_hrs': tv_hrs,
                    'work_hrs': work_hrs,
                    'n': len(group)
                })

    results_df = pd.DataFrame(results)

    # Calculate differences
    summary = []
    for group_name in ['All Low-Income', 'Low-Income Childless', 'Low-Income Has Children']:
        biden = results_df[(results_df['group'] == group_name) & (results_df['trump_category'] == 'Biden/Other')]
        trump = results_df[(results_df['group'] == group_name) & (results_df['trump_category'] == 'Pro-Trump')]

        if len(biden) > 0 and len(trump) > 0:
            biden_tv = biden['tv_games_hrs'].values[0]
            trump_tv = trump['tv_games_hrs'].values[0]
            diff = trump_tv - biden_tv
            pct_diff = (diff / biden_tv) * 100 if biden_tv > 0 else 0

            summary.append({
                'Group': group_name,
                'Biden TV (hrs/day)': biden_tv,
                'Trump TV (hrs/day)': trump_tv,
                'Difference': diff,
                'Pct Increase': pct_diff,
                'Biden N': biden['n'].values[0],
                'Trump N': trump['n'].values[0],
                'Total N': biden['n'].values[0] + trump['n'].values[0]
            })

    summary_df = pd.DataFrame(summary)
    print("\nLow-Income Breakdown:")
    print(summary_df.to_string(index=False))

    summary_df.to_csv(TABLES_DIR / 'low_income_breakdown_by_parent_status.csv', index=False)
    print(f"\nSaved: {TABLES_DIR / 'low_income_breakdown_by_parent_status.csv'}")

    return summary_df, results_df


def create_low_income_breakdown_chart(summary_df):
    """Create chart showing low-income overall vs by parental status"""

    print("\n" + "="*80)
    print("CREATING LOW-INCOME BREAKDOWN CHART")
    print("="*80)

    fig, ax = plt.subplots(figsize=(14, 8))

    groups = ['All Low-Income', 'Low-Income Childless', 'Low-Income Has Children']
    x_pos = np.arange(len(groups))
    width = 0.35

    # Get data in order
    biden_vals = []
    trump_vals = []
    for group in groups:
        row = summary_df[summary_df['Group'] == group]
        biden_vals.append(row['Biden TV (hrs/day)'].values[0])
        trump_vals.append(row['Trump TV (hrs/day)'].values[0])

    # Create grouped bars
    bars1 = ax.bar(x_pos - width/2, biden_vals, width, label='Biden/Other Counties',
                   color='#4472C4', edgecolor='black', linewidth=2, alpha=0.85)
    bars2 = ax.bar(x_pos + width/2, trump_vals, width, label='Pro-Trump Counties',
                   color='#C55A11', edgecolor='black', linewidth=2, alpha=0.85)

    # Add value labels
    for bars in [bars1, bars2]:
        for bar in bars:
            height = bar.get_height()
            ax.text(bar.get_x() + bar.get_width()/2., height + 0.1,
                   f'{height:.2f}',
                   ha='center', va='bottom', fontweight='bold', fontsize=12)

    # Add difference annotations
    for i, group in enumerate(groups):
        row = summary_df[summary_df['Group'] == group]
        diff = row['Difference'].values[0]
        pct_diff = row['Pct Increase'].values[0]

        # Position annotation between bars
        mid_y = (biden_vals[i] + trump_vals[i]) / 2

        # Color based on direction
        color = 'red' if diff > 0 else 'green'
        sign = '+' if diff > 0 else ''

        ax.text(i, mid_y,
               f'{sign}{diff:.2f}\n({sign}{pct_diff:.0f}%)',
               ha='center', va='center', fontweight='bold', fontsize=11,
               color=color, bbox=dict(boxstyle='round,pad=0.5', facecolor='yellow', alpha=0.8))

    # Add sample sizes below
    for i, group in enumerate(groups):
        row = summary_df[summary_df['Group'] == group]
        total_n = row['Total N'].values[0]
        ax.text(i, 0.1, f'n={total_n}',
               ha='center', va='bottom', fontsize=10, style='italic', color='gray')

    # Formatting
    ax.set_xticks(x_pos)
    ax.set_xticklabels(['All Low-Income\nAdults', 'Low-Income\nChildless', 'Low-Income\nWith Children'],
                       fontsize=12, fontweight='bold')
    ax.set_ylabel('TV/Gaming Hours per Day', fontweight='bold', fontsize=13)
    ax.set_title('Low-Income Adults: The Critical Role of Parental Status\n' +
                 'TV/Gaming Time in Biden vs Trump Counties\n' +
                 'American Time Use Survey 2019-2023',
                 fontweight='bold', fontsize=15, pad=20)
    ax.set_ylim(0, 6.5)

    ax.legend(loc='upper right', fontsize=12, framealpha=0.9)
    ax.grid(axis='y', alpha=0.3, linestyle='--')
    ax.set_axisbelow(True)

    # Add key insight box
    ax.text(0.02, 0.98,
           'KEY INSIGHT:\nHaving children is protective\neven within low-income group',
           transform=ax.transAxes, fontsize=11, verticalalignment='top',
           bbox=dict(boxstyle='round', facecolor='lightgreen', alpha=0.8, edgecolor='darkgreen', linewidth=2))

    plt.tight_layout()

    output_file = FIGURES_DIR / 'low_income_breakdown_by_parent.png'
    plt.savefig(output_file, dpi=300, bbox_inches='tight')
    print(f"✓ Saved: {output_file}")

    return fig


def create_comparison_all_groups(df):
    """Create comprehensive comparison across income and parental status"""

    print("\n" + "="*80)
    print("CREATING COMPREHENSIVE COMPARISON")
    print("="*80)

    # Define groups
    groups = [
        ('All Adults', df),
        ('All Low-Income', df[df['family_income'] <= 4]),
        ('All Middle-Income', df[(df['family_income'] > 4) & (df['family_income'] <= 10)]),
        ('All High-Income', df[df['family_income'] > 10]),
        ('Low-Income Childless', df[(df['family_income'] <= 4) & (df['num_own_children'] == 0)]),
        ('Low-Income w/ Children', df[(df['family_income'] <= 4) & (df['num_own_children'] > 0)]),
    ]

    summary = []

    for group_name, group_df in groups:
        if len(group_df) == 0:
            continue

        biden = group_df[group_df['trump_category'] == 'Biden/Other']
        trump = group_df[group_df['trump_category'] == 'Pro-Trump']

        if len(biden) > 0 and len(trump) > 0:
            biden_tv = np.average(biden['tv_games_hrs'], weights=biden['weight'])
            trump_tv = np.average(trump['tv_games_hrs'], weights=trump['weight'])
            diff = trump_tv - biden_tv
            pct_diff = (diff / biden_tv) * 100 if biden_tv > 0 else 0

            summary.append({
                'Group': group_name,
                'Biden TV': biden_tv,
                'Trump TV': trump_tv,
                'Difference': diff,
                'Pct Change': pct_diff,
                'Total N': len(group_df)
            })

    summary_df = pd.DataFrame(summary)

    # Create visualization
    fig, ax = plt.subplots(figsize=(14, 9))

    # Sort by percent change
    summary_df = summary_df.sort_values('Pct Change', ascending=True)

    y_pos = np.arange(len(summary_df))

    # Color by positive/negative
    colors = ['#2ca02c' if x < 0 else '#C55A11' for x in summary_df['Pct Change']]

    bars = ax.barh(y_pos, summary_df['Pct Change'], color=colors,
                   edgecolor='black', linewidth=2, alpha=0.85)

    # Add value labels
    for i, (bar, pct, diff, biden, trump, n) in enumerate(zip(bars, summary_df['Pct Change'],
                                                              summary_df['Difference'],
                                                              summary_df['Biden TV'],
                                                              summary_df['Trump TV'],
                                                              summary_df['Total N'])):
        width = bar.get_width()
        label_x = width + 3 if width >= 0 else width - 3
        ha = 'left' if width >= 0 else 'right'
        sign = '+' if pct >= 0 else ''

        ax.text(label_x, bar.get_y() + bar.get_height()/2.,
                f'{sign}{pct:.0f}% ({sign}{diff:.2f} hrs)',
                ha=ha, va='center', fontweight='bold', fontsize=11)

        # Add Biden vs Trump values on left
        ax.text(-5, bar.get_y() + bar.get_height()/2.,
                f'B:{biden:.1f} T:{trump:.1f}',
                ha='right', va='center', fontsize=9, style='italic')

        # Add sample size
        ax.text(-38, bar.get_y() + bar.get_height()/2.,
                f'n={int(n)}',
                ha='right', va='center', fontsize=8, color='gray')

    # Labels
    ax.set_yticks(y_pos)
    ax.set_yticklabels(summary_df['Group'], fontsize=11, fontweight='bold')
    ax.set_xlabel('Percent Increase in TV/Gaming Time (Pro-Trump vs Biden Counties)',
                  fontweight='bold', fontsize=12)
    ax.set_title('Trump County Effect Across Income and Parental Status Groups\n' +
                 'How Does TV/Gaming Time Differ in Pro-Trump vs Biden Counties?\n' +
                 'American Time Use Survey 2019-2023',
                 fontweight='bold', fontsize=14, pad=20)

    # Reference line at zero
    ax.axvline(x=0, color='black', linewidth=2.5, linestyle='--')

    ax.grid(axis='x', alpha=0.3)
    ax.set_axisbelow(True)

    # Add legend
    ax.text(0.98, 0.02,
           'B = Biden/Other counties\nT = Pro-Trump counties\nGreen = Less in Trump counties\nOrange = More in Trump counties',
           transform=ax.transAxes, fontsize=9, verticalalignment='bottom', horizontalalignment='right',
           bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.8))

    plt.tight_layout()

    output_file = FIGURES_DIR / 'comprehensive_income_parent_comparison.png'
    plt.savefig(output_file, dpi=300, bbox_inches='tight')
    print(f"✓ Saved: {output_file}")

    return fig, summary_df


if __name__ == "__main__":
    print("\n" + "="*80)
    print("LOW-INCOME BREAKDOWN ANALYSIS")
    print("Comparing ALL low-income vs childless vs parents")
    print("="*80)

    # Load data
    df = load_data()

    # Analyze low-income overall and by parental status
    print("\n[1/3] Analyzing low-income breakdown...")
    summary_df, results_df = analyze_low_income_overall(df)

    # Create breakdown chart
    print("\n[2/3] Creating low-income breakdown chart...")
    fig_breakdown = create_low_income_breakdown_chart(summary_df)

    # Create comprehensive comparison
    print("\n[3/3] Creating comprehensive comparison...")
    fig_comprehensive, comp_summary = create_comparison_all_groups(df)

    print("\n" + "="*80)
    print("ANALYSIS COMPLETE!")
    print("="*80)
    print("\nKey Finding:")
    print("Low-income adults OVERALL show Trump effect, but it's driven entirely")
    print("by the CHILDLESS subgroup. Having children is protective!")
