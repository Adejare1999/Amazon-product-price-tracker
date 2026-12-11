"""
Amazon Product Price Tracker
A beginner-friendly data analytics portfolio project.

Note:
Use Amazon's official Product Advertising API or another authorized data
provider where required. This example makes a standard HTTP request and does
not bypass CAPTCHAs, access controls, or other restrictions.
"""

from __future__ import annotations

import csv
import re
from datetime import datetime
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
import requests
from bs4 import BeautifulSoup


# ---------------------------------------------------------------------
# 1. PROJECT CONFIGURATION
# ---------------------------------------------------------------------

PROJECT_DIR = Path(__file__).resolve().parent
RAW_DATA_FILE = PROJECT_DIR / "data" / "raw" / "AmazonwebscraperDataset.csv"
CLEAN_DATA_FILE = PROJECT_DIR / "data" / "processed" / "AmazonwebscraperDataset_Cleaned.csv"
FINAL_DATA_FILE = PROJECT_DIR / "data" / "processed" / "AmazonwebscraperDataset_Final.csv"
CHART_DIR = PROJECT_DIR / "visualizations"

PRODUCT_URL = "https://www.amazon.com/dp/B0DKMXR53N"

# Set a threshold for each currency. Adjust these values to suit the product.
MIN_VALID_PRICE_BY_CURRENCY = {
    "NGN": 1000,
    "USD": 1,
}

# Leave as None unless you have independently verified the currency of
# historical records that do not contain a currency value.
ASSUME_UNKNOWN_HISTORICAL_CURRENCY = None  # Example: "NGN"

REQUEST_HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/120.0.0.0 Safari/537.36"
    ),
    "Accept-Language": "en-US,en;q=0.9",
}

EXPECTED_COLUMNS = ["Product", "Price", "Currency", "Date Collected"]


# ---------------------------------------------------------------------
# 2. PRICE AND CURRENCY EXTRACTION
# ---------------------------------------------------------------------

def extract_price(price_text: str | None) -> tuple[float | None, str]:
    """Extract a numeric price and its identifiable currency."""
    if not price_text:
        return None, "Unknown"

    text = str(price_text).strip()

    currency_patterns = [
        (r"NGN\s*([\d,]+(?:\.\d{1,2})?)", "NGN"),
        (r"₦\s*([\d,]+(?:\.\d{1,2})?)", "NGN"),
        (r"USD\s*\$?\s*([\d,]+(?:\.\d{1,2})?)", "USD"),
        (r"\$\s*([\d,]+(?:\.\d{1,2})?)", "USD"),
    ]

    for pattern, currency in currency_patterns:
        match = re.search(pattern, text, flags=re.IGNORECASE)
        if match:
            try:
                return float(match.group(1).replace(",", "")), currency
            except ValueError:
                return None, "Unknown"

    return None, "Unknown"


# ---------------------------------------------------------------------
# 3. AMAZON PRODUCT COLLECTION
# ---------------------------------------------------------------------

def scrape_amazon_product() -> dict | None:
    """Collect the product title and price when the page makes them available."""
    print("\nChecking product page...")
    try:
        response = requests.get(
            PRODUCT_URL,
            headers=REQUEST_HEADERS,
            timeout=20,
        )
        print(f"HTTP status code: {response.status_code}")
        response.raise_for_status()

        soup = BeautifulSoup(response.content, "html.parser")

        title_element = soup.find("span", id="productTitle")
        if title_element is None:
            print("Product title was not found. The page structure may have changed")
            print("or the request may have been restricted.")
            return None

        product_name = title_element.get_text(" ", strip=True)

        price_elements = soup.select("span.a-price span.a-offscreen")
        if not price_elements:
            price_elements = soup.select("span.a-offscreen")

        product_price, currency = None, "Unknown"
        for element in price_elements:
            product_price, currency = extract_price(element.get_text(" ", strip=True))
            if product_price is not None:
                break

        if product_price is None:
            print("A recognizable product price was not found; no new row was added.")
            return None

        record = {
            "Product": product_name,
            "Price": product_price,
            "Currency": currency,
            "Date Collected": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        }

        print("\nProduct information collected")
        print(f"Product: {product_name}")
        print(f"Price: {product_price:,.2f} {currency}")
        print(f"Collected: {record['Date Collected']}")
        return record

    except requests.RequestException as error:
        print(f"Unable to retrieve the product page: {error}")
    except Exception as error:
        print(f"Unexpected collection error: {error}")

    return None


