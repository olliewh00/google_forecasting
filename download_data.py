"""
download_data.py
----------------
Downloads all the data used in the project and saves it as CSV files in the
folder "data/". Run it once:   python download_data.py

The notebook only reads the saved CSV files. This is on purpose: Google Trends
numbers change a little every time you download them (Google uses sampling),
so we save one copy and use that copy everywhere. Then all our results can be
repeated exactly.

Sources (all free, no account needed):
  1. FRED (Federal Reserve Bank of St. Louis)
       MRTSSM441USN = Retail sales, motor vehicle and parts dealers,
                      monthly, millions of USD, NOT seasonally adjusted
       ICNSA        = Initial claims for unemployment insurance,
                      weekly, NOT seasonally adjusted
  2. Google Trends (via the unofficial "pytrends" library)
       category 610 = Autos & Vehicles > Trucks & SUVs
       category 467 = Finance > Insurance > Auto Insurance
       category 273 = Autos & Vehicles > Motorcycles
       category 706 = Law & Government > Social Services > Welfare & Unemployment
       category  60 = Jobs & Education > Jobs
"""

import os
import time
import datetime
import pandas as pd
from pytrends.request import TrendReq

DATA_DIR = "data"
os.makedirs(DATA_DIR, exist_ok=True)


# ---------------------------------------------------------------------------
# 1) FRED data
# ---------------------------------------------------------------------------
def download_fred(series_id, start, end):
    url = ("https://fred.stlouisfed.org/graph/fredgraph.csv"
           f"?id={series_id}&cosd={start}&coed={end}")
    df = pd.read_csv(url)
    df.columns = ["date", series_id]
    return df


car = download_fred("MRTSSM441USN", "2004-01-01", "2025-12-01")
car.to_csv(f"{DATA_DIR}/fred_car_sales_MRTSSM441USN.csv", index=False)
print("car sales:", len(car), "months", car["date"].iloc[0], "->", car["date"].iloc[-1])

claims = download_fred("ICNSA", "2004-01-01", "2025-12-31")
claims.to_csv(f"{DATA_DIR}/fred_initial_claims_ICNSA_weekly.csv", index=False)
print("claims:", len(claims), "weeks", claims["date"].iloc[0], "->", claims["date"].iloc[-1])


# ---------------------------------------------------------------------------
# 2) Google Trends data
# ---------------------------------------------------------------------------
# Every category is downloaded ALONE, so each one is scaled 0-100 on its own
# (100 = the highest point of that category in the chosen period).
# kw_list=[""] means "no keyword, the whole category".
pytrends = TrendReq(hl="en-US", tz=0, timeout=(10, 30))


def download_trends(category, timeframe):
    for attempt in range(5):
        try:
            pytrends.build_payload([""], cat=category, geo="US", timeframe=timeframe)
            df = pytrends.interest_over_time()
            df = df.reset_index()[["date", ""]]
            df.columns = ["date", f"cat_{category}"]
            return df
        except Exception as err:          # Google sometimes says "too many requests"
            print("  problem:", err, "-> waiting and trying again")
            time.sleep(30 * (attempt + 1))
    raise RuntimeError(f"could not download category {category}")


# (a) WEEKLY data 2004-2008, for the replication.
#     Google gives weekly values only if the period is 5 years or shorter.
weekly = None
for cat in [610, 467, 273]:
    df = download_trends(cat, "2004-01-01 2008-12-31")
    weekly = df if weekly is None else weekly.merge(df, on="date")
    print("weekly category", cat, "ok,", len(df), "weeks")
    time.sleep(10)
weekly.to_csv(f"{DATA_DIR}/trends_weekly_2004_2008.csv", index=False)

# (b) MONTHLY data 2004-2025, for the extension.
#     For a period longer than 5 years Google gives monthly values.
monthly = None
for cat in [610, 467, 273, 706, 60]:
    df = download_trends(cat, "2004-01-01 2025-12-31")
    monthly = df if monthly is None else monthly.merge(df, on="date")
    print("monthly category", cat, "ok,", len(df), "months")
    time.sleep(10)
monthly.to_csv(f"{DATA_DIR}/trends_monthly_2004_2025.csv", index=False)

with open(f"{DATA_DIR}/download_date.txt", "w") as f:
    f.write("Data downloaded on: " + datetime.date.today().isoformat() + "\n")

print("Done. All files are in the folder 'data/'.")
