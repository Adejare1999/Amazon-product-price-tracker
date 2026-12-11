# Amazon Product Price Tracker

A Python-based data analytics project that collects product price information, maintains historical records, cleans and standardizes the data, analyzes price movements, and generates price-history visualizations.

## Project Overview

Online prices can change over time. This project demonstrates how a simple price-tracking workflow can turn repeated product observations into a historical dataset that can be used to monitor price movements.

The project focuses on the data analytics workflow:

1. Collect product title and displayed price when the page makes the information available.
2. Identify the currency where it can be reliably detected (NGN or USD).
3. timestamp each collection.
4. Load historical records from CSV.
5. Clean and standardize the data.
6. Remove invalid dates, unsupported currencies, suspicious prices, and duplicate observations.
7. Calculate descriptive statistics and first-to-last price changes.
8. Export cleaned datasets and price-history charts.

> **Important:** This repository is an educational portfolio project. Amazon may restrict automated requests, change its page structure, or return incomplete information. Use Amazon's official Product Advertising API or another authorized data provider where required. This project does not bypass CAPTCHAs, access controls, or other restrictions. Review the applicable website terms before collecting data.

## Business Problem

Retailers, analysts, and consumers need visibility into how product prices change over time. Checking a product manually provides only a single observation and makes it difficult to identify trends.

This project demonstrates a repeatable way to organize price observations into a history that can support:

- Price monitoring and trend analysis.
- Promotion and discount evaluation.
- Competitor and market monitoring, where data collection is authorized.
- Evidence-based purchasing decisions.
- Historical reporting for business stakeholders.

The project is a technical demonstration; it does not claim to provide a complete competitor-pricing system or a live production monitoring service.

## Tools and Technologies

- **Python** — project logic and automation.
- **Requests** — HTTP requests.
- **Beautiful Soup** — HTML parsing.
- **Pandas** — data cleaning, transformation, and analysis.
- **Matplotlib** — price-history visualization.
- **CSV** — storage of historical observations.

## Repository Structure

```text
Amazon-Product-Price-Tracker/
│
├── amazon_price_tracker.py
├── README.md
├── requirements.txt
├── LICENSE
├── .gitignore
│
├── data/
│   ├── raw/
│   │   └── README.md
│   └── processed/
│       └── README.md
│
└── visualizations/
    └── README.md
```

Generated CSV files and charts are excluded from Git by default. Add only data you are permitted to share and charts that do not expose private or restricted information.

## Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/YOUR-USERNAME/Amazon-Product-Price-Tracker.git
cd Amazon-Product-Price-Tracker
```

### 2. Create a virtual environment (recommended)

Windows:

```bash
python -m venv .venv
.venv\Scripts\activate
```

macOS/Linux:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

## How to Run

Run the script from the project directory:

```bash
python amazon_price_tracker.py
```

Before running, open `amazon_price_tracker.py` and review:

- `PRODUCT_URL` — the product page or authorized data-source URL.
- `MIN_VALID_PRICE_BY_CURRENCY` — the minimum acceptable price for each currency, based on the product being tracked.
- `ASSUME_UNKNOWN_HISTORICAL_CURRENCY` — leave as `None` unless the currency of older records has been independently verified.

The script can also process an existing historical CSV file placed at:

```text
data/raw/AmazonwebscraperDataset.csv
```

The historical CSV may contain either three columns (`Product`, `Price`, `Date Collected`) or four columns (`Product`, `Price`, `Currency`, `Date Collected`).

## Outputs

After a successful run, the project can create:

| Output | Description |
|---|---|
| `data/raw/AmazonwebscraperDataset.csv` | Historical input and collected observations |
| `data/processed/AmazonwebscraperDataset_Cleaned.csv` | Cleaned historical records |
| `data/processed/AmazonwebscraperDataset_Final.csv` | Final analysis-ready dataset |
| `visualizations/Amazon_Price_History_NGN.png` | NGN price-history chart, when NGN records exist |
| `visualizations/Amazon_Price_History_USD.png` | USD price-history chart, when USD records exist |

Prices in different currencies are analyzed separately. The project does not convert NGN to USD or compare them as if they were the same unit.

## Data Quality and Cleaning

The cleaning workflow:

- Removes leading and trailing spaces from product names.
- Converts price values to numeric data.
- Standardizes recognized currency labels.
- Parses collection dates into datetime values.
- Removes rows with missing product names, prices, or dates.
- Excludes unsupported/unknown currencies from currency-specific price analysis rather than guessing their currency.
- Applies a separate minimum-price threshold for each recognized currency.
- Removes duplicate observations.
- Sorts records by collection date.

Historical currency assumptions should be made only when supported by evidence. A numeric price alone does not establish whether it is NGN or USD.

## Analysis

The script reports, separately for each recognized currency:

- Number of observations.
- Average price.
- Lowest and highest recorded prices.
- First and latest recorded prices.
- Absolute price change.
- Percentage price change.

It also creates a time-series chart to show how recorded prices vary across collection dates.

## Business Value

A business could adapt this workflow to:

- Monitor changes in its own product prices.
- Track authorized competitor price feeds.
- Review whether promotions are associated with price changes.
- Identify products that may need pricing attention.
- Prepare recurring reports for commercial or procurement teams.

For a production deployment, the workflow could be extended with a scheduled data pipeline, an authorized product-data source, database storage, alerting, and a Power BI dashboard.

## Limitations and Future Improvements

- Page markup and product availability can change.
- Automated requests may be blocked or restricted.
- A failed collection does not mean the product is unavailable; it may mean the data source did not return the expected content.
- Price observations are snapshots, not continuous monitoring.
- Currency conversion is not performed.
- A production system should use an authorized API or provider, retries with appropriate limits, logging, and automated tests.

Potential future enhancements:

1. Use an authorized product-data API.
2. Track multiple products from a configuration file.
3. Store observations in MySQL or PostgreSQL.
4. Schedule collection jobs.
5. Add price alerts.
6. Build an interactive Power BI dashboard.

## Skills Demonstrated

`Python` `Pandas` `Web Scraping` `Beautiful Soup` `Requests` `Data Cleaning` `EDA` `Data Visualization` `CSV` `Data Quality`

## Author

**Your Name**

Aspiring Data Analyst | Python | SQL | Power BI | Data Cleaning | Data Visualization

Replace this section with your name and links to your GitHub and LinkedIn profiles.

## License

This project is made available under the MIT License. See [LICENSE](LICENSE).
