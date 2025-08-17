# Assignment: TSLA & GME Price vs Revenue Dashboard

# Q0 — Setup
import pandas as pd, numpy as np, requests
from bs4 import BeautifulSoup
import yfinance as yf
import matplotlib.pyplot as plt

# Q1 — Tesla stock
tsla = yf.Ticker("TSLA")
tesla_data = tsla.history(period="max").reset_index()
display(tesla_data.head())

# Q2 — Tesla revenue
def get_revenue_from_macrotrends(ticker: str, company_slug: str):
    url = f"https://www.macrotrends.net/stocks/charts/{ticker}/{company_slug}/revenue"
    html = requests.get(url).text
    soup = BeautifulSoup(html, "html.parser")
    tables = soup.find_all("table"); target = None
    for tbl in tables:
        ths = [th.get_text(strip=True) for th in tbl.find_all("th")]
        if len(ths) >= 2 and "Date" in ths[0] and "Revenue" in ths[1]:
            target = tbl; break
    if target is None: raise ValueError("Revenue table not found.")
    df = pd.read_html(str(target))[0]
    df.columns = ["Date", "Revenue"]
    df["Revenue"] = (df["Revenue"].str.replace("$","",regex=False)
                                 .str.replace(",","",regex=False))
    df = df.replace({"Revenue":{"":None,"-":None}}).dropna(subset=["Revenue"])
    df["Revenue"] = pd.to_numeric(df["Revenue"], errors="coerce").dropna()
    df["Date"] = pd.to_datetime(df["Date"])
    return df.sort_values("Date").reset_index(drop=True)

tesla_revenue = get_revenue_from_macrotrends("TSLA","tesla")
display(tesla_revenue.head())

# Q3 — GameStop stock
gme = yf.Ticker("GME")
gamestop_data = gme.history(period="max").reset_index()
display(gamestop_data.head())

# Q4 — GameStop revenue
gamestop_revenue = get_revenue_from_macrotrends("GME","gamestop")
display(gamestop_revenue.head())

# Q5/Q6 — Dashboards
def plot_dashboard(price_df, revenue_df, title):
    p = price_df.copy(); r = revenue_df.copy()
    p["Date"] = pd.to_datetime(p["Date"]); r["Date"] = pd.to_datetime(r["Date"])
    start = max(p["Date"].min(), r["Date"].min()); end = min(p["Date"].max(), r["Date"].max())
    p = p[(p["Date"]>=start)&(p["Date"]<=end)]; r = r[(r["Date"]>=start)&(r["Date"]<=end)]
    fig, ax1 = plt.subplots(figsize=(12,5))
    ax1.plot(p["Date"], p["Close"]); ax1.set_xlabel("Date"); ax1.set_ylabel("Close Price ($)")
    ax2 = ax1.twinx(); ax2.bar(r["Date"], r["Revenue"], alpha=0.4); ax2.set_ylabel("Revenue ($)")
    plt.title(title); plt.tight_layout(); plt.show()

plot_dashboard(tesla_data, tesla_revenue, "Tesla: Price vs Revenue")
plot_dashboard(gamestop_data, gamestop_revenue, "GameStop: Price vs Revenue")
