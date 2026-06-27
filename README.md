# 🏏 IPL Analytics App (2008–2024)

A fully interactive cricket analytics web application built with 
Python and Streamlit — analysing 16 seasons of IPL data across 
1,095 matches and 260,000+ ball-by-ball records.

## 🔗 Live App
[Click here to open the app](#)


## 📌 Features

### 📊 Tab 1 — Match & Team Analysis
- Interactive filters by season, team, and venue
- Team win counts, head-to-head records
- Toss impact analysis, phase-wise run rates
- Season-wise scoring evolution

### 🏆 Tab 2 — Dream Team Builder
- Select any two teams and venue
- Builds two separate optimal XIs using Composite Performance Score
- Weights career stats, venue performance, head-to-head record,
  and recent form (exponential decay)
- Fully customisable scoring weights

### 🔬 Tab 3 — Hypothesis Testing Lab
- 5 statistical tests using Chi-Square and Pearson Correlation
- Adjustable confidence levels (90%, 95%, 99%)
- Plain English interpretation of every result
- Supporting visualisation for each test

### 👤 Tab 4 — Player Analyzer
- Complete batting and bowling career profiles
- Season-wise trend + 10-match rolling form curve
- Best and worst venues and opposition breakdowns
- Phase-wise performance + dismissal analysis
- Consistency scoring using coefficient of variation

## 🛠️ Tech Stack
| Layer | Tool |

| App Framework | Streamlit |
| Data Manipulation | Pandas, NumPy |
| Visualisation | Plotly Express |
| Statistical Tests | Scipy |
| Deployment | Streamlit Community Cloud |

## 📂 Dataset
IPL Complete Dataset (2008–2024) — Kaggle (Prateek Bharadwaj)
- matches.csv — 1,095 matches, 20 columns
- deliveries.csv — 260,920 ball-by-ball records, 17 columns



## 👤 Author
**Vivek** 