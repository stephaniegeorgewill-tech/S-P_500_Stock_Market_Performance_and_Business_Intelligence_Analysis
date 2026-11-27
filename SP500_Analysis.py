#!/usr/bin/env python
# coding: utf-8

# In[32]:


# Data Import


# In[1]:


import os
print(os.getcwd())
print(os.listdir())


# In[2]:


import os
os.listdir("3D Objects")


# In[3]:


import os
os.listdir("3D Objects/week 6")


# In[4]:


import pandas as pd
df = pd.read_csv("3D Objects/week 6/S&P 500 Stock Prices 2014-2017.csv")
df.columns = df.columns.str.strip().str.lower()

print(df.shape)
df.head()


# In[5]:


#CHECKING DATA QUALITY


# In[6]:


df["date"] = pd.to_datetime(df["date"], errors="coerce")

print("Records:", len(df))
print("Columns:", df.shape[1])
print("Unique symbols:", df["symbol"].nunique())
print("Trading dates:", df["date"].nunique())
print("Date range:", df["date"].min().date(), "to", df["date"].max().date())
print()
print("Missing values:")
print(df.isna().sum())
print()
print("Duplicate symbol-date rows:", df. duplicated(["symbol", "date"]).sum())
print("Zero-volume rows:", (df["volume"]==0).sum())
print()
print(df.dtypes)


# In[7]:


#CHECKING INCOMPLETE HISTORIES AND PRICE ERRORS


# In[8]:


total_days = df["date"].nunique()
days_per_symbol = df.groupby("symbol")["date"].nunique()
incomplete = days_per_symbol[days_per_symbol < total_days].sort_values()

print("Symbols with incomplete history:", len(incomplete))
print("Shortest history (days):", days_per_symbol.min())
print()
print(incomplete.head(10))
print()
print("Rows where high < low:", (df["high"] < df["low"]).sum())
print("Zero or negative close prices:",(df["close"] <= 0).sum())


# In[9]:


#CLEANING AND ADDING NEW FIELDS


# In[10]:


# Sort by stock, then date
df = df.sort_values(["symbol", "date"]).reset_index(drop=True)

# Flag problem rows (we do not delete them or fill them with zero)
df["missing_ohl_flag"] = df[["open", "high", "low"]].isna().any(axis=1)
df["zero_volume_flag"] = df["volume"] == 0
df["high_low_error_flag"] = df["high"] < df["low"]

# Calendar fields
df["year"] = df["date"].dt.year
df["month"] = df["date"].dt.month
df["quarter"] = df["date"].dt.quarter

# Calculation done separately for each stock
g = df. groupby("symbol")
df["daily_price_change"] = g["close"]. diff()
df["daily_pct_return"] = g["close"]. pct_change() * 100
df["daily_range"] = df["high"] - df["low"]
df.loc[df["high_low_error_flag"], "daily_range"] = float("nan")

# Moving averages of closing price
df["ma_20"] = g["close"]. transform(lambda s: s.rolling(20).mean())
df["ma_50"] = g["close"]. transform(lambda s: s.rolling(50).mean())

print("Flagged rows (missing open/high/low):", df["missing_ohl_flag"].sum())
print("Flagged rows (zero volume):", df["zero_volume_flag"].sum())
print("Flagged rows (high < low):", df["high_low_error_flag"].sum())
df.head()


# In[11]:


df = df.drop(columns=["Zero_volume_flag"], errors="ignore")
df.to_csv("3D Objects/week 6/sp500_clean.csv", index=False)

print(df.columns.tolist())
df[["symbol", "date", "close", "daily_price_change", "daily_pct_return", "daily_range", "ma_20"]].iloc[18:24]


# In[12]:


# Business questions


# In[13]:


total_days = df["date"].nunique()
days_per_symbol = df. groupby("symbol")["date"].nunique()
full_symbols = days_per_symbol[days_per_symbol == total_days].index
full = df[df["symbol"].isin(full_symbols)]

print("Stock with full history:",len(full_symbols))

print("\nQ1: Highest closing price per stock (top 10)")
print(df.groupby("symbol")["close"]. max().sort_values(ascending=False).head(10).round(2))

first_close = full.groupby("symbol")["close"].first()
last_close = full.groupby("symbol")["close"].last()
total_return = ((last_close / first_close - 1) * 100). sort_values(ascending=False)


print("\nQ2: Highest total return 2014-2017, % (top 10)")
print(total_return.head(10).round(1))
print("\nQ2: Lowest total return 20214-2017, % (bottom)")
print(total_return.tail(10).round(1))

volatility =  full.groupby("symbol")["daily_pct_return"].std().sort_values(ascending=False)
print("\nQ3: Most volatile stocks, std of daily returns % (top 10)")
print(volatility.head(10).round(2))

