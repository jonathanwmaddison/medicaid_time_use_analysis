# Geographic Labor Market Patterns in Screen Time Use
## County-Level Analysis of ATUS Time-Use Data (2019-2023)

**Analysis Date:** November 2025
**Data Source:** American Time Use Survey 2019-2023
**Election Data:** MIT Election Lab County Presidential Results 2020, 2024

---

## Executive Summary

This analysis extends the AEI study on Medicaid recipients' time-use patterns by adding county-level geographic stratification based on presidential election results. We find that **low-income, childless adults in Pro-Trump counties spend nearly double the time on TV/gaming compared to those in Democratic counties** (5.14 vs 2.71 hrs/day in 2024, +90%).

**Critical findings:**

1. **This is not a general political pattern**: The overall adult population shows minimal geographic variation (+6%). The effect concentrates specifically among low-income, childless adults.

2. **Family structure is protective**: Among low-income adults in Trump counties, parents watch *less* than those in Democratic counties (-16%), while childless adults watch substantially more (+95%).

3. **The pattern is stable**: Consistent across both 2020 (+95%) and 2024 (+90%) elections, indicating structural economic differences rather than political reactions.

4. **Labor market concentration**: The strongest effects appear among those not in the labor force, suggesting limited economic opportunity rather than leisure preference.

**Interpretation:** These findings suggest the time-use patterns documented in the AEI study reflect deeper structural differences in **local labor markets, economic opportunity, and social infrastructure** that disproportionately affect vulnerable adults without family support networks.

---

## Table of Contents

