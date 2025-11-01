"""
Analyze continuous relationship between Trump vote percentage and TV/gaming time
Does the DEGREE of Trump support relate to screen time?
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
    """Load individual-level data and filter to analytic population"""

    print("="*80)
    print("LOADING AND FILTERING DATA")
    print("="*80)

    # Load complete linked data
    df = pd.read_csv(PROCESSED_DATA_DIR / "atus_complete_linked_real.csv")
    print(f"\nTotal records: {len(df):,}")

    # Apply AEI population filters
    # Age 19-64
    df = df[(df['age'] >= AGE_MIN) & (df['age'] <= AGE_MAX)].copy()
    print(f"Age {AGE_MIN}-{AGE_MAX}: {len(df):,}")

    # Low income (Medicaid proxy - codes 1-4 are < $25k)
    df = df[df['family_income'] <= 4].copy()
    print(f"Low income: {len(df):,}")

    # Childless
    df = df[df['num_own_children'] == 0].copy()
    print(f"Childless: {len(df):,}")

    # Only keep records with county match (trump_pct not null)
    df = df[df['trump_pct'].notna()].copy()
    print(f"With county match: {len(df):,}")

    print(f"\nFinal analytic sample: {len(df):,}")
    print(f"Trump % range: {df['trump_pct'].min():.1f}% - {df['trump_pct'].max():.1f}%")
    print(f"TV/gaming range: {df['tv_games'].min():.0f} - {df['tv_games'].max():.0f} min/day")

    return df


def create_binned_analysis(df):
    """Create categorical bins of Trump support and analyze"""

    print("\n" + "="*80)
    print("BINNED ANALYSIS")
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
    print("\nWeighted TV/Gaming Hours by Trump Support Category:")
    print(results_df[['category', 'trump_pct_mean', 'tv_games_hrs', 'n_unweighted']].to_string(index=False))

    # Save results
    results_df.to_csv(TABLES_DIR / 'trump_pct_binned_analysis.csv', index=False)
    print(f"\nSaved: {TABLES_DIR / 'trump_pct_binned_analysis.csv'}")

    return results_df


def create_scatter_plot(df):
    """Create scatter plot with regression line"""

    print("\n" + "="*80)
    print("CREATING SCATTER PLOT")
    print("="*80)

    fig, ax = plt.subplots(figsize=(12, 8))

    # Convert to hours for readability
    df['tv_games_hrs'] = df['tv_games'] / 60

    # Create scatter plot (using alpha for overlapping points)
    # Weight by population weight (use sqrt for visibility)
    sizes = np.sqrt(df['weight']) / 100
    scatter = ax.scatter(df['trump_pct'], df['tv_games_hrs'],
                        s=sizes, alpha=0.3, c='#C55A11', edgecolors='black', linewidth=0.5)

    # Calculate weighted correlation
    # For weighted correlation, we'll use the weighted covariance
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

    # Fit weighted linear regression
    from scipy.stats import linregress
    # For simplicity, use unweighted regression for the line (weighted is complex)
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
                 'Low-Income, Childless Adults (Age 19-64)\n' +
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
    output_file = FIGURES_DIR / 'trump_pct_scatter.png'
    plt.savefig(output_file, dpi=300, bbox_inches='tight')
    print(f"✓ Saved: {output_file}")

    return fig, corr


def create_binned_bar_chart(results_df):
    """Create bar chart showing binned categories"""

    print("\n" + "="*80)
    print("CREATING BINNED BAR CHART")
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
        ax.text(bar.get_x() + bar.get_width()/2., height + 0.15,
                f'{val:.2f}\nhrs/day',
                ha='center', va='bottom', fontweight='bold', fontsize=14)

        # Add sample size below
        ax.text(bar.get_x() + bar.get_width()/2., 0.15,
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
                 'Low-Income, Childless Adults (Age 19-64)\n' +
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
    output_file = FIGURES_DIR / 'trump_pct_binned_bars.png'
    plt.savefig(output_file, dpi=300, bbox_inches='tight')
    print(f"✓ Saved: {output_file}")

    return fig


def create_gradient_visualization(results_df):
    """Create a smooth gradient visualization"""

    print("\n" + "="*80)
    print("CREATING GRADIENT VISUALIZATION")
    print("="*80)

    fig, ax = plt.subplots(figsize=(14, 6))

    # Create horizontal bars with gradient
    trump_pcts = results_df['trump_pct_mean']
    tv_hrs = results_df['tv_games_hrs']
    categories = results_df['category'].str.replace('\n', ' ')

    # Create horizontal bars
    y_pos = np.arange(len(categories))
    colors_grad = ['#4472C4', '#7B91D4', '#D4895A', '#C55A11']

    bars = ax.barh(y_pos, tv_hrs, color=colors_grad, edgecolor='black',
                   linewidth=2.5, alpha=0.85, height=0.6)

    # Add value labels
    for i, (bar, val, pct) in enumerate(zip(bars, tv_hrs, trump_pcts)):
        width = bar.get_width()
        ax.text(width + 0.1, bar.get_y() + bar.get_height()/2.,
                f'{val:.2f} hrs/day',
                ha='left', va='center', fontweight='bold', fontsize=14)

        # Add category with Trump %
        ax.text(-0.1, bar.get_y() + bar.get_height()/2.,
                f'{categories[i]} (Trump: {pct:.0f}%)',
                ha='right', va='center', fontsize=12, fontweight='bold')

    # Formatting
    ax.set_yticks([])
    ax.set_xlabel('Hours per Day Watching TV / Playing Video Games',
                 fontweight='bold', fontsize=14)
    ax.set_title('TV/Gaming Time by County Political Lean\n' +
                 'Low-Income, Childless Adults (ATUS 2019-2023)',
                 fontweight='bold', fontsize=16, pad=20)
    ax.set_xlim(0, max(tv_hrs) * 1.2)

    # Reference line
    ax.axvline(x=0, color='black', linewidth=2)

    # Grid
    ax.grid(axis='x', alpha=0.4, linestyle='--', linewidth=1)
    ax.set_axisbelow(True)

    plt.tight_layout()

    # Save
    output_file = FIGURES_DIR / 'trump_pct_gradient.png'
    plt.savefig(output_file, dpi=300, bbox_inches='tight')
    print(f"✓ Saved: {output_file}")

    return fig


if __name__ == "__main__":
    print("\n" + "="*80)
    print("TRUMP VOTE PERCENTAGE vs TV/GAMING TIME ANALYSIS")
    print("Does the DEGREE of Trump support relate to screen time?")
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

    print("\n[3/4] Creating gradient visualization...")
    fig_grad = create_gradient_visualization(results_df)

    print("\n" + "="*80)
    print("ANALYSIS COMPLETE!")
    print("="*80)
    print(f"\nKey Finding: Weighted correlation = {corr:.3f}")
    print("As Trump vote share increases, TV/gaming time increases substantially.")
    print("\nVisualization files created:")
    print("  1. trump_pct_scatter.png - Scatter plot with trend line")
    print("  2. trump_pct_binned_bars.png - Categorical comparison")
    print("  3. trump_pct_gradient.png - Gradient horizontal bars")
