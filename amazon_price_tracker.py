# ============================================================
# AMAZON PRODUCT PRICE TRACKER
# Python Data Analyst Portfolio Project
# ============================================================

# PROJECT OBJECTIVES
# 1. Scrape product information from Amazon.
# 2. Extract product name and price.
# 3. Detect product currency (NGN or USD).
# 4. Record date and time of collection.
# 5. Clean and standardize historical data.
# 6. Remove suspicious prices and duplicates.
# 7. Analyze product price history.
# 8. Visualize price changes over time.
# 9. Save the final dataset as a CSV file.


# ============================================================
# 1. IMPORT LIBRARIES
# ============================================================

import requests
import pandas as pd
import matplotlib.pyplot as plt
import csv
import re

from bs4 import BeautifulSoup
from pathlib import Path
from datetime import datetime


# ============================================================
# 2. PROJECT SETTINGS
# ============================================================

PRODUCT_URL = "https://www.amazon.com/dp/B0DKMXR53N"

DATA_FOLDER = Path.cwd()

print("Project data folder:", DATA_FOLDER.resolve())

RAW_FILE = DATA_FOLDER / "AmazonwebscraperDataset.csv"

CLEAN_FILE = DATA_FOLDER / "AmazonwebscraperDataset_Cleaned.csv"

FINAL_FILE = DATA_FOLDER / "AmazonwebscraperDataset_Final.csv"

MIN_VALID_PRICE = 1000

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/158.0.0.0 Safari/537.36"
    ),
    "Accept-Language": "en-US,en;q=0.9"
}


# ============================================================
# 3. FUNCTION TO EXTRACT PRICE AND CURRENCY
# ============================================================

def extract_price(price_text):

    if not price_text:
        return None, "Unknown"

    price_text = price_text.strip()

    # Detect Nigerian Naira
    ngn_match = re.search(
        r"NGN\s*([\d,]+(?:\.\d{1,2})?)",
        price_text,
        re.IGNORECASE
    )

    if ngn_match:

        price = float(
            ngn_match.group(1).replace(",", "")
        )

        return price, "NGN"

    # Detect US Dollars
    usd_match = re.search(
        r"\$\s*([\d,]+(?:\.\d{1,2})?)",
        price_text
    )

    if usd_match:

        price = float(
            usd_match.group(1).replace(",", "")
        )

        return price, "USD"

    return None, "Unknown"


# ============================================================
# 4. SCRAPE AMAZON PRODUCT INFORMATION
# ============================================================

def scrape_amazon():

    print("\nCHECKING AMAZON PRODUCT INFORMATION")
    print("-" * 55)

    try:

        response = requests.get(
            PRODUCT_URL,
            headers=HEADERS,
            timeout=20
        )

        print("HTTP Status Code:", response.status_code)

        response.raise_for_status()

        soup = BeautifulSoup(
            response.content,
            "html.parser"
        )

        # Extract product title
        title_element = soup.find(
            "span",
            id="productTitle"
        )

        if not title_element:

            print("Product title could not be found.")
            print("Amazon may have restricted the request.")

            return None

        product_name = title_element.get_text(
            strip=True
        )

        # Find Amazon price elements
        price_elements = soup.select(
            "span.a-price span.a-offscreen"
        )

        if not price_elements:

            price_elements = soup.select(
                "span.a-offscreen"
            )

        product_price = None
        currency = "Unknown"

        # Extract the first recognizable price
        for element in price_elements:

            price_text = element.get_text(
                strip=True
            )

            product_price, currency = extract_price(
                price_text
            )

            if product_price is not None:
                break

        if product_price is None:

            print("Product price could not be found.")
            print("No new record will be saved.")

            return None

        # Record collection date and time
        collection_date = datetime.now().strftime(
            "%Y-%m-%d %H:%M:%S"
        )

        new_record = {
            "Product": product_name,
            "Price": product_price,
            "Currency": currency,
            "Date Collected": collection_date
        }

        print("\nPRODUCT INFORMATION FOUND")
        print("-" * 55)

        print("Product:", product_name)

        print(
            "Price:",
            f"{product_price:,.2f}"
        )

        print("Currency:", currency)

        print("Date collected:", collection_date)

        return new_record

    except requests.exceptions.RequestException as error:

        print("Unable to access Amazon:", error)

        return None

    except Exception as error:

        print("Unexpected error:", error)

        return None


# ============================================================
# 5. LOAD EXISTING HISTORICAL DATA
# ============================================================

