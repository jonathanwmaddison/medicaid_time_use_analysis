# Geographic Labor Market Patterns in Screen Time Use

**County-Level Analysis of ATUS Time-Use Data (2019-2023)**

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)

---

## 🔍 Key Finding

**Low-income, childless adults in Pro-Trump counties spend nearly double the time on screens compared to those in Democratic counties.**

| Election | Democratic Counties | Pro-Trump Counties | Difference |
|----------|--------------------:|-------------------:|-----------:|
| **2020: Trump vs Biden** | 2.93 hrs/day | 5.71 hrs/day | **+95%** |
| **2024: Trump vs Harris** | 2.71 hrs/day | 5.14 hrs/day | **+90%** |

*Sample: Low-income (<$25k), childless adults age 19-64, n=524 (2020), n=505 (2024)*

![2020 vs 2024 Comparison](output/figures/comparison_2020_vs_2024_elections.png)

---

## 📊 What This Means

This is **not** a story about Trump voters watching more TV. The pattern:

- ❌ **Does NOT appear in the general population** (+6% effect, essentially zero)
- ❌ **Reverses for low-income parents** (-16% in Trump counties)
- ✅ **Concentrates in childless adults** (+90-95%)
- ✅ **Consistent across both elections** (structural, not reactive)
- ✅ **Strongest among non-workers** (6.55 hrs/day in Trump counties)

**Interpretation:** This reflects **structural differences in local labor markets, economic opportunity, and social infrastructure** that create a perfect storm for vulnerable adults without family support networks.

---

## 🎯 Why This Matters

### The Economic Hypothesis

Low-income, childless adults in Trump-supporting counties face:

1. **Weaker labor markets** - Manufacturing decline, rural isolation, fewer job opportunities
2. **Social infrastructure gaps** - Childless adults don't qualify for family programs, rural areas lack community resources
3. **Isolation mechanisms** - No children = no school networks, parent groups, or structured obligations
4. **Geographic immobility** - Economic stress + social isolation → passive screen time as default

### Why Parents Are Protected

Even in Trump counties, having children provides:
- Daily structure and obligations
- Social networks through schools
- Access to family-oriented programs
- Purpose that motivates activity

![Income × Parent Status Matrix](output/figures/income_parent_matrix_heatmap.png)

---

## 📖 Full Report

See [RESEARCH_REPORT.md](RESEARCH_REPORT.md) for comprehensive analysis including:
- Detailed methodology and validation
- All findings and visualizations
- Sensitivity analyses
- Limitations and caveats
- Policy implications

---

## 🔧 Repository Structure

```
medicaid_time_use_analysis/
├── code/                    # Analysis scripts
│   ├── config.py           # Configuration
│   ├── process_real_atus.py       # Data processing
│   ├── run_final_analysis.py      # Main analysis
│   ├── analyze_2024_election.py   # 2024 election
│   ├── deep_dive_analysis.py      # Multi-dimensional
│   └── ...
├── data/
│   ├── raw/                # Election data (small files only)
│   └── processed/          # Processed data (gitignored)
├── output/
│   ├── figures/            # Visualizations
│   └── tables/             # Results tables
├── RESEARCH_REPORT.md      # Full analysis report
└── requirements.txt        # Python dependencies
```

---

## 🚀 Replication

### Prerequisites

- Python 3.10+
- ATUS microdata files (download from BLS)
- County election data (included)

### Setup

```bash
# Clone repository
git clone https://github.com/[your-username]/medicaid_time_use_analysis.git
cd medicaid_time_use_analysis

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### Data Requirements

**ATUS Data** (download from [BLS](https://www.bls.gov/tus/datafiles-0323.htm)):
- `atusresp_0323.dat` - Respondent file (place in `data/`)
- `atusact_0323.dat` - Activity file (place in `data/`)
- `atuscps_0323.dat` - CPS file (place in `atuscps-0323/`)

**Election Data** (included in repository):
- County results for 2020 and 2024 elections

### Run Analysis

```bash
# Process ATUS data
python code/process_real_atus.py

# Run main analysis
python code/run_final_analysis.py

# Create visualizations
python code/create_aggregate_visual.py

# 2024 election comparison
python code/analyze_2024_election.py

# Full multi-dimensional analysis
python code/deep_dive_analysis.py
```

---

## 📈 Key Visualizations

### Main Result: 2020 vs 2024 Elections
![Comparison](output/figures/comparison_2020_vs_2024_elections.png)

### Income × Parental Status
![Matrix](output/figures/income_parent_matrix_heatmap.png)

### All Adults vs Low-Income Childless
![All vs Low-Income](output/figures/trump_pct_comparison_all_vs_lowincome.png)

---

## 📊 Data Sources

- **American Time Use Survey (ATUS)** 2019-2023: U.S. Bureau of Labor Statistics
- **2020 County Election Results**: MIT Election Data and Science Lab
- **2024 County Election Results**: [tonmcg/US_County_Level_Election_Results_08-24](https://github.com/tonmcg/US_County_Level_Election_Results_08-24)

---

## 🔬 Methodological Validation

Our analysis:

✅ **Replicates AEI estimates** (98.3% match for not-working group)
✅ **Uses correct BLS activity codes** (120303, 120307, 120308)
✅ **Documents selection bias** (likely understates true effect)
✅ **Robust to year selection** (effect exists pre-pandemic)
✅ **More inclusive than AEI** (no disability filter)

See [RESEARCH_REPORT.md](RESEARCH_REPORT.md) Section 4 for full validation.

---

## ⚠️ Limitations

1. **Geographic suppression**: Only 44.6% of ATUS records link to counties (urban bias)
2. **Cross-sectional**: Cannot establish causality
3. **Small samples**: Some subgroups have limited N
4. **Income proxy**: Using family income as Medicaid proxy
5. **Ecological inference**: County-level politics, individual-level outcomes

See full discussion in research report.

---

## 📝 Citation

If you use this analysis, please cite:

```
[Your Name]. (2025). Geographic Labor Market Patterns in Screen Time Use:
County-Level Analysis of ATUS Time-Use Data (2019-2023).
GitHub repository: https://github.com/[your-username]/medicaid_time_use_analysis
```

**Original Study:**
American Enterprise Institute. (2025). "How Non-Disabled Medicaid Recipients Without Children Spend Their Time." https://www.aei.org/opportunity-social-mobility/how-non-disabled-medicaid-recipients-without-children-spend-their-time/

---

## 📧 Contact

Questions or feedback? Open an issue or contact [your email].

---

## 📄 License

MIT License - see [LICENSE](LICENSE) file for details.

---

## 🙏 Acknowledgments

- American Enterprise Institute for original study design
- U.S. Bureau of Labor Statistics for ATUS data
- MIT Election Lab for election data
- Contributors to open-source election data repositories

---

*This is an independent analysis and is not affiliated with or endorsed by the American Enterprise Institute or the Bureau of Labor Statistics.*