# ---------------------------------------------------------------------
# 4. HISTORICAL DATA LOADING
# ---------------------------------------------------------------------

def load_historical_data(file_path: Path) -> pd.DataFrame:
    """Load historical CSV data, including common older 3-column files."""
    if not file_path.exists():
        print("No historical CSV file found. A new history will be created.")
        return pd.DataFrame(columns=EXPECTED_COLUMNS)

    try:
        # Read without assuming a header so older files can be inspected safely.
        raw = pd.read_csv(file_path, header=None, dtype=str, encoding="utf-8-sig")
        if raw.empty:
            return pd.DataFrame(columns=EXPECTED_COLUMNS)

        first_row = [str(value).strip().lower() for value in raw.iloc[0].tolist()]
        if first_row and first_row[0] == "product":
            raw = raw.iloc[1:].reset_index(drop=True)

        if raw.shape[1] == 3:
            raw.columns = ["Product", "Price", "Date Collected"]
            raw["Currency"] = "Unknown"
        elif raw.shape[1] >= 4:
            raw = raw.iloc[:, :4]
            raw.columns = EXPECTED_COLUMNS
        else:
            print("Historical file has an unsupported number of columns.")
            return pd.DataFrame(columns=EXPECTED_COLUMNS)

        return raw[EXPECTED_COLUMNS].copy()

    except (OSError, pd.errors.ParserError, UnicodeError) as error:
        print(f"Could not read historical data: {error}")
        return pd.DataFrame(columns=EXPECTED_COLUMNS)


# ---------------------------------------------------------------------
# 5. DATA CLEANING
# ---------------------------------------------------------------------