def load_existing_data(file_path):

    records = []

    if not file_path.exists():

        print("\nNo previous dataset found.")

        return records

    with open(
        file_path,
        "r",
        encoding="utf-8-sig",
        newline=""
    ) as file:

        reader = csv.reader(file)

        for row in reader:

            if not row:
                continue

            # Skip column headers
            if row[0].strip().lower() == "product":
                continue

            # Handle old three-column records
            if len(row) == 3:

                product = row[0].strip()
                raw_price = row[1].strip()
                currency_field = "Unknown"
                date_collected = row[2].strip()

            # Handle newer four-column records
            elif len(row) == 4:

                product = row[0].strip()
                raw_price = row[1].strip()
                currency_field = row[2].strip()
                date_collected = row[3].strip()

            else:

                print("Skipping malformed row:", row)

                continue

            # Extract price
            price, detected_currency = extract_price(
                raw_price
            )

            # Handle historical numeric prices
            if price is None:

                try:

                    numeric_text = re.sub(
                        r"[^\d.]",
                        "",
                        raw_price
                    )

                    price = float(numeric_text)

                except (ValueError, TypeError):

                    continue

            # Preserve recognized currency
            if currency_field.upper() in ["NGN", "USD"]:

                currency = currency_field.upper()

            else:

                currency = detected_currency

            # Historical currency correction
            # Assumes historical prices were verified as NGN.
            if currency == "Unknown":

                currency = "NGN"

            records.append({

                "Product": product,

                "Price": price,

                "Currency": currency,

                "Date Collected": date_collected

            })

    return records


# ============================================================
# 6. SAVE HISTORICAL DATA
# ============================================================

def save_historical_data(records, file_path):
    """Save the complete collection history in a consistent CSV format."""

    columns = [
        "Product",
        "Price",
        "Currency",
        "Date Collected"
    ]

    with open(
        file_path,
        "w",
        encoding="utf-8-sig",
        newline=""
    ) as file:

        writer = csv.DictWriter(file, fieldnames=columns)
        writer.writeheader()
        writer.writerows(records)


# ============================================================
# 7. COMBINE OLD DATA WITH NEW AMAZON DATA
# ============================================================

historical_records = load_existing_data(RAW_FILE)

print("Historical records loaded:", len(historical_records))

new_record = scrape_amazon()

all_records = historical_records.copy()

if new_record is not None:

    # Always record a successful observation, even when
    # the price is identical to previous observations.
    all_records.append(new_record)

    print("New observation added to collection history.")

else:

    print("No new observation collected. Existing history will be retained.")

if not all_records:

    raise ValueError(
        "No product records available. Check the Amazon scraping result "
        "and confirm that the historical CSV file exists in the project folder."
    )

# Save the historical collection file BEFORE data cleaning.
# This preserves each successful observation, including unchanged prices.
save_historical_data(all_records, RAW_FILE)

print("Historical collection file updated:", RAW_FILE)
print("Total historical observations:", len(all_records))

df = pd.DataFrame(all_records)


# ============================================================
# 8. DATA CLEANING AND STANDARDIZATION
# ============================================================

print("\nSTARTING DATA CLEANING")
print("-" * 55)

# Remove unnecessary spaces from product names
df["Product"] = (
    df["Product"]
    .astype(str)
    .str.strip()
)

# Convert prices to numeric values
df["Price"] = pd.to_numeric(
    df["Price"],
    errors="coerce"
)

# Standardize currency values
df["Currency"] = (
    df["Currency"]
    .fillna("Unknown")
    .astype(str)
    .str.strip()
    .str.upper()
)

# Replace unknown historical currencies with NGN.
# This assumes the historical values have been verified.
df["Currency"] = df["Currency"].replace(
    "UNKNOWN",
    "NGN"
)

# Remove missing product names and prices
df = df.dropna(
    subset=["Product", "Price"]
)

# Convert collection dates
df["Date Collected"] = df[
    "Date Collected"
].apply(
    lambda value: pd.to_datetime(
        str(value).strip(),
        errors="coerce"
    ) if pd.notna(value) and str(value).strip() else pd.NaT
)

# Remove suspiciously low prices
records_before = len(df)

df = df[
    df["Price"] >= MIN_VALID_PRICE
].copy()

suspicious_removed = records_before - len(df)

# Remove records with missing dates
records_before = len(df)

df = df.dropna(
    subset=["Date Collected"]
).copy()