print("\nQ4: Highest average daily volume (top 10)")
print(df.groupby("symbol")["volume"].mean().sort_values(ascending=False). head(10). round(0))


# In[14]:


# Q5 How Selected Stocks Performed


# In[15]:


selected = ["AAPL", "MSFT", "AMZN", "NVDA", "CHK"]
sel = df[df["symbol"].isin(selected)]
print("Full history:", [s in full_symbols for s in selected])


year_end = sel. groupby(["symbol", "year"])["close"].last().unstack()
first = sel.groupby("symbol")["close"].first()
annual = year_end.pct_change(axis=1) * 100
annual[2014] = (year_end[2014] / first- 1) * 100


print(year_end.round(2))
print(annual.round(1))
print(sel.groupby("symbol")["volume"].agg(["mean", "median", "max"]).round(0))



# In[16]:


# Q6-Q8


# In[17]:


print("Q6: Average daily return % by year")
print(df.groupby("year")["daily_pct_return"].mean().round(3))

print("\nQ6: Average daily return % by month (1 = Jan)")
print(df.groupby("month")["daily_pct_return"].mean().round(3))

cols = ["symbol", "date", "close", "daily_price_change", "daily_pct_return"]
print("\nQ7: 10 largest daily price changes($)")
print(df.loc[df["daily_price_change"].abs().nlargest(10).index, cols].round(2))

print("\nQ7: 10 largest daily moves (%)")
print(df.loc[df["daily_pct_return"].abs().nlargest(10).index, cols].round(2))

print("\nQ8: Trading activity, selected stocks")
print(sel.groupby("symbol")["volume"].agg(["mean", "median","max"]).round(0))

top10 = df. groupby("symbol")["volume"].sum().nlargest(10).sum()
print("\nQ8: Share of all volume traded by the top 10 stocks, %", round(top10 / df["volume"].sum()* 100, 1))


# In[18]:


# Comparison table and validation


# In[20]:


import numpy as np

# Task 4: comparison table for the five stocks
cmp = sel. groupby("symbol").agg(avg_daily_return=("daily_pct_return", "mean"), volatility=("daily_pct_return","std"), highest_close=("close",
    "max"), lowest_close=("close", "min"), avg_volume=("volume", "mean"),)
print(cmp.round(3))

# Task 6: validation checks
a = df[df["symbol"] == "AAPL"].reset_index(drop=True)

manual = (a["close"].values[1:] / a["close"].values[:-1] -1) * 100
print("\n1. Daily return check:", np.allclose(manual, a["daily_pct_return"].values[1:]))

row = 100
print("2. MA20 check:", np.isclose(a["close"].iloc[row-19:row+1].mean(), a["ma_20"].iloc[row]))

z = df[df["symbol"] == "AMZN"].sort_values("date")
print("3. AMZN total return:", round((z["close"].iloc[-1] / z["close"].iloc[0] -1) * 100, 1), "vs earlier table:", round(total_return["AMZN"], 1))

print("4. Stock filter check:", set(sel["symbol"]) == set(selected))


# In[22]:


import plotly
print(plotly.__version__)


# In[23]:


# Market Overview


# In[24]:


import plotly.graph_objects as go
from plotly.subplots import make_subplots

total_symbols = df["symbol"].nunique()
total_records = len(df)
date_range = f"{df['date'].min():%Y-%m-%d} to {df['date'].max():%Y-%m-%d}"
avg_close_sel = sel["close"].mean()

# Equal-weighted market index (starts at 100)
mkt = df.groupby("date")["daily_pct_return"].mean().fillna(0)
index = (1 + mkt / 100).cumprod() * 100

fig = make_subplots(
    rows=3, cols=3,
    specs=[[{"type": "indicator"}, {"type": "indicator"}, {"type": "indicator"}],
           [{"type": "xy"}, {"type": "xy", "colspan": 2}, None],
           [{"type": "xy", "colspan": 3}, None, None]],
    row_heights=[0.2, 0.4, 0.4],
    subplot_titles=("", "", "",
                    "Average closing price: selected stocks",
                    "Stock symbol distribution (trading days per symbol)",
                    "General market overview: equal-weighted index (start = 100)"),
)

fig.add_trace(go.Indicator(mode="number", value=total_symbols,
                           title={"text": "Total stock symbols"}), row=1, col=1)
fig.add_trace(go.Indicator(mode="number", value=total_records,
                           title={"text": "Total trading records"}), row=1, col=2)
fig.add_trace(go.Indicator(mode="number", value=avg_close_sel,
                           number={"prefix": "$", "valueformat": ".2f"},
                           title={"text": "Avg close (selected 5)"}), row=1, col=3)

avg_close = sel.groupby("symbol")["close"].mean().round(2)
fig.add_trace(go.Bar(x=avg_close.index, y=avg_close.values,
                     text=avg_close.values, name="Avg close"), row=2, col=1)

