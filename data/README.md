# Get the Walmart M5 data

Download the [M5 Forecasting – Accuracy files from Kaggle](https://www.kaggle.com/competitions/m5-forecasting-accuracy/data). Sign in and follow the [competition rules](https://www.kaggle.com/competitions/m5-forecasting-accuracy/rules) if prompted. This repository leaves the source files with their publisher.

Extract the main archive. Put these four files directly in this directory, alongside this README.

| Filename | Purpose |
| --- | --- |
| `sales_train_validation.csv` | 30,490 item–store rows with unit sales for days 1–1,913 |
| `calendar.csv` | Dates, Walmart weeks, events and state SNAP indicators |
| `sell_prices.csv` | Weekly prices by store and item, used in the price study |
| `sales_train_evaluation.csv` | Sales history extended through day 1,941 |

The two sales files overlap. The notebook uses only the 28 additional dates as final test targets. The competition submission template is unnecessary for these store forecasts.

Individual single-file archives such as `sales_train_evaluation.csv.zip` also work. The loader prefers an extracted CSV when both versions are present. If you see a ZIP error, download a fresh copy and extract it before running the notebook.

## Input checks

The first section checks the sales dimensions, dates, duplicate keys, missing entries and negative values. If a check fails, confirm that the files came from the same competition and that the full download finished. Do not manually fill blank event names or delete zero-sales records.

## Verified environment

All notebook code cells ran sequentially with Python 3.14 on macOS using NumPy 2.5.4, pandas 3.1.0, SciPy 1.18.1, Matplotlib 3.11.2, seaborn 0.13.2, scikit-learn 1.9.1, XGBoost 3.5.0, LightGBM 4.7.0 and joblib 1.6.0. The dependency ranges in [requirements.txt](../requirements.txt) also allow compatible preinstalled Colab packages. Other versions can yield slightly different forecasts.

The source files, locally generated predictions with observed sales and trained model are excluded by [the repository ignore rules](../.gitignore). Only the forecast column and its date and store identifiers appear in the published predictions file.
