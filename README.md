# Walmart M5 sales forecasting

How many units will each store sell on each of the next 28 days? I compared seven forecasting methods using daily sales from ten Walmart stores in California, Texas and Wisconsin. The tuned LightGBM model achieved **7.20% weighted absolute percentage error (WAPE)** on 280 forecasts for 25 April–22 May 2016.

[Read the report](reports/walmart-m5-report.pdf) · [Explore the notebook](notebooks/walmart_m5.ipynb) · [View the 280 forecasts](results/forecasts.csv) · [See all scores](results/metrics.json)

| Final test | Result | Interpretation |
| --- | ---: | --- |
| Mean absolute error | 316.88 units | Average size of a daily miss at one store |
| Root mean squared error | 432.51 units | Larger misses carry more weight |
| WAPE | 7.20% | Total absolute error was about 7.2 units per 100 units sold |

## Why I chose LightGBM

XGBoost narrowly won the first comparison. To see whether the ranking held up, I tested the three leading models over four consecutive 28-day periods. Each training window ended before the period it predicted. The initial comparison was the fourth period, so it appears only once in the average.

| Method | 28 March–24 April WAPE | Mean WAPE over four periods |
| --- | ---: | ---: |
| XGBoost | **6.804%** | 9.118% |
| LightGBM | 6.818% | **8.869%** |
| Random Forest | 7.084% | 9.077% |
| Linear Regression | 7.353% | — |
| Decision Tree | 8.465% | — |
| Seasonal Naive | 10.745% | — |
| Seven-day Moving Average | 16.284% | — |

![WAPE over four chronological validation periods. LightGBM had the lowest mean error.](figures/validation.png)

LightGBM had the lowest average error. Random Forest varied the least between periods. I tested 15 LightGBM settings and selected 200 trees, a learning rate of 0.03, a maximum depth of 5 and 15 leaves per tree. Tuning reduced mean validation WAPE from 8.869% to 8.479%. Only the selected model was evaluated on the final 28 days.

## What the forecasts reveal

At CA_1, sales rose from 4,573 units on Friday, 29 April, to 5,898 on Saturday. The model anticipated the rise but forecast roughly 5,253 units for Saturday, about 645 too low. A store manager could use this pattern to review weekend shifts and delivery capacity.

[Compare actual and predicted sales at all ten stores](figures/final-forecast.png) · [Inspect feature importance](figures/feature-importance.png)

- **Scale.** I combined 3,049 products across ten stores into ten daily sales histories. The first 1,913 days contain 58,327,370 product–store observations and 19,130 store totals.
- **Timing.** Sales from four weeks earlier accounted for 75.69% of the tuned model’s training gain. The model also used a 56-day lag, a seven-day average ending 28 days before the target, store identity and calendar features. This keeps all sales inputs available at the start of the forecast.
- **Unusual days.** A check by store and weekday flagged 253 observations, including 40 on Christmas. I retained those sales and used a Christmas flag.
- **Price.** For product FOODS_3_090 at CA_1, the correlation between weekly unit sales and price was −0.289. This single example cannot establish a causal price effect. Price was used in the exploratory analysis only.

The forecasts describe recorded **unit sales**. An empty shelf can hide unmet demand. Store totals cannot tell a buyer how many units of an individual product to order. This project uses a store-level target and WAPE, so its scores are not comparable to M5 leaderboard scores.

## Run the notebook

You can read the saved charts, scores and report without downloading the data. To rerun the analysis, start with the [four M5 data files](data/README.md).

**Google Colab**

1. Open [Colab](https://colab.research.google.com/) and upload [walmart_m5.ipynb](notebooks/walmart_m5.ipynb).
2. Upload the four CSV files to the runtime’s Files panel, or mount Drive and set `DATA_DIR` in the first code cell to your dataset folder.
3. Run the cells from the top. If a library is missing, upload [requirements.txt](requirements.txt) and run `%pip install -r /content/requirements.txt` in a new first cell.
4. Download the files from `/content/outputs/` before the session ends.

**Local Jupyter on macOS or Linux**

From the repository root, place the four CSVs in `data/`, then run

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt jupyterlab
python -m jupyter lab notebooks/walmart_m5.ipynb
```

Run all cells in order. If a macOS import reports a missing `libomp.dylib`, install the OpenMP runtime with `brew install libomp` when using Homebrew. To use another input directory, set `M5_DATA_DIR` before launching Jupyter.

## Check the results

The [notebook](notebooks/walmart_m5.ipynb) is a cleaned copy of my Google Colab work. It consolidates file paths, defines the grouped importance calculation, and saves predictions in the same run. The displayed figures and comparison tables come from the original analysis.

| File | What it contains |
| --- | --- |
| [reports/walmart-m5-report.pdf](reports/walmart-m5-report.pdf) | Full study, references and a guide to notebook sections |
| [results/metrics.json](results/metrics.json) | Original pilot, validation, tuning and test results |
| [results/forecasts.csv](results/forecasts.csv) | One predicted daily total per store, exported in a verified rerun |
| [tests/check_results.py](tests/check_results.py) | Checks dates, coverage, scores and validation periods |

Run `python tests/check_results.py` to check the published files without the M5 data. After running the notebook locally, use `python tests/check_results.py --run` to recalculate all three test metrics from `outputs/final_predictions.csv`. New runs also save a forecast-only CSV, model comparisons, fold scores, final metrics and a fitted model with its input columns. These files stay in `outputs/` so the reference results remain unchanged.

The local verification reproduced all three original final scores. Numerical results can vary with library versions. The [environment notes](data/README.md#verified-environment) list the versions used.

## Sources

- [Walmart M5 Forecasting – Accuracy dataset](https://www.kaggle.com/competitions/m5-forecasting-accuracy/data) and [competition rules](https://www.kaggle.com/competitions/m5-forecasting-accuracy/rules).
- Makridakis, Spiliotis and Assimakopoulos (2022), [M5 accuracy competition — Results, findings, and conclusions](https://doi.org/10.1016/j.ijforecast.2021.11.013).
- Choi, Wallace and Wang (2018), [Big data analytics in operations management](https://doi.org/10.1111/poms.12838).

**Raja** · Winter project · December 2026
