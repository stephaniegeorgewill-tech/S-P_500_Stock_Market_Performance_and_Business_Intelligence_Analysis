# S&P 500 Stock Market Performance and Business Intelligence Dashboard

**AnalystLab Africa | Experience Lab Internship Programme | Week 6 | Track A: Data Analytics**

**Author:** Stephanie Georgewill Alaye

## Project overview

This project analyses historical S&P 500 stock prices (2014 to 2017) to understand stock performance, returns, volatility and trading volume. It includes data inspection and cleaning, analysis of eight business questions, a comparison of five stocks (AAPL, MSFT, AMZN, NVDA, CHK) and a four-page interactive Plotly dashboard.

All results are historical. They are not predictions and are not investment advice.

## Dataset

- **File:** `S&P 500 Stock Prices 2014-2017.csv`
- **Records:** 497,472 rows, 7 columns (symbol, date, open, high, low, close, volume)
- **Symbols:** 505 | **Trading dates:** 1,007 (2014-01-02 to 2017-12-29)

## Folder contents

| File / folder | Description |
|---|---|
| `S&P 500 Stock Prices 2014-2017.csv` | Raw dataset |
| `sp500_clean.csv` | Cleaned dataset with added analytical fields |
| `SP500_Analysis.ipynb` | Jupyter notebook with the full analysis |
| `SP500_Analysis.py` | Python script exported from the notebook (data preparation and analysis code) |
| `dashboard/` | Four interactive dashboard pages (HTML) |
| `screenshots/` | Dashboard screenshots |
| `01_Data_Quality_Assessment.pdf` | Data-quality checks, treatment and limitations |
| `02_KPI_Definition_Sheet.pdf` | Definition and calculation of every KPI |
| `03_Business_Questions_Analysis.pdf` | Method, result and interpretation for all eight questions |
| `04_Validation_Evidence.pdf` | Independent validation checks |
| `05_Executive_Summary_Insights_Recommendations.pdf` | Executive summary, insights and recommendations |
| `README.md` | This file |

## Tools

Python, Jupyter Notebook, Pandas, NumPy, Plotly.

## How to reproduce

1. Put the raw CSV and the notebook in the same project folder.
2. Install the libraries if needed: `pip install pandas numpy plotly`.
3. Open the notebook in Jupyter and run the cells from top to bottom:
   1. Load and inspect the data
   2. Check data quality
   3. Clean the data and add fields (year, month, quarter, daily price change, daily % return, daily range, 20 and 50-day moving averages)
   4. Answer the business questions and compare the five stocks
   5. Run the validation checks
   6. Build the four dashboard pages
   7. Save the dashboard pages as HTML files
4. Open any file in the `dashboard/` folder in a web browser to use the interactive dashboard.

## Dashboard pages

1. **Market Overview:** total symbols, total records, date range, average close for selected stocks, symbol distribution, equal-weighted market index
2. **Stock Price Performance:** closing price with moving averages, daily price change, monthly average open/high/low/close, stock selector and date filters
3. **Returns and Volatility:** daily returns, return distribution, average returns, historical and rolling volatility
4. **Trading Volume Analysis:** volume trends, average volume, volume versus price movement, highest and lowest volume days

## Key assumptions and decisions

- Missing open, high and low values were flagged and left missing. They were not replaced with zero.
- Returns and volatility rankings use only the 479 stocks with the full 1,007-day history.
- Percentage returns (not raw prices) are used to compare stocks.
- Calculations are done separately for each stock with records ordered by date.
- The equal-weighted market index on Page 1 is not the official S&P 500 index.

## Limitations

- Data covers 2014 to 2017 only and must not be presented as current market performance.
- Prices may not be adjusted for splits, dividends or other corporate actions (no adjusted-close field).
- There is no currency column. Prices are assumed to be US dollars.
- Volume is the number of shares traded, not the value of trades.
- Not every symbol was necessarily an S&P 500 member throughout the period.
- Historical performance does not guarantee future returns.
