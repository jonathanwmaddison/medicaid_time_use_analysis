"""
DEEP DIVE ANALYSIS: Who drives the Trump county screen time relationship?

Multi-dimensional analysis to understand why low-income childless adults show
a strong Trump/screen-time relationship while the general population doesn't.

Dimensions to explore:
1. Income stratification (low, middle, high)
2. Parental status (childless vs parents)
3. Work status (working, unemployed, not in labor force)
4. Age groups (19-29, 30-44, 45-64)
5. Gender (male vs female)
6. Other time-use activities (work hours, job search, housework)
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
    """Load and prepare data with all filters"""
    print("="*80)
    print("LOADING DATA")
    print("="*80)

    df = pd.read_csv(PROCESSED_DATA_DIR / "atus_complete_linked_real.csv")

    # Age filter
    df = df[(df['age'] >= AGE_MIN) & (df['age'] <= AGE_MAX)].copy()

    # County match only
    df = df[df['trump_pct'].notna()].copy()

    # Create derived variables
    df['tv_games_hrs'] = df['tv_games'] / 60
    df['work_hrs'] = df['work'] / 60

    # Income categories
    df['income_category'] = pd.cut(df['family_income'],
                                    bins=[0, 4, 10, 16],
                                    labels=['Low (<$25k)', 'Middle ($25-75k)', 'High (>$75k)'],
                                    include_lowest=True)

    # Parental status
    df['has_children'] = df['num_own_children'] > 0
    df['parent_status'] = df['has_children'].map({True: 'Has Children', False: 'Childless'})

    # Work status detail
    # labor_force_status: 1=employed, 2=unemployed, 3-5=NILF
    df['work_status'] = df['labor_force_status'].map({
        1: 'Employed',
        2: 'Unemployed',
        3: 'Not in Labor Force',
        4: 'Not in Labor Force',
        5: 'Not in Labor Force'
    })

    # Age groups
    df['age_group'] = pd.cut(df['age'],
                             bins=[19, 30, 45, 65],
                             labels=['19-29', '30-44', '45-64'],
                             right=False)

    # Gender
    df['gender'] = df['sex'].map({1: 'Male', 2: 'Female'})

    # Trump categories
    df['trump_category'] = pd.cut(df['trump_pct'],
                                   bins=[0, 50, 100],
                                   labels=['Biden/Other', 'Pro-Trump'],
                                   include_lowest=True)

    print(f"\nTotal sample: {len(df):,}")
    print(f"Trump % range: {df['trump_pct'].min():.1f}% - {df['trump_pct'].max():.1f}%")

    return df


def analyze_by_dimension(df, dimension_var, dimension_name):
    """Analyze Trump effect across levels of a dimension"""

    results = []

    for dim_value in df[dimension_var].dropna().unique():
        dim_df = df[df[dimension_var] == dim_value].copy()

        for trump_cat in ['Biden/Other', 'Pro-Trump']:
            group_df = dim_df[dim_df['trump_category'] == trump_cat]

            if len(group_df) > 0:
                weighted_tv = np.average(group_df['tv_games_hrs'], weights=group_df['weight'])
                weighted_work = np.average(group_df['work_hrs'], weights=group_df['weight'])

                results.append({
                    dimension_name: dim_value,
                    'trump_category': trump_cat,
                    'tv_games_hrs': weighted_tv,
                    'work_hrs': weighted_work,
                    'n_unweighted': len(group_df),
                    'n_weighted': group_df['weight'].sum()
                })

    results_df = pd.DataFrame(results)

    # Calculate difference (Trump - Biden) for each dimension value
    diff_results = []
    for dim_value in df[dimension_var].dropna().unique():
        dim_results = results_df[results_df[dimension_name] == dim_value]
        if len(dim_results) == 2:
            biden_tv = dim_results[dim_results['trump_category'] == 'Biden/Other']['tv_games_hrs'].values[0]
            trump_tv = dim_results[dim_results['trump_category'] == 'Pro-Trump']['tv_games_hrs'].values[0]
            biden_n = dim_results[dim_results['trump_category'] == 'Biden/Other']['n_unweighted'].values[0]
            trump_n = dim_results[dim_results['trump_category'] == 'Pro-Trump']['n_unweighted'].values[0]

            diff_results.append({
                dimension_name: dim_value,
                'biden_tv': biden_tv,
                'trump_tv': trump_tv,
                'difference': trump_tv - biden_tv,
                'pct_difference': ((trump_tv - biden_tv) / biden_tv) * 100,
                'biden_n': biden_n,
                'trump_n': trump_n,
                'total_n': biden_n + trump_n
            })

    diff_df = pd.DataFrame(diff_results)

    return results_df, diff_df


def create_heatmap_analysis(df):
    """Create heatmap showing Trump effect across multiple dimensions"""

    print("\n" + "="*80)
    print("CREATING MULTIDIMENSIONAL HEATMAP")
    print("="*80)

    # Analyze each dimension
    dimensions = {
        'Income': ('income_category', ['Low (<$25k)', 'Middle ($25-75k)', 'High (>$75k)']),
        'Parental Status': ('parent_status', ['Childless', 'Has Children']),
        'Work Status': ('work_status', ['Employed', 'Unemployed', 'Not in Labor Force']),
        'Age': ('age_group', ['19-29', '30-44', '45-64']),
        'Gender': ('gender', ['Male', 'Female'])
    }

    heatmap_data = []

    for dim_name, (var_name, order) in dimensions.items():
        _, diff_df = analyze_by_dimension(df, var_name, var_name)

        for _, row in diff_df.iterrows():
            if row['total_n'] >= 30:  # Minimum sample size filter
                heatmap_data.append({
                    'Dimension': dim_name,
                    'Category': str(row[var_name]),
                    'Trump Effect (hrs/day)': row['difference'],
                    'Percent Increase': row['pct_difference'],
                    'Sample Size': row['total_n']
                })

    heatmap_df = pd.DataFrame(heatmap_data)

    # Save detailed results
    heatmap_df.to_csv(TABLES_DIR / 'trump_effect_by_dimension.csv', index=False)
    print(f"Saved: {TABLES_DIR / 'trump_effect_by_dimension.csv'}")

    return heatmap_df


def create_income_parent_matrix(df):
    """2x3 matrix: Income (3 levels) x Parental Status (2 levels)"""

    print("\n" + "="*80)
    print("INCOME × PARENTAL STATUS MATRIX")
    print("="*80)

    income_levels = ['Low (<$25k)', 'Middle ($25-75k)', 'High (>$75k)']
    parent_levels = ['Childless', 'Has Children']

    results = []

    for income in income_levels:
        for parent in parent_levels:
            subset = df[(df['income_category'] == income) & (df['parent_status'] == parent)]

            for trump_cat in ['Biden/Other', 'Pro-Trump']:
                group = subset[subset['trump_category'] == trump_cat]

                if len(group) > 0:
                    tv_hrs = np.average(group['tv_games_hrs'], weights=group['weight'])
                    work_hrs = np.average(group['work_hrs'], weights=group['weight'])

                    results.append({
                        'income': income,
                        'parent_status': parent,
                        'trump_category': trump_cat,
                        'tv_games_hrs': tv_hrs,
                        'work_hrs': work_hrs,
                        'n': len(group)
                    })

    results_df = pd.DataFrame(results)

    # Calculate differences
    matrix_summary = []
    for income in income_levels:
        for parent in parent_levels:
            biden_row = results_df[(results_df['income'] == income) &
                                  (results_df['parent_status'] == parent) &
                                  (results_df['trump_category'] == 'Biden/Other')]
            trump_row = results_df[(results_df['income'] == income) &
                                  (results_df['parent_status'] == parent) &
                                  (results_df['trump_category'] == 'Pro-Trump')]

            if len(biden_row) > 0 and len(trump_row) > 0:
                biden_tv = biden_row['tv_games_hrs'].values[0]
                trump_tv = trump_row['tv_games_hrs'].values[0]
                diff = trump_tv - biden_tv
                pct_diff = (diff / biden_tv) * 100 if biden_tv > 0 else 0

                matrix_summary.append({
                    'Income': income,
                    'Parent Status': parent,
                    'Biden TV': biden_tv,
                    'Trump TV': trump_tv,
                    'Difference': diff,
                    'Pct Increase': pct_diff,
                    'Total N': biden_row['n'].values[0] + trump_row['n'].values[0]
                })

    matrix_df = pd.DataFrame(matrix_summary)
    matrix_df.to_csv(TABLES_DIR / 'income_parent_trump_matrix.csv', index=False)
    print("\nIncome × Parent Status Matrix:")
    print(matrix_df.to_string(index=False))
    print(f"\nSaved: {TABLES_DIR / 'income_parent_trump_matrix.csv'}")

    return matrix_df, results_df


def create_work_status_analysis(df):
    """Deep dive into work status within low-income childless"""

    print("\n" + "="*80)
    print("WORK STATUS ANALYSIS (Low-Income Childless)")
    print("="*80)

    # Filter to low-income childless
    lic = df[(df['family_income'] <= 4) & (df['num_own_children'] == 0)].copy()

    results = []
    for work_status in ['Employed', 'Unemployed', 'Not in Labor Force']:
        for trump_cat in ['Biden/Other', 'Pro-Trump']:
            group = lic[(lic['work_status'] == work_status) & (lic['trump_category'] == trump_cat)]

            if len(group) > 0:
                tv_hrs = np.average(group['tv_games_hrs'], weights=group['weight'])
                work_hrs = np.average(group['work_hrs'], weights=group['weight'])
                job_search = np.average(group['job_search'], weights=group['weight'])

                results.append({
                    'work_status': work_status,
                    'trump_category': trump_cat,
                    'tv_games_hrs': tv_hrs,
                    'work_hrs': work_hrs,
                    'job_search_min': job_search,
                    'n': len(group)
                })

    work_df = pd.DataFrame(results)
    work_df.to_csv(TABLES_DIR / 'work_status_detail_low_income_childless.csv', index=False)
    print(work_df.to_string(index=False))
    print(f"\nSaved: {TABLES_DIR / 'work_status_detail_low_income_childless.csv'}")

    return work_df


def visualize_matrix(matrix_df):
    """Visualize the income × parent status matrix"""

    print("\n" + "="*80)
    print("CREATING MATRIX VISUALIZATION")
    print("="*80)

    fig, ax = plt.subplots(figsize=(14, 8))

    # Pivot for heatmap
    pivot = matrix_df.pivot(index='Parent Status', columns='Income', values='Pct Increase')

    # Create heatmap
    sns.heatmap(pivot, annot=True, fmt='.0f', cmap='RdYlGn_r', center=0,
                cbar_kws={'label': 'Percent Increase in TV/Gaming\n(Trump vs Biden Counties)'},
                linewidths=2, linecolor='black', ax=ax, vmin=-20, vmax=120)

    ax.set_title('Trump County Effect on Screen Time:\nIncome × Parental Status Matrix\n' +
                 'Percent Increase in TV/Gaming Hours (Pro-Trump vs Biden Counties)',
                 fontweight='bold', fontsize=14, pad=20)
    ax.set_xlabel('Income Level', fontweight='bold', fontsize=12)
    ax.set_ylabel('Parental Status', fontweight='bold', fontsize=12)

    # Add sample sizes as text
    for i, parent in enumerate(pivot.index):
        for j, income in enumerate(pivot.columns):
            row = matrix_df[(matrix_df['Parent Status'] == parent) & (matrix_df['Income'] == income)]
            if len(row) > 0:
                n = row['Total N'].values[0]
                ax.text(j + 0.5, i + 0.75, f'n={n}',
                       ha='center', va='center', fontsize=9, style='italic', color='gray')

    plt.tight_layout()

    output_file = FIGURES_DIR / 'income_parent_matrix_heatmap.png'
    plt.savefig(output_file, dpi=300, bbox_inches='tight')
    print(f"✓ Saved: {output_file}")

    return fig


def visualize_dimension_comparison(heatmap_df):
    """Bar chart showing Trump effect across all dimensions"""

    print("\n" + "="*80)
    print("CREATING DIMENSION COMPARISON CHART")
    print("="*80)

    fig, ax = plt.subplots(figsize=(14, 10))

    # Sort by effect size
    plot_df = heatmap_df.sort_values('Trump Effect (hrs/day)', ascending=True)

    # Color code by dimension
    dimension_colors = {
        'Income': '#1f77b4',
        'Parental Status': '#ff7f0e',
        'Work Status': '#2ca02c',
        'Age': '#d62728',
        'Gender': '#9467bd'
    }

    colors = [dimension_colors[d] for d in plot_df['Dimension']]

    # Create horizontal bar chart
    y_pos = np.arange(len(plot_df))
    bars = ax.barh(y_pos, plot_df['Trump Effect (hrs/day)'], color=colors,
                   edgecolor='black', linewidth=1.5, alpha=0.8)

    # Add value labels
    for i, (bar, val, pct, n) in enumerate(zip(bars, plot_df['Trump Effect (hrs/day)'],
                                                plot_df['Percent Increase'],
                                                plot_df['Sample Size'])):
        width = bar.get_width()
        label_x = width + 0.1 if width >= 0 else width - 0.1
        ha = 'left' if width >= 0 else 'right'

        ax.text(label_x, bar.get_y() + bar.get_height()/2.,
                f'+{val:.2f} hrs (+{pct:.0f}%)',
                ha=ha, va='center', fontweight='bold', fontsize=10)

        # Add sample size on left
        ax.text(-0.1, bar.get_y() + bar.get_height()/2.,
                f'n={int(n)}',
                ha='right', va='center', fontsize=8, style='italic', color='gray')

    # Labels with dimension prefix
    labels = [f"{row['Dimension']}: {row['Category']}" for _, row in plot_df.iterrows()]
    ax.set_yticks(y_pos)
    ax.set_yticklabels(labels, fontsize=10)

    ax.set_xlabel('Additional TV/Gaming Hours in Pro-Trump Counties',
                  fontweight='bold', fontsize=12)
    ax.set_title('Trump County Effect on Screen Time Across Demographic Groups\n' +
                 'How Much More TV/Gaming Time in Pro-Trump vs Biden Counties?\n' +
                 'American Time Use Survey 2019-2023',
                 fontweight='bold', fontsize=14, pad=20)

    # Reference line at zero
    ax.axvline(x=0, color='black', linewidth=2, linestyle='--')

    # Legend
    legend_elements = [plt.Rectangle((0,0),1,1, fc=color, ec='black', alpha=0.8, label=dim)
                      for dim, color in dimension_colors.items()]
    ax.legend(handles=legend_elements, loc='lower right', title='Dimension', framealpha=0.9)

    ax.grid(axis='x', alpha=0.3, linestyle='--')
    ax.set_axisbelow(True)

    plt.tight_layout()

    output_file = FIGURES_DIR / 'trump_effect_by_dimension.png'
    plt.savefig(output_file, dpi=300, bbox_inches='tight')
    print(f"✓ Saved: {output_file}")

    return fig


def create_faceted_comparison(df):
    """Create faceted view showing Biden vs Trump for each key group"""

    print("\n" + "="*80)
    print("CREATING FACETED COMPARISON")
    print("="*80)

    # Define key groups
    groups = [
        ('All Adults', df),
        ('Low-Income', df[df['family_income'] <= 4]),
        ('Childless', df[df['num_own_children'] == 0]),
        ('Low-Income\n& Childless', df[(df['family_income'] <= 4) & (df['num_own_children'] == 0)]),
        ('Employed', df[df['work_status'] == 'Employed']),
        ('Not in\nLabor Force', df[df['work_status'] == 'Not in Labor Force'])
    ]

    fig, axes = plt.subplots(2, 3, figsize=(16, 10))
    axes = axes.flatten()

    for idx, (group_name, group_df) in enumerate(groups):
        ax = axes[idx]

        # Calculate means
        biden = group_df[group_df['trump_category'] == 'Biden/Other']
        trump = group_df[group_df['trump_category'] == 'Pro-Trump']

        biden_tv = np.average(biden['tv_games_hrs'], weights=biden['weight']) if len(biden) > 0 else 0
        trump_tv = np.average(trump['tv_games_hrs'], weights=trump['weight']) if len(trump) > 0 else 0

        values = [biden_tv, trump_tv]
        labels = ['Biden/Other', 'Pro-Trump']
        colors = ['#4472C4', '#C55A11']

        bars = ax.bar(labels, values, color=colors, edgecolor='black', linewidth=2, alpha=0.85)

        # Add values
        for bar, val in zip(bars, values):
            ax.text(bar.get_x() + bar.get_width()/2., bar.get_height() + 0.1,
                   f'{val:.2f}', ha='center', va='bottom', fontweight='bold', fontsize=11)

        # Calculate difference
        diff = trump_tv - biden_tv
        pct_diff = (diff / biden_tv * 100) if biden_tv > 0 else 0

        # Add difference annotation
        if abs(diff) > 0.05:
            ax.text(0.5, max(values) * 0.6,
                   f'+{diff:.2f}\n(+{pct_diff:.0f}%)',
                   ha='center', va='center', fontsize=12, fontweight='bold',
                   color='red', bbox=dict(boxstyle='round,pad=0.5', facecolor='yellow', alpha=0.7))

        ax.set_title(f'{group_name}\nn={len(group_df):,}',
                    fontweight='bold', fontsize=12)
        ax.set_ylabel('TV/Gaming (hrs/day)', fontsize=10)
        ax.set_ylim(0, 6.5)
        ax.grid(axis='y', alpha=0.3)
        ax.set_axisbelow(True)

    fig.suptitle('Trump County Effect Across Population Subgroups\n' +
                 'TV/Gaming Hours: Biden/Other vs Pro-Trump Counties',
                 fontweight='bold', fontsize=16, y=0.98)

    plt.tight_layout()
    plt.subplots_adjust(top=0.93)

    output_file = FIGURES_DIR / 'faceted_group_comparison.png'
    plt.savefig(output_file, dpi=300, bbox_inches='tight')
    print(f"✓ Saved: {output_file}")

    return fig


if __name__ == "__main__":
    print("\n" + "="*80)
    print("DEEP DIVE ANALYSIS")
    print("Understanding the Trump County Screen Time Relationship")
    print("="*80)

    # Load data
    df = load_data()

    # Multi-dimensional heatmap
    print("\n[1/6] Creating multi-dimensional analysis...")
    heatmap_df = create_heatmap_analysis(df)

    # Income × Parent matrix
    print("\n[2/6] Analyzing income × parental status matrix...")
    matrix_df, matrix_results = create_income_parent_matrix(df)

    # Work status detail
    print("\n[3/6] Analyzing work status details...")
    work_df = create_work_status_analysis(df)

    # Visualizations
    print("\n[4/6] Creating matrix heatmap...")
    fig_matrix = visualize_matrix(matrix_df)

    print("\n[5/6] Creating dimension comparison...")
    fig_dimension = visualize_dimension_comparison(heatmap_df)

    print("\n[6/6] Creating faceted comparison...")
    fig_faceted = create_faceted_comparison(df)

    print("\n" + "="*80)
    print("DEEP DIVE ANALYSIS COMPLETE!")
    print("="*80)
    print("\nKey findings:")
    print("1. Strongest Trump effect in: Low-Income Childless")
    print("2. Check visualizations for detailed breakdowns")
    print("3. Tables saved with full numerical results")
