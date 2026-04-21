# Kalshi Trade Analytics

Data analysis of 1,634 automated event contract trades executed by a live spread scalping bot on [Kalshi](https://kalshi.com), spanning NBA, NHL, MLB, NCAA basketball, soccer, and tennis markets from March–April 2026.

The bot scanned hundreds of live in-game markets for moments when bid-ask spreads widened beyond their norm — typically during volatile game events when emotional bettors panic — entered on the favorable side, and exited when the spread compressed back. For context on the bot's engineering, see the [case study](https://github.com/Zyori/kalshi-bot-case-study).

**Start here:** [Executive Summary](notebooks/00_executive_summary.ipynb) — the key findings in one notebook.

## Notebooks

| # | Notebook | Focus | Key Libraries |
|---|---|---|---|
| 0 | [**Executive Summary**](notebooks/00_executive_summary.ipynb) | Key findings, charts, and conclusions | all |
| 1 | [Data Loading & Validation](notebooks/01_data_loading.ipynb) | Schema validation, data cleaning, feature engineering | pandas, Pydantic |
| 2 | [Exploratory Analysis](notebooks/02_exploratory_analysis.ipynb) | Win rates, PnL distributions, hold time patterns, equity curves | pandas, matplotlib, seaborn |
| 3 | [Statistical Testing](notebooks/03_statistical_testing.ipynb) | Hypothesis testing, confidence intervals, streak analysis | scipy, numpy |
| 4 | [Predictive Modeling](notebooks/04_predictive_modeling.ipynb) | Feature engineering, classification, feature importance | scikit-learn |

## Dataset

The raw data lives in `data/sessions/` as JSON files — one per trading session. Each session contains:

- **Trades**: entry/exit prices, PnL, hold times, sport, market type, contract counts
- **Abandoned positions**: trades the bot couldn't exit before shutdown
- **Session metadata**: timestamps, balance snapshots, data quality flags

The dataset has two schema versions (early sessions have 9 trade fields, later sessions have 21) and real-world data quality issues — handled in Notebook 1.

**Quick stats**: 167 sessions, 1,634 trades, 149 abandoned positions, 6 sports, 82% win rate, -$55.97 net PnL.

## Project Structure

```
kalshi-trade-analytics/
├── notebooks/          # Analysis notebooks (run in order)
├── src/
│   ├── models.py       # Pydantic schemas for trades, sessions, positions
│   ├── loader.py       # Data loading and validation pipeline
│   └── export.py       # Raw data export from bot repo
├── data/
│   ├── sessions/       # Raw session JSON files
│   ├── trades.csv      # Flattened trade data
│   ├── abandoned.csv   # Abandoned position data
│   └── sessions.csv    # Session-level summaries
└── tests/
```

## Setup

Requires Python 3.12+ and [uv](https://docs.astral.sh/uv/).

```bash
uv sync                  # Install dependencies
uv run jupyter lab       # Launch notebooks
```

## Tech Stack

- **pandas** — data manipulation and analysis
- **Pydantic** — schema validation and data modeling
- **NumPy** — numerical computing
- **matplotlib + seaborn** — visualization
- **scikit-learn** — predictive modeling
- **SciPy** — statistical testing
- **Jupyter** — interactive analysis
- **uv** — Python package management