days = df.groupby("symbol").size()
fig.add_trace(go.Histogram(x=days.values, nbinsx=30, name="Symbols"), row=2, col=2)

fig.add_trace(go.Scatter(x=index.index, y=index.values, mode="lines",
                         name="Market index"), row=3, col=1)

fig.update_layout(title=f"Page 1: Market Overview ({date_range})",
                  height=900, showlegend=False)
fig.show()


# In[25]:


# Stock price performance


# In[26]:


stocks = selected  # your five stocks

monthly = (df[df["symbol"].isin(stocks)]
           .assign(ym=lambda d: d["date"].dt.to_period("M").dt.to_timestamp())
           .groupby(["symbol", "ym"])[["open", "high", "low", "close"]]
           .mean().reset_index())

fig2 = make_subplots(
    rows=3, cols=1, shared_xaxes=True,
    row_heights=[0.45, 0.25, 0.30], vertical_spacing=0.06,
    subplot_titles=("Closing price with 20 and 50-day moving averages",
                    "Daily price change ($)",
                    "Monthly average open, high, low and close"))

per = 8  # traces per stock
for i, s in enumerate(stocks):
    d = df[df["symbol"] == s]
    m = monthly[monthly["symbol"] == s]
    v = (i == 0)
    fig2.add_trace(go.Scatter(x=d["date"], y=d["close"], name="Close", visible=v), row=1, col=1)
    fig2.add_trace(go.Scatter(x=d["date"], y=d["ma_20"], name="MA 20", visible=v), row=1, col=1)
    fig2.add_trace(go.Scatter(x=d["date"], y=d["ma_50"], name="MA 50", visible=v), row=1, col=1)
    fig2.add_trace(go.Bar(x=d["date"], y=d["daily_price_change"], name="Daily change", visible=v), row=2, col=1)
    for col in ["open", "high", "low", "close"]:
        fig2.add_trace(go.Scatter(x=m["ym"], y=m[col], name=f"Avg {col}", visible=v), row=3, col=1)