def clean_data(data: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    """Standardize fields and remove invalid records without guessing currencies."""
    df = data.copy()
    original_count = len(df)

    for column in EXPECTED_COLUMNS:
        if column not in df.columns:
            df[column] = pd.NA
    df = df[EXPECTED_COLUMNS]

    df["Product"] = df["Product"].astype("string").str.strip()
    df["Price"] = df["Price"].astype("string").str.strip()

    parsed_prices = df["Price"].apply(extract_price)
    extracted_numeric = parsed_prices.apply(lambda item: item[0])
    extracted_currency = parsed_prices.apply(lambda item: item[1])

    # If a historical value is already numeric, retain it.
    numeric_fallback = pd.to_numeric(
        df["Price"].str.replace(",", "", regex=False).str.replace(r"[^\d.]", "", regex=True),
        errors="coerce",
    )
    df["Price"] = extracted_numeric.where(extracted_numeric.notna(), numeric_fallback)

    df["Currency"] = (
        df["Currency"].fillna("Unknown").astype("string").str.strip().str.upper()
    )
    df["Currency"] = df["Currency"].replace({"NA": "Unknown", "NAN": "Unknown", "": "Unknown"})
    df["Currency"] = df["Currency"].where(
        df["Currency"].isin(["NGN", "USD"]),
        extracted_currency.where(extracted_currency.ne("Unknown"), df["Currency"]),
    )

    if ASSUME_UNKNOWN_HISTORICAL_CURRENCY in {"NGN", "USD"}:
        df["Currency"] = df["Currency"].replace(
            "Unknown", ASSUME_UNKNOWN_HISTORICAL_CURRENCY
        )

    df["Date Collected"] = pd.to_datetime(
        df["Date Collected"].astype("string").str.strip(),
        errors="coerce",
    )

    missing_before = len(df)
    df = df.dropna(subset=["Product", "Price", "Date Collected"]).copy()
    missing_removed = missing_before - len(df)

    # Keep only currencies with configured thresholds. Unknown currencies are
    # retained only if no threshold is configured? For price analysis, exclude them.
    known_currency = df["Currency"].isin(MIN_VALID_PRICE_BY_CURRENCY)
    currency_removed = int((~known_currency).sum())
    df = df[known_currency].copy()

    valid_price = df.apply(
        lambda row: row["Price"] >= MIN_VALID_PRICE_BY_CURRENCY[row["Currency"]],
        axis=1,
    )
    suspicious_removed = int((~valid_price).sum())
    df = df[valid_price].copy()

    before_duplicates = len(df)
    df = df.drop_duplicates(
        subset=["Product", "Price", "Currency", "Date Collected"]
    )
    duplicates_removed = before_duplicates - len(df)

    df = df.sort_values("Date Collected").reset_index(drop=True)

    stats = {
        "input_records": original_count,
        "missing_or_invalid_removed": missing_removed,
        "unknown_or_unsupported_currency_removed": currency_removed,
        "below_threshold_removed": suspicious_removed,
        "duplicates_removed": duplicates_removed,
        "final_records": len(df),
    }
    return df, stats


# ---------------------------------------------------------------------
# 6. EXPLORATORY DATA ANALYSIS
# ---------------------------------------------------------------------

def analyze_prices(df: pd.DataFrame) -> None:
    """Print descriptive price statistics and first-to-last price movement."""
    if df.empty:
        print("No valid records are available for analysis.")
        return

    print("\nPRICE SUMMARY")
    print("=" * 55)

    for currency, currency_data in df.groupby("Currency"):
        prices = currency_data["Price"]
        print(f"\nCurrency: {currency}")
        print(f"Observations: {len(currency_data)}")
        print(f"Average price: {prices.mean():,.2f}")
        print(f"Lowest price: {prices.min():,.2f}")
        print(f"Highest price: {prices.max():,.2f}")

        ordered = currency_data.sort_values("Date Collected")
        if len(ordered) >= 2:
            first_price = ordered["Price"].iloc[0]
            latest_price = ordered["Price"].iloc[-1]
            difference = latest_price - first_price
            percentage = (difference / first_price) * 100 if first_price else float("nan")
            print(f"First recorded price: {first_price:,.2f}")
            print(f"Latest recorded price: {latest_price:,.2f}")
            print(f"Absolute change: {difference:,.2f}")
            print(f"Percentage change: {percentage:.2f}%")
        else:
            print("At least two observations are needed to calculate price movement.")


# ---------------------------------------------------------------------
# 7. PRICE HISTORY VISUALIZATION
# ---------------------------------------------------------------------

def create_price_charts(df: pd.DataFrame) -> None:
    """Save one price-history chart per currency."""
    if df.empty:
        print("No data available for chart creation.")
        return

    CHART_DIR.mkdir(parents=True, exist_ok=True)

    for currency, chart_data in df.groupby("Currency"):
        chart_data = chart_data.sort_values("Date Collected")

        plt.figure(figsize=(10, 5))
        plt.plot(
            chart_data["Date Collected"],
            chart_data["Price"],
            marker="o",
            linewidth=2,
        )
        plt.title(f"Amazon Product Price History ({currency})")
        plt.xlabel("Date Collected")
        plt.ylabel(f"Price ({currency})")
        plt.xticks(rotation=45)
        plt.grid(True, alpha=0.3)
        plt.tight_layout()

        chart_path = CHART_DIR / f"Amazon_Price_History_{currency}.png"
        plt.savefig(chart_path, dpi=300, bbox_inches="tight")
        plt.show()
        plt.close()
        print(f"Chart saved: {chart_path}")


# ---------------------------------------------------------------------
# 8. MAIN WORKFLOW
# ---------------------------------------------------------------------

def main() -> None:
    RAW_DATA_FILE.parent.mkdir(parents=True, exist_ok=True)
    FINAL_DATA_FILE.parent.mkdir(parents=True, exist_ok=True)

    historical_df = load_historical_data(RAW_DATA_FILE)
    new_record = scrape_amazon_product()

    if new_record:
        historical_df = pd.concat(
            [historical_df, pd.DataFrame([new_record])],
            ignore_index=True,
        )

    if historical_df.empty:
        print(
            "\nNo records are available. Add a historical CSV file or retry "
            "using an authorized data source."
        )
        return

    # Preserve the collected/loaded input before cleaning.
    historical_df.to_csv(RAW_DATA_FILE, index=False)

    cleaned_df, cleaning_stats = clean_data(historical_df)
    cleaned_df.to_csv(CLEAN_DATA_FILE, index=False)
    cleaned_df.to_csv(FINAL_DATA_FILE, index=False)

    print("\nDATA CLEANING REPORT")
    print("=" * 55)
    for label, value in cleaning_stats.items():
        print(f"{label.replace('_', ' ').title()}: {value}")

    print("\nCLEANED DATA")
    print(cleaned_df.to_string(index=False) if not cleaned_df.empty else "No valid rows.")

    analyze_prices(cleaned_df)
    create_price_charts(cleaned_df)

    print("\nPROJECT RUN COMPLETED")
    print(f"Cleaned dataset: {CLEAN_DATA_FILE}")
    print(f"Final dataset: {FINAL_DATA_FILE}")


if __name__ == "__main__":
    main()