invalid_dates_removed = records_before - len(df)

# Remove duplicate records
records_before = len(df)

df = df.drop_duplicates(
    subset=[
        "Product",
        "Price",
        "Currency",
        "Date Collected"
    ]
)

duplicates_removed = records_before - len(df)

# Sort records chronologically
df = df.sort_values(
    "Date Collected"
).reset_index(drop=True)


# ============================================================
# 9. SAVE CLEANED DATASETS
# ============================================================

# RAW_FILE was already updated with the complete history.
# These files contain the cleaned, analysis-ready records.

df.to_csv(
    CLEAN_FILE,
    index=False
)

df.to_csv(
    FINAL_FILE,
    index=False
)

print("\nDATA CLEANING COMPLETED")
print("-" * 55)

print("Total records:", len(df))

print("Suspicious prices removed:", suspicious_removed)

print("Invalid dates removed:", invalid_dates_removed)

print("Duplicate records removed:", duplicates_removed)

print("\nFINAL CLEANED DATASET")

display(df)

print("\nSaved files:")
print("Historical dataset:", RAW_FILE)
print("Cleaned dataset:", CLEAN_FILE)
print("Final dataset:", FINAL_FILE)


# ============================================================
# 10. EXPLORATORY DATA ANALYSIS
# ============================================================

print("\nPRICE ANALYSIS")
print("=" * 55)

for currency in df["Currency"].unique():

    currency_data = df[
        df["Currency"] == currency
    ]

    print(f"\nCurrency: {currency}")

    print(
        "Average price:",
        round(currency_data["Price"].mean(), 2)
    )

    print(
        "Highest price:",
        round(currency_data["Price"].max(), 2)
    )

    print(
        "Lowest price:",
        round(currency_data["Price"].min(), 2)
    )

    print(
        "Number of observations:",
        len(currency_data)
    )


# ============================================================
# 11. PRICE CHANGE ANALYSIS
# ============================================================

print("\nPRICE CHANGE ANALYSIS")
print("=" * 55)

for currency in df["Currency"].unique():

    currency_data = df[
        df["Currency"] == currency
    ].sort_values("Date Collected")

    if len(currency_data) >= 2:

        first_price = currency_data["Price"].iloc[0]

        latest_price = currency_data["Price"].iloc[-1]

        price_change = latest_price - first_price

        percentage_change = (
            price_change / first_price
        ) * 100

        print(f"\nCurrency: {currency}")

        print(
            "First recorded price:",
            round(first_price, 2)
        )

        print(
            "Latest recorded price:",
            round(latest_price, 2)
        )

        print(
            "Price difference:",
            round(price_change, 2)
        )

        print(
            "Percentage change:",
            round(percentage_change, 2),
            "%"
        )

    else:

        print(
            f"\nNot enough {currency} records "
            "to calculate price changes."
        )


# ============================================================
# 12. PRICE HISTORY VISUALIZATION
# ============================================================

for currency in df["Currency"].unique():

    chart_data = df[
        df["Currency"] == currency
    ].sort_values("Date Collected")

    if chart_data.empty:
        continue

    plt.figure(figsize=(10, 5))

    plt.plot(
        chart_data["Date Collected"],
        chart_data["Price"],
        marker="o",
        linewidth=2
    )

    plt.title(
        f"Amazon Product Price History ({currency})"
    )

    plt.xlabel("Collection Date")

    plt.ylabel(f"Product Price ({currency})")

    plt.xticks(rotation=45)

    plt.grid(True)

    plt.tight_layout()

    # Save chart for portfolio
    chart_file = DATA_FOLDER / (
        f"Amazon_Price_History_{currency}.png"
    )

    plt.savefig(
        chart_file,
        dpi=300,
        bbox_inches="tight"
    )

    plt.show()

    print("Chart saved:", chart_file)


# ============================================================
# 13. FINAL PROJECT SUMMARY
# ============================================================

print("\nAMAZON PRICE TRACKER PROJECT COMPLETED")
print("=" * 55)

print("Product URL:", PRODUCT_URL)

print("Total records:", len(df))

print(
    "Missing prices:",
    df["Price"].isna().sum()
)

print(
    "Missing dates:",
    df["Date Collected"].isna().sum()
)

print(
    "Currencies detected:",
    df["Currency"].unique()
)

print("\nFinal dataset location:")
print(FINAL_FILE)

print("\nThank you for using the Amazon Price Tracker!")