buttons = [dict(label=s, method="update",
                args=[{"visible": [j // per == i for j in range(per * len(stocks))]},
                      {"title.text": f"Page 2: Stock Price Performance - {s}"}])
           for i, s in enumerate(stocks)]

fig2.update_xaxes(rangeselector=dict(buttons=[
    dict(count=3, label="3m", step="month", stepmode="backward"),
    dict(count=6, label="6m", step="month", stepmode="backward"),
    dict(count=1, label="1y", step="year", stepmode="backward"),
    dict(step="all", label="All")]), row=1, col=1)
fig2.update_xaxes(rangeslider=dict(visible=True, thickness=0.05), row=3, col=1)

fig2.update_layout(
    title=f"Page 2: Stock Price Performance - {stocks[0]}",
    updatemenus=[dict(buttons=buttons, x=0.0, y=1.15, xanchor="left")],
    height=950, hovermode="x unified")
fig2.show()


# In[27]:


# Returns and Volatility


# In[28]:


stocks = selected

fig3 = make_subplots(
    rows=3, cols=2,
    specs=[[{"colspan": 2}, None], [{}, {}], [{}, {}]],
    row_heights=[0.34, 0.33, 0.33], vertical_spacing=0.10,
    subplot_titles=("Daily percentage return (%)",
                    "Return distribution",
                    "Average daily return (%), all five stocks",
                    "Historical volatility (std of daily returns, %)",
                    "Rolling 30-day volatility (%)"))

# Traces that change with the dropdown (2 per stock)
for i, s in enumerate(stocks):
    d = df[df["symbol"] == s]
    v = (i == 0)
    fig3.add_trace(go.Scatter(x=d["date"], y=d["daily_pct_return"], mode="lines",
                              name="Daily return", visible=v), row=1, col=1)
    fig3.add_trace(go.Histogram(x=d["daily_pct_return"], nbinsx=60,
                                name="Distribution", visible=v), row=2, col=1)

# Traces that always show (comparison of the five stocks)
stats = sel.groupby("symbol")["daily_pct_return"].agg(["mean", "std"]).round(3)
fig3.add_trace(go.Bar(x=stats.index, y=stats["mean"], text=stats["mean"],
                       name="Avg daily return"), row=2, col=2)
fig3.add_trace(go.Bar(x=stats.index, y=stats["std"], text=stats["std"],
                       name="Volatility"), row=3, col=1)
for s in stocks:
    d = df[df["symbol"] == s]
    fig3.add_trace(go.Scatter(x=d["date"], y=d["daily_pct_return"].rolling(30).std(),
                              mode="lines", name=s), row=3, col=2)

n_stock_traces = 2 * len(stocks)
n_static = 7
buttons = [dict(label=s, method="update",
                args=[{"visible": [(j // 2 == i) if j < n_stock_traces else True
                                   for j in range(n_stock_traces + n_static)]},
                      {"title.text": f"Page 3: Returns and Volatility - {s}"}])
           for i, s in enumerate(stocks)]

fig3.update_xaxes(rangeselector=dict(buttons=[
    dict(count=3, label="3m", step="month", stepmode="backward"),
    dict(count=6, label="6m", step="month", stepmode="backward"),
    dict(count=1, label="1y", step="year", stepmode="backward"),
    dict(step="all", label="All")]), row=1, col=1)

fig3.update_layout(
    title=f"Page 3: Returns and Volatility - {stocks[0]}",
    updatemenus=[dict(buttons=buttons, x=0.0, y=1.15, xanchor="left")],
    height=1000)
fig3.show()


# In[29]:


#Trading volume analysis


# In[30]:


stocks = selected

# Static numbers for the table and the correlation text
rows = []
corr = {}
for s in stocks:
    d = df[df["symbol"] == s]
    nz = d[d["volume"] > 0]
    hi, lo = d.loc[d["volume"].idxmax()], nz.loc[nz["volume"].idxmin()]
    rows.append([s, f"{hi['date']:%Y-%m-%d}", f"{hi['volume']:,.0f}",
                 f"{lo['date']:%Y-%m-%d}", f"{lo['volume']:,.0f}"])
    corr[s] = d["volume"].corr(d["daily_pct_return"].abs())

fig4 = make_subplots(
    rows=3, cols=2,
    specs=[[{"colspan": 2}, None], [{}, {}], [{"type": "table", "colspan": 2}, None]],
    row_heights=[0.38, 0.34, 0.28], vertical_spacing=0.10,
    subplot_titles=("Trading volume trend (daily and 30-day average)",
                    "Average daily volume, all five stocks",
                    "Volume vs size of daily price move",
                    "Highest and lowest volume observations"))

for i, s in enumerate(stocks):
    d = df[df["symbol"] == s]
    v = (i == 0)
    fig4.add_trace(go.Scatter(x=d["date"], y=d["volume"], name="Daily volume",
                              opacity=0.5, visible=v), row=1, col=1)
    fig4.add_trace(go.Scatter(x=d["date"], y=d["volume"].rolling(30).mean(),
                              name="30-day avg volume", visible=v), row=1, col=1)
    fig4.add_trace(go.Scatter(x=d["volume"], y=d["daily_pct_return"].abs(),
                              mode="markers", marker=dict(size=4, opacity=0.5),
                              name="Volume vs |return|", visible=v), row=2, col=2)

avg_vol = sel.groupby("symbol")["volume"].mean().round(0)
fig4.add_trace(go.Bar(x=avg_vol.index, y=avg_vol.values, name="Avg volume"), row=2, col=1)
fig4.add_trace(go.Table(
    header=dict(values=["Stock", "Highest volume date", "Highest volume",
                        "Lowest volume date (non-zero)", "Lowest volume"]),
    cells=dict(values=list(zip(*rows)))), row=3, col=1)

n_stock_traces = 3 * len(stocks)
total = n_stock_traces + 2
buttons = [dict(label=s, method="update",
                args=[{"visible": [(j // 3 == i) if j < n_stock_traces else True
                                   for j in range(total)]},
                      {"title.text": f"Page 4: Trading Volume Analysis - {s} "
                                     f"(correlation of volume with size of daily move: {corr[s]:.2f})"}])
           for i, s in enumerate(stocks)]

fig4.update_xaxes(rangeselector=dict(buttons=[
    dict(count=3, label="3m", step="month", stepmode="backward"),
    dict(count=6, label="6m", step="month", stepmode="backward"),
    dict(count=1, label="1y", step="year", stepmode="backward"),
    dict(step="all", label="All")]), row=1, col=1)
fig4.update_xaxes(title_text="Shares traded", row=2, col=2)
fig4.update_yaxes(title_text="|Daily return| %", row=2, col=2)

fig4.update_layout(
    title=f"Page 4: Trading Volume Analysis - {stocks[0]} "
          f"(correlation of volume with size of daily move: {corr[stocks[0]]:.2f})",
    updatemenus=[dict(buttons=buttons, x=0.0, y=1.15, xanchor="left")],
    height=1000, showlegend=False)
fig4.show()


# In[33]:


# Save Dashboards


# In[31]:


import os
folder = "3D Objects/week 6/dashboard"
os.makedirs(folder, exist_ok=True)

pages = [("page1_market_overview", fig),
         ("page2_stock_price_performance", fig2),
         ("page3_returns_volatility", fig3),
         ("page4_trading_volume", fig4)]

for name, f in pages:
    f.write_html(f"{folder}/{name}.html")

print(os.listdir(folder))


# In[ ]:




