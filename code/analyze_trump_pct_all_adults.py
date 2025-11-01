"""
Analyze continuous relationship between Trump vote percentage and TV/gaming time
ALL ADULTS (Age 19-64) - No income or childless filters
Does the DEGREE of Trump support relate to screen time in the general population?
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from pathlib import Path
from scipy import stats

from config import PROCESSED_DATA_DIR, FIGURES_DIR, TABLES_DIR, AGE_MIN, AGE_MAX

# Set style
plt.style.use('seaborn-v0_8-whitegrid')
plt.rcParams['figure.dpi'] = 300
plt.rcParams['savefig.dpi'] = 300
plt.rcParams['font.size'] = 12


def load_and_filter_data():
    """Load individual-level data and filter to ALL adults 19-64"""

    print("="*80)
    print("LOADING AND FILTERING DATA - ALL ADULTS")
    print("="*80)

    # Load complete linked data
    df = pd.read_csv(PROCESSED_DATA_DIR / "atus_complete_linked_real.csv")
    print(f"\nTotal records: {len(df):,}")

    # Apply ONLY age filter (no income, no childless filter)
    df = df[(df['age'] >= AGE_MIN) & (df['age'] <= AGE_MAX)].copy()
    print(f"Age {AGE_MIN}-{AGE_MAX}: {len(df):,}")

    # Only keep records with county match (trump_pct not null)
    df = df[df['trump_pct'].notna()].copy()
    print(f"With county match: {len(df):,}")

    print(f"\nFinal analytic sample: {len(df):,}")
    print(f"Trump % range: {df['trump_pct'].min():.1f}% - {df['trump_pct'].max():.1f}%")
    print(f"TV/gaming range: {df['tv_games'].min():.0f} - {df['tv_games'].max():.0f} min/day")

    # Show demographic composition
    print(f"\nDemographic composition:")
    print(f"  Mean income category: {df['family_income'].mean():.1f}")
    print(f"  With children: {(df['num_own_children'] > 0).sum():,} ({(df['num_own_children'] > 0).mean()*100:.1f}%)")
    print(f"  Childless: {(df['num_own_children'] == 0).sum():,} ({(df['num_own_children'] == 0).mean()*100:.1f}%)")

    return df


def create_binned_analysis(df):
    """Create categorical bins of Trump support and analyze"""

    print("\n" + "="*80)
    print("BINNED ANALYSIS - ALL ADULTS")
    print("="*80)

    # Create bins
    bins = [0, 40, 50, 60, 100]
    labels = ['Strong Biden\n(<40%)', 'Lean Biden\n(40-50%)',
              'Lean Trump\n(50-60%)', 'Strong Trump\n(≥60%)']

    df['trump_category'] = pd.cut(df['trump_pct'], bins=bins, labels=labels, include_lowest=True)

    # Compute weighted means by category
    results = []
    for cat in labels:
        cat_df = df[df['trump_category'] == cat].copy()
        if len(cat_df) > 0:
            weighted_mean = np.average(cat_df['tv_games'], weights=cat_df['weight'])
            results.append({
                'category': cat,
                'trump_pct_min': cat_df['trump_pct'].min(),
                'trump_pct_max': cat_df['trump_pct'].max(),
                'trump_pct_mean': np.average(cat_df['trump_pct'], weights=cat_df['weight']),
                'tv_games_min': weighted_mean,
                'tv_games_hrs': weighted_mean / 60,
                'n_unweighted': len(cat_df),
                'n_weighted': cat_df['weight'].sum()
            })

    results_df = pd.DataFrame(results)
    print("\nWeighted TV/Gaming Hours by Trump Support Category (ALL ADULTS):")
    print(results_df[['category', 'trump_pct_mean', 'tv_games_hrs', 'n_unweighted']].to_string(index=False))

    # Save results
    results_df.to_csv(TABLES_DIR / 'trump_pct_binned_analysis_all_adults.csv', index=False)
    print(f"\nSaved: {TABLES_DIR / 'trump_pct_binned_analysis_all_adults.csv'}")

    return results_df


def create_scatter_plot(df):
    """Create scatter plot with regression line"""

    print("\n" + "="*80)
    print("CREATING SCATTER PLOT - ALL ADULTS")
    print("="*80)

    fig, ax = plt.subplots(figsize=(12, 8))

    # Convert to hours for readability
    df['tv_games_hrs'] = df['tv_games'] / 60

    # Create scatter plot (using alpha for overlapping points)
    sizes = np.sqrt(df['weight']) / 100
    scatter = ax.scatter(df['trump_pct'], df['tv_games_hrs'],
                        s=sizes, alpha=0.3, c='#C55A11', edgecolors='black', linewidth=0.5)

    # Calculate weighted correlation
    weights = df['weight']
    x = df['trump_pct']
    y = df['tv_games_hrs']

    # Weighted means
    x_mean = np.average(x, weights=weights)
    y_mean = np.average(y, weights=weights)

    # Weighted correlation
    cov_xy = np.average((x - x_mean) * (y - y_mean), weights=weights)
    var_x = np.average((x - x_mean)**2, weights=weights)
    var_y = np.average((y - y_mean)**2, weights=weights)
    corr = cov_xy / np.sqrt(var_x * var_y)

    # Fit regression for trend line
    from scipy.stats import linregress
    slope, intercept, r_value, p_value, std_err = linregress(df['trump_pct'], df['tv_games_hrs'])

    # Plot regression line
    x_line = np.array([df['trump_pct'].min(), df['trump_pct'].max()])
    y_line = slope * x_line + intercept
    ax.plot(x_line, y_line, 'r-', linewidth=3, label=f'Trend line (r={corr:.3f})')

    # Add bin averages as large points
    bins = [0, 40, 50, 60, 100]
    bin_labels = ['<40%', '40-50%', '50-60%', '≥60%']
    bin_colors = ['#4472C4', '#4472C4', '#C55A11', '#C55A11']

    for i, (low, high) in enumerate(zip(bins[:-1], bins[1:])):
        bin_df = df[(df['trump_pct'] >= low) & (df['trump_pct'] < high)]
        if len(bin_df) > 0:
            bin_trump = np.average(bin_df['trump_pct'], weights=bin_df['weight'])
            bin_tv = np.average(bin_df['tv_games_hrs'], weights=bin_df['weight'])
            ax.scatter([bin_trump], [bin_tv], s=800, c=bin_colors[i],
                      edgecolors='black', linewidth=3, zorder=5, marker='D',
                      label=f'{bin_labels[i]}: {bin_tv:.1f} hrs/day')

    # Formatting
    ax.set_xlabel('Trump Two-Party Vote Share (%)', fontweight='bold', fontsize=14)
    ax.set_ylabel('TV/Gaming Hours per Day', fontweight='bold', fontsize=14)
    ax.set_title('Relationship Between County Trump Support and TV/Gaming Time\n' +
                 'ALL Adults (Age 19-64)\n' +
                 'American Time Use Survey 2019-2023',
                 fontweight='bold', fontsize=16, pad=20)

    # Add correlation info
    ax.text(0.05, 0.95,
           f'Weighted correlation: r = {corr:.3f}\n' +
           f'Sample size: n = {len(df):,}',
           transform=ax.transAxes, fontsize=12, verticalalignment='top',
           bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.8))

    ax.legend(loc='upper left', fontsize=11, framealpha=0.9, bbox_to_anchor=(0.05, 0.85))
    ax.grid(True, alpha=0.3)
    ax.set_xlim(df['trump_pct'].min() - 2, df['trump_pct'].max() + 2)
    ax.set_ylim(0, df['tv_games_hrs'].max() * 1.1)

    plt.tight_layout()

    # Save
    output_file = FIGURES_DIR / 'trump_pct_scatter_all_adults.png'
    plt.savefig(output_file, dpi=300, bbox_inches='tight')
    print(f"✓ Saved: {output_file}")

    return fig, corr


def create_binned_bar_chart(results_df):
    """Create bar chart showing binned categories"""

    print("\n" + "="*80)
    print("CREATING BINNED BAR CHART - ALL ADULTS")
    print("="*80)

    fig, ax = plt.subplots(figsize=(12, 8))

    # Extract clean labels without newlines for x-axis
    categories = results_df['category'].str.replace('\n', ' ')
    values = results_df['tv_games_hrs']
    sample_sizes = results_df['n_unweighted'].astype(int)

    # Color by Biden vs Trump
    colors = ['#4472C4', '#4472C4', '#C55A11', '#C55A11']

    # Create bars
    bars = ax.bar(range(len(categories)), values, color=colors,
                  edgecolor='black', linewidth=2.5, alpha=0.85, width=0.7)

    # Add value labels on bars
    for i, (bar, val, n) in enumerate(zip(bars, values, sample_sizes)):
        height = bar.get_height()
        ax.text(bar.get_x() + bar.get_width()/2., height + 0.05,
                f'{val:.2f}\nhrs/day',
                ha='center', va='bottom', fontweight='bold', fontsize=14)

        # Add sample size below
        ax.text(bar.get_x() + bar.get_width()/2., 0.05,
                f'n={n}',
                ha='center', va='bottom', fontsize=11, style='italic')

    # Add percentage increase annotations
    for i in range(len(values) - 1):
        pct_change = ((values[i+1] - values[i]) / values[i]) * 100
        mid_x = i + 0.5
        mid_y = (values[i] + values[i+1]) / 2
        ax.text(mid_x, mid_y, f'+{pct_change:.0f}%',
               ha='center', va='center', fontsize=11, color='red', fontweight='bold',
               bbox=dict(boxstyle='round,pad=0.5', facecolor='yellow', alpha=0.7))

    # Formatting
    ax.set_xticks(range(len(categories)))
    ax.set_xticklabels(categories, fontsize=12, fontweight='bold')
    ax.set_ylabel('Hours per Day Watching TV / Playing Video Games',
                 fontweight='bold', fontsize=14)
    ax.set_title('TV/Gaming Time Increases with Trump Support\n' +
                 'ALL Adults (Age 19-64) - General Population\n' +
                 'ATUS 2019-2023',
                 fontweight='bold', fontsize=16, pad=20)
    ax.set_ylim(0, max(values) * 1.3)

    # Grid
    ax.grid(axis='y', alpha=0.4, linestyle='--', linewidth=1)
    ax.set_axisbelow(True)

    # Add note
    fig.text(0.5, 0.02,
             'Note: Categories based on Trump two-party vote share in 2020 county election. '\
             'All estimates population-weighted using ATUS final person weights.',
             ha='center', fontsize=9, style='italic', wrap=True)

    plt.tight_layout()
    plt.subplots_adjust(bottom=0.10)

    # Save
    output_file = FIGURES_DIR / 'trump_pct_binned_bars_all_adults.png'
    plt.savefig(output_file, dpi=300, bbox_inches='tight')
    print(f"✓ Saved: {output_file}")

    return fig


def create_comparison_chart(results_df, results_low_income_df):
    """Create side-by-side comparison: All adults vs Low-income childless"""

    print("\n" + "="*80)
    print("CREATING COMPARISON CHART")
    print("="*80)

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16, 7))

    categories = ['Strong\nBiden\n(<40%)', 'Lean\nBiden\n(40-50%)',
                  'Lean\nTrump\n(50-60%)', 'Strong\nTrump\n(≥60%)']
    colors = ['#4472C4', '#4472C4', '#C55A11', '#C55A11']

    x_pos = np.arange(len(categories))
    width = 0.7

    # Panel 1: All Adults
    vals1 = results_df['tv_games_hrs'].values
    bars1 = ax1.bar(x_pos, vals1, width, color=colors, edgecolor='black',
                    linewidth=2.5, alpha=0.85)

    for bar, val in zip(bars1, vals1):
        height = bar.get_height()
        ax1.text(bar.get_x() + bar.get_width()/2., height + 0.05,
                f'{val:.2f}',
                ha='center', va='bottom', fontweight='bold', fontsize=12)

    ax1.set_xticks(x_pos)
    ax1.set_xticklabels(categories, fontsize=11)
    ax1.set_ylabel('Hours per Day (TV/Gaming)', fontweight='bold', fontsize=12)
    ax1.set_title('ALL Adults (Age 19-64)\n' +
                  f'n={results_df["n_unweighted"].sum():,}',
                  fontweight='bold', fontsize=14, pad=10)
    ax1.set_ylim(0, 6.5)
    ax1.grid(axis='y', alpha=0.3, linestyle='--')
    ax1.set_axisbelow(True)

    # Panel 2: Low-Income Childless
    vals2 = results_low_income_df['tv_games_hrs'].values
    bars2 = ax2.bar(x_pos, vals2, width, color=colors, edgecolor='black',
                    linewidth=2.5, alpha=0.85)

    for bar, val in zip(bars2, vals2):
        height = bar.get_height()
        ax2.text(bar.get_x() + bar.get_width()/2., height + 0.05,
                f'{val:.2f}',
                ha='center', va='bottom', fontweight='bold', fontsize=12)

    ax2.set_xticks(x_pos)
    ax2.set_xticklabels(categories, fontsize=11)
    ax2.set_ylabel('Hours per Day (TV/Gaming)', fontweight='bold', fontsize=12)
    ax2.set_title('Low-Income, Childless Adults\n' +
                  f'n={results_low_income_df["n_unweighted"].sum():,}',
                  fontweight='bold', fontsize=14, pad=10)
    ax2.set_ylim(0, 6.5)
    ax2.grid(axis='y', alpha=0.3, linestyle='--')
    ax2.set_axisbelow(True)

    # Main title
    fig.suptitle('TV/Gaming Time by County Trump Support: Comparison Across Populations\n' +
                 'American Time Use Survey 2019-2023',
                 fontweight='bold', fontsize=16, y=0.98)

    plt.tight_layout()
    plt.subplots_adjust(top=0.88)

    # Save
    output_file = FIGURES_DIR / 'trump_pct_comparison_all_vs_lowincome.png'
    plt.savefig(output_file, dpi=300, bbox_inches='tight')
    print(f"✓ Saved: {output_file}")

    return fig


if __name__ == "__main__":
    print("\n" + "="*80)
    print("TRUMP VOTE PERCENTAGE vs TV/GAMING TIME ANALYSIS")
    print("ALL ADULTS (Age 19-64) - No demographic filters")
    print("="*80)

    # Load data
    df = load_and_filter_data()

    # Binned analysis
    results_df = create_binned_analysis(df)

    # Create visualizations
    print("\n[1/4] Creating scatter plot...")
    fig_scatter, corr = create_scatter_plot(df)

    print("\n[2/4] Creating binned bar chart...")
    fig_bars = create_binned_bar_chart(results_df)

    # Load low-income results for comparison
    print("\n[3/4] Loading low-income childless results for comparison...")
    results_low_income = pd.read_csv(TABLES_DIR / 'trump_pct_binned_analysis.csv')

    print("\n[4/4] Creating comparison chart...")
    fig_comparison = create_comparison_chart(results_df, results_low_income)

    print("\n" + "="*80)
    print("ANALYSIS COMPLETE!")
    print("="*80)
    print(f"\nKey Finding: Weighted correlation = {corr:.3f}")
    print("As Trump vote share increases, TV/gaming time increases in the general population.")
    print("\nVisualization files created:")
    print("  1. trump_pct_scatter_all_adults.png")
    print("  2. trump_pct_binned_bars_all_adults.png")
    print("  3. trump_pct_comparison_all_vs_lowincome.png")
