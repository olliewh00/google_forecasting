# Predicting the Present with Google Trends: Replication and Extension

Course project for **Predictive Analytics**.
**Authors:** Nishanth Reddy Endurthy, Ryan Oliver Roberts

We replicate the car sales example of

> Choi, H., & Varian, H. (2012). Predicting the present with Google Trends. *Economic Record*, 88(s1), 2–9. https://doi.org/10.1111/j.1475-4932.2012.00809.x

and then test whether the idea still works in 2010–2025.

## What we did

| Part | Content |
|---|---|
| Replication | US car sales (FRED `MRTSSM441USN`), Models 0/1/2 of the paper, weekly Google Trends, rolling one-step-ahead forecasts Oct 2007 – Sep 2008 |
| Extension A | Same models on 2010–2025 (COVID-19, chip shortage) for car sales **and** US initial unemployment claims (FRED `ICNSA`) |
| Extension B | One machine learning model: Random Forest on yearly growth |
| Extension C | Diebold–Mariano tests (is a model *significantly* better?) |

## Main results

| | Model 0 (no Google) | Model 1 | Model 2 | Random Forest |
|---|---|---|---|---|
| Replication, MAE % (ours) | 7.75 | 5.72 | 5.93 | – |
| Replication, MAE % (paper, 2009 working paper) | 7.02 | 5.96 | 5.73 | – |
| Car sales 2010–2025, MAE % | 5.29 | 5.57 | 5.50 | **4.54** |
| Unemployment claims 2010–2025, MAE % | **12.15** | 14.27 | 14.48 | 13.33 |

* The replication works: Google Trends lowers the error in 2007–2008 (DM test: significant).
* In 2010–2025 the Google models are **not** better than the baseline on average. Reasons we found: a level break in all Google Trends series in January 2016 (Google changed its data collection), and the extreme COVID months, which changed the regression coefficients a lot.
* The Random Forest is the best model for car sales over 2010–2025, but the worst one during the chip shortage.

## Repository structure

```
GoogleTrends-Nowcasting/
├── GoogleTrends_Nowcasting.ipynb   <- the whole analysis, run top to bottom
├── download_data.py                <- downloads the data again (FRED + Google Trends)
├── requirements.txt
├── data/                           <- the exact data we used (downloaded 2026-11-04)
├── figures/                        <- all plots (created by the notebook)
└── results/                        <- all tables as CSV (created by the notebook)
```

## How to run

```bash
pip install -r requirements.txt
jupyter notebook GoogleTrends_Nowcasting.ipynb
```

Then *Kernel → Restart & Run All*. It needs about 3–5 minutes (the Random Forest is re-trained for every month).

The notebook uses the saved files in `data/`, so you get **exactly** our numbers. If you run `python download_data.py`, you get fresh data, but Google Trends values will be slightly different, because Google calculates them from a random sample of searches.

## Data sources

* U.S. Census Bureau, Retail Sales: Motor Vehicle and Parts Dealers [MRTSSM441USN], via FRED, Federal Reserve Bank of St. Louis. https://fred.stlouisfed.org/series/MRTSSM441USN
* U.S. Employment and Training Administration, Initial Claims [ICNSA], via FRED. https://fred.stlouisfed.org/series/ICNSA
* Google Trends, United States, categories 610 (Trucks & SUVs), 467 (Auto Insurance), 273 (Motorcycles), 706 (Welfare & Unemployment), 60 (Jobs). https://trends.google.com