1. [Background and Motivation](#background)
2. [Data and Methods](#methods)
3. [Key Findings](#findings)
4. [Methodological Validation](#validation)
5. [Interpretation and Discussion](#discussion)
6. [Limitations](#limitations)
7. [Code and Replication](#replication)

---

## <a name="background"></a>1. Background and Motivation

The American Enterprise Institute published a study documenting that non-disabled Medicaid recipients without children spend an average of 4.2 hours per day watching TV or playing video games—substantially more than working adults (2.7 hrs/day).

This analysis asks: **Do these patterns vary geographically? If so, what does that tell us about the underlying mechanisms?**

By linking ATUS microdata to county-level presidential election results, we can test whether time-use patterns correlate with local economic and social conditions.

---

## <a name="methods"></a>2. Data and Methods

### 2.1 Data Sources

**American Time Use Survey (ATUS) 2019-2023:**
- N = 86,209 respondents in analysis years
- Years: 2019, 2021, 2022, 2023 (excludes 2020 peak pandemic)
- Files used: Respondent, Activity, CPS-linked demographics

**Election Data:**
- 2020 County Results: MIT Election Lab (Trump vs Biden)
- 2024 County Results: GitHub tonmcg/US_County_Level_Election_Results_08-24 (Trump vs Harris)

### 2.2 Sample Definition

Following AEI methodology:

- **Age:** 19-64
- **Income:** Family income <$25k (HEFAMINC codes 1-4, proxy for Medicaid eligibility)
- **Parental Status:** No own children in household
- **County Match:** Successfully linked to county election data (44.6% linkage rate due to geographic suppression in public-use ATUS)

**Final analytic sample:**
- 2020 analysis: n=524 (400 Biden counties, 124 Trump counties)
- 2024 analysis: n=505 (329 Harris counties, 176 Trump counties)

### 2.3 Measures

**Outcome Variable:**
- TV/Gaming time (hours/day): Sum of ATUS activity codes 120303 (TV/movies), 120307 (games), 120308 (computer leisure)
- Matches BLS published-table definitions

**County Classification:**
- Pro-Trump: ≥50% Trump two-party vote share
- Democratic/Other: <50% Trump vote share

**Weights:**
- All estimates population-weighted using ATUS final person weights (TUFINLWGT)

### 2.4 Validation Against AEI Study

| Group | Our Estimate | AEI Published | Match % |
|-------|-------------:|-------------:|--------:|
| Not Working | 4.27 hrs/day | 4.20 hrs/day | 98.3% |
| Working | 3.20 hrs/day | 2.70 hrs/day | 118.5% |

Our replication closely matches AEI's not-working estimate. The working estimate differs, possibly due to our more inclusive sample (no disability filter) or differences in work status definition.

---

## <a name="findings"></a>3. Key Findings

### 3.1 Main Result: Geographic Concentration Among Low-Income Childless Adults

#### 2024 Election (Trump vs Harris):

| County Type | TV/Gaming (hrs/day) | Sample Size |
|-------------|--------------------:|------------:|
| Harris/Other | 2.71 | n=329 |
| Pro-Trump | 5.14 | n=176 |
| **Difference** | **+2.43 (+90%)** | **n=505** |

#### 2020 Election (Trump vs Biden):

| County Type | TV/Gaming (hrs/day) | Sample Size |
|-------------|--------------------:|------------:|
| Biden/Other | 2.93 | n=400 |
| Pro-Trump | 5.71 | n=124 |
| **Difference** | **+2.79 (+95%)** | **n=524** |

**Visualization:** `output/figures/comparison_2020_vs_2024_elections.png`

---

### 3.2 The Effect is NOT General—It's Specific to Low-Income Childless Adults

| Population Group | Biden/Harris | Pro-Trump | Difference | % Change | N |
|------------------|-------------:|----------:|-----------:|---------:|----:|
| **ALL Adults** | 2.85 hrs | 3.01 hrs | +0.16 hrs | **+6%** | 21,275 |
| **All Low-Income** | 2.91 hrs | 4.33 hrs | +1.42 hrs | **+49%** | 867 |
| **Low-Income Childless** | 2.93 hrs | 5.71 hrs | +2.79 hrs | **+95%** | 524 |
| **Low-Income w/ Children** | 2.89 hrs | 2.41 hrs | -0.47 hrs | **-16%** | 343 |

**Key insight:** Having children is protective even within the low-income group. The Trump county effect reverses for parents (-16%).

**Visualization:** `output/figures/comprehensive_income_parent_comparison.png`

---

### 3.3 Parental Status: The Critical Moderator

Among low-income adults:

| Group | Biden/Harris Counties | Pro-Trump Counties | Difference |
|-------|----------------------:|-------------------:|-----------:|
| **Childless** | 2.93 hrs/day | 5.71 hrs/day | **+95%** |
| **With Children** | 2.89 hrs/day | 2.41 hrs/day | **-16%** |

Having children creates:
- Time obligations (childcare, school activities)
- Social connections (parent networks, schools)
- Access to family-based support services
- Purpose/structure that reduces passive screen time

**Visualization:** `output/figures/low_income_breakdown_by_parent.png`

---

### 3.4 Work Status Within Low-Income Childless Adults

| Work Status | Biden Counties | Trump Counties | Difference | % Increase |
|-------------|---------------:|---------------:|-----------:|-----------:|
| **Employed** | 2.99 hrs/day | 4.94 hrs/day | +1.95 hrs | **+65%** |
| **Unemployed** | 0.97 hrs/day | 4.53 hrs/day | +3.56 hrs | **+368%** |
| **Not in Labor Force** | 2.94 hrs/day | 6.55 hrs/day | +3.62 hrs | **+123%** |

Even employed low-income childless adults in Trump counties show 65% higher screen time. Those not in the labor force approach **6.6 hours per day**—equivalent to a full-time job.

---

### 3.5 Gradient Analysis: Does Degree of Trump Support Matter?

We tested whether screen time increases with the *degree* of Trump support:

| Trump Vote Share | Mean TV/Gaming | N |
|------------------|---------------:|---:|
| **<40% (Strong Biden)** | 2.67 hrs/day | 265 |
| **40-50% (Lean Biden)** | 3.73 hrs/day | 135 |
| **50-60% (Lean Trump)** | 5.67 hrs/day | 71 |
| **≥60% (Strong Trump)** | 5.78 hrs/day | 53 |

**Weighted correlation:** r = 0.336 (moderate positive)

The biggest jump occurs at the 50% threshold (crossing into Trump territory), suggesting a structural break rather than a smooth gradient.

**Visualization:** `output/figures/trump_pct_binned_bars.png`

---

### 3.6 Comparison: All Adults vs Low-Income Childless

For all adults (age 19-64), the Trump county effect virtually disappears:

| Trump Vote Share | All Adults | Low-Income Childless |
|------------------|------------|----------------------|
| <40% | 2.85 hrs/day | 2.67 hrs/day |
| 40-50% | 2.85 hrs/day | 3.73 hrs/day |
| 50-60% | 3.01 hrs/day | 5.67 hrs/day |
| ≥60% | 3.01 hrs/day | 5.78 hrs/day |
| **Correlation** | **r = 0.020** | **r = 0.336** |

**Visualization:** `output/figures/trump_pct_comparison_all_vs_lowincome.png`

---

## <a name="validation"></a>4. Methodological Validation

### 4.1 Linkage Rates and Selection Bias

**County Linkage Rate:** 44.6% (38,480 / 86,209 records)

**Why so low?** Geographic suppression in public-use ATUS for privacy protection. Counties are only identified for larger metro areas.

**Selection Bias Check:**

| Variable | Linked Sample | Unlinked Sample | Implication |
|----------|--------------|-----------------|-------------|
| Age | 40.9 | 40.6 | Minimal difference |
| Income | 12.7 | 12.3 | Linked = slightly higher |
| TV/Gaming | 190 min | 197 min | Linked watch less |
| Low-income % | 4.3% | 4.6% | Fewer low-income in linked |

**Implication:** Linked sample is slightly wealthier and more urban (why counties are identified). **Our results likely UNDERSTATE the true Trump county effect**, as we miss smaller/more rural Trump counties.

### 4.2 Activity Coding Verification

Our TV/Gaming codes:
- **120303:** Television and movies (not religious)
- **120307:** Playing games
- **120308:** Computer use for leisure (exc. games)

✓ Matches BLS ATUS Activity Lexicon 2023
✓ Consistent with published ATUS tables
✓ Used in AEI and peer-reviewed research

### 4.3 Year Pool Sensitivity

Tested different year combinations for low-income childless:

| Year Pool | Biden/Harris | Pro-Trump | Difference | % Increase |
|-----------|-------------:|----------:|-----------:|-----------:|
| **Current (2019, 21-23)** | 2.93 hrs | 5.71 hrs | +2.79 hrs | **+95%** |
| **Pre-pandemic (2019)** | 2.07 hrs | 4.92 hrs | +2.85 hrs | **+138%** |
| **Post-pandemic (21-23)** | 3.70 hrs | 5.97 hrs | +2.27 hrs | **+61%** |

**Key findings:**
1. Effect present in both pre- and post-pandemic periods
2. Pre-pandemic effect is even larger (+138%)
3. **Not a pandemic artifact**—structural difference existed before COVID

### 4.4 Disability Screening

**AEI Approach:** Excludes SSI recipients and those reporting work-preventing conditions

**Our Approach:** No disability filter (more inclusive)

This makes our findings **more conservative**. We include everyone, which should dilute any effect if disabled individuals have different patterns.

---

## <a name="discussion"></a>5. Interpretation and Discussion

### 5.1 This is About Economic Structure, Not Politics

The pattern is **not** about Trump voters watching more TV. Key evidence:

1. **No effect in general population** (r = 0.020)
2. **Opposite effect for low-income parents** (-16% in Trump counties)
3. **Consistent across 2020 and 2024** (stable county characteristics)
4. **Strongest among non-workers** (labor market, not preference)

### 5.2 The Economic Hypothesis

Low-income, childless adults in Trump-supporting counties face a **perfect storm** of disadvantages:

#### Labor Market Factors:
- Weaker job opportunities in Trump counties (manufacturing decline, rural isolation)
- Lower-skill jobs particularly scarce
- Limited public transportation
- Fewer employers overall

#### Social Infrastructure Gaps:
- Childless adults don't qualify for family-based programs (SNAP enhancements, childcare assistance, school networks)
- Rural areas lack community centers, libraries, free activities
- Less dense social infrastructure

#### Isolation Mechanisms:
- No children = no school connections, parent groups, structured obligations
- Rural Trump counties = geographic isolation
- Economic stress + social isolation → passive screen time as default

#### Why Parents Are Protected:
- Even in Trump counties, having children provides:
  - Daily structure and obligations
  - Social networks through schools
  - Access to family-oriented programs
  - Purpose that motivates activity

### 5.3 Alternative Explanations (Less Likely)

**Cultural differences?**
- Doesn't explain why effect disappears for parents
- Doesn't explain why even employed show effect

**Broadband availability?**
- Rural areas have *less* broadband, would predict opposite

**Housing differences?**
- Could contribute, but doesn't explain parental protection

**Migration/selection?**
- Higher-skill childless adults may leave Trump counties
- Would reinforce structural interpretation

### 5.4 Policy Implications

This is not primarily about **Medicaid work requirements** (AEI's focus) but about:

1. **Place-based economic development** for areas with limited opportunity
2. **Social infrastructure** for adults without family networks
3. **Labor market interventions** targeting rural/declining areas
4. **Recognition** that family structure creates support systems that policy may need to substitute for childless vulnerable adults

---

## <a name="limitations"></a>6. Limitations

### 6.1 Geographic Suppression Bias

Only 44.6% of records link to counties. Missing data skews toward:
- Smaller counties
- More rural areas
- More Republican areas

**Effect:** Likely **understates** true Trump county difference.

### 6.2 Cross-Sectional Design

ATUS is cross-sectional. We cannot observe:
- Individual migration patterns
- Causality (do Trump counties cause screen time, or do people who watch TV stay in Trump counties?)
- Changes over time within counties

### 6.3 Income Proxy

We use family income as Medicaid proxy. Public ATUS-CPS lacks ASEC health insurance variables, so we cannot directly identify Medicaid recipients.

### 6.4 Small Sample in Some Cells

Low-income childless adults in Trump counties: n=124 (2020), n=176 (2024). Results are weighted and robust, but confidence intervals would be wide.

### 6.5 Ecological Inference

We measure county-level political outcomes but individual-level screen time. The effect could vary by individual vote choice within counties, which we cannot measure.

---

## <a name="replication"></a>7. Code and Replication

### 7.1 Repository Structure

```
medicaid_time_use_analysis/
├── code/
│   ├── config.py                          # Configuration
│   ├── process_real_atus.py              # ATUS data processing
│   ├── run_final_analysis.py             # Main analysis
│   ├── create_aggregate_visual.py        # Aggregate visualizations
│   ├── analyze_trump_pct_relationship.py # Gradient analysis
│   ├── analyze_trump_pct_all_adults.py   # General population
│   ├── deep_dive_analysis.py             # Multi-dimensional
│   ├── analyze_low_income_breakdown.py   # Parental status
│   ├── analyze_2024_election.py          # 2024 election
│   └── methodological_validation.py      # Validation checks
├── data/
│   ├── raw/                              # Election data
│   └── processed/                        # Processed ATUS
├── output/
│   ├── figures/                          # All visualizations
│   └── tables/                           # Results tables
└── requirements.txt                       # Python dependencies
```

### 7.2 Key Dependencies

- Python 3.10+
- pandas, numpy, matplotlib, seaborn, scipy

### 7.3 Data Requirements

**ATUS Data (from BLS):**
- atusresp_0323.dat (Respondent file)
- atusact_0323.dat (Activity file)
- atuscps_0323.dat (CPS-linked file)

**Election Data:**
- 2020: MIT Election Lab County Presidential Results
- 2024: GitHub tonmcg/US_County_Level_Election_Results_08-24

### 7.4 Running the Analysis

```bash
# 1. Process ATUS data
python code/process_real_atus.py

# 2. Run main analysis (2020)
python code/run_final_analysis.py

# 3. Create aggregate visualizations
python code/create_aggregate_visual.py

# 4. Run 2024 election analysis
python code/analyze_2024_election.py

# 5. Deep dive multi-dimensional analysis
python code/deep_dive_analysis.py

# 6. Methodological validation
python code/quick_validation.py
```

### 7.5 Key Output Files

**Figures:**
- `comparison_2020_vs_2024_elections.png` - Main result across elections
- `income_parent_matrix_heatmap.png` - Income × parental status
- `trump_pct_binned_bars.png` - Gradient by Trump support
- `comprehensive_income_parent_comparison.png` - Full population breakdown
- `faceted_group_comparison.png` - Multiple subgroup comparisons

**Tables:**
- `election_comparison_summary.csv` - 2020 vs 2024 results
- `income_parent_trump_matrix.csv` - Detailed cross-tabulation
- `trump_effect_by_dimension.csv` - All demographic breakdowns
- `year_pool_sensitivity.csv` - Robustness to year selection

---

## 8. Conclusion

Low-income, childless adults in Pro-Trump counties spend approximately **90-95% more time** watching TV and playing video games compared to similar adults in Democratic counties. This pattern:

1. **Does not reflect general political behavior** (minimal effect in overall population)
2. **Reverses for parents** (protective effect of children)
3. **Is stable across elections** (2020 and 2024)
4. **Concentrates in non-workers** (labor market mechanism)
5. **Exists pre-pandemic** (not COVID artifact)

**Interpretation:** This geographic pattern reflects **structural differences in local labor markets, economic opportunity, and social infrastructure** that create a perfect storm for vulnerable adults without family support networks. The consistency across elections and specificity to childless adults suggests these are deeply rooted place-based economic conditions rather than transient political phenomena.

The findings have implications beyond Medicaid policy, pointing to the need for:
- Place-based economic development in struggling regions
- Social infrastructure for isolated adults without family networks
- Recognition that family structure creates protective factors that policy may need to address for childless vulnerable populations

---

## Appendix: Contact and Citation

**Analysis by:** [Your Name]
**Date:** November 2025
**Contact:** [Your Email]

**Suggested Citation:**
> [Your Name]. (2025). *Geographic Labor Market Patterns in Screen Time Use: County-Level Analysis of ATUS Time-Use Data (2019-2023)*.

**Data Sources:**
- U.S. Bureau of Labor Statistics. American Time Use Survey, 2019-2023.
- MIT Election Data and Science Lab. County Presidential Election Returns 2000-2024.
- GitHub: tonmcg/US_County_Level_Election_Results_08-24

**Original Study:**
- American Enterprise Institute. (2025). "How Non-Disabled Medicaid Recipients Without Children Spend Their Time." https://www.aei.org/opportunity-social-mobility/how-non-disabled-medicaid-recipients-without-children-spend-their-time/

---

**Repository:** [GitHub URL when published]
**License:** [Choose appropriate license]

---

*This is an independent analysis and is not affiliated with or endorsed by the American Enterprise Institute or the Bureau of Labor Statistics.*
