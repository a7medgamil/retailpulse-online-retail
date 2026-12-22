"""
CCS3133 Information Visualisation - Data Preprocessing & Audit Script
Dataset: UCI Online Retail Dataset (https://archive.ics.uci.edu/dataset/352/online+retail)

This script loads the raw dataset (Excel or CSV), audits data quality issues
(missing values, duplicates, cancellations, invalid values, inconsistent formats,
and IQR-based outliers), applies appropriate cleaning steps, saves the cleaned
dataset, and outputs a JSON summary report for both the Streamlit dashboard and
the project documentation.

Usage:
    python preprocess.py
    python preprocess.py --input "path/to/Online Retail.xlsx" --output "online_retail_cleaned.csv"
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import numpy as np
import pandas as pd


NON_PRODUCT_CODES = {
    "POST",
    "D",
    "M",
    "BANK CHARGES",
    "PADS",
    "DOT",
    "CRUK",
    "C2",
    "S",
    "AMAZONFEE",
    "B",
}


def load_raw_data(input_path: Path) -> pd.DataFrame:
    """Load raw Online Retail data from CSV or Excel."""
    if not input_path.exists():
        raise FileNotFoundError(
            f"Raw dataset not found at '{input_path}'.\n"
            "Download 'Online Retail.xlsx' from https://archive.ics.uci.edu/dataset/352/online+retail "
            "and place it in the project folder (or pass --input <path>)."
        )

    suffix = input_path.suffix.lower()
    if suffix in {".xlsx", ".xls"}:
        df = pd.read_excel(input_path, dtype={"InvoiceNo": str, "StockCode": str})
    elif suffix == ".csv":
        try:
            df = pd.read_csv(input_path, dtype={"InvoiceNo": str, "StockCode": str})
        except UnicodeDecodeError:
            df = pd.read_csv(
                input_path,
                encoding="ISO-8859-1",
                dtype={"InvoiceNo": str, "StockCode": str},
            )
    else:
        raise ValueError(f"Unsupported file type '{suffix}'. Use .xlsx, .xls, or .csv.")

    # Standardise column names if needed
    df.columns = [c.strip() for c in df.columns]
    return df


def iqr_outlier_summary(series: pd.Series) -> dict:
    """Compute IQR fences and outlier count for a numeric series."""
    clean = series.dropna()
    q1 = float(clean.quantile(0.25))
    q3 = float(clean.quantile(0.75))
    iqr = q3 - q1
    lower = q1 - 1.5 * iqr
    upper = q3 + 1.5 * iqr
    outliers = int(((clean < lower) | (clean > upper)).sum())
    return {
        "q1": round(q1, 4),
        "q3": round(q3, 4),
        "iqr": round(iqr, 4),
        "lower_fence": round(lower, 4),
        "upper_fence": round(upper, 4),
        "outlier_count": outliers,
        "outlier_pct": round(100.0 * outliers / len(clean), 2) if len(clean) else 0.0,
    }


def preprocess(df_raw: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    """Audit raw data, clean records, engineer features, and return audit report."""
    report: dict = {}
    report["raw_rows"] = int(len(df_raw))
    report["raw_cols"] = int(df_raw.shape[1])

    # 1. Missing values audit (before cleaning)
    missing_counts = df_raw.isna().sum().to_dict()
    report["missing_before"] = {k: int(v) for k, v in missing_counts.items()}

    # 2. Exact duplicates audit (before cleaning)
    dup_count = int(df_raw.duplicated().sum())
    report["exact_duplicates"] = dup_count

    df = df_raw.copy()

    # 3. Standardise formats & types
    df["InvoiceNo"] = df["InvoiceNo"].astype(str).str.strip()
    df["StockCode"] = df["StockCode"].astype(str).str.strip().str.upper()
    df["Description"] = (
        df["Description"]
        .astype("string")
        .str.strip()
        .str.replace(r"\s+", " ", regex=True)
    )
    df["Country"] = df["Country"].astype(str).str.strip()
    df["InvoiceDate"] = pd.to_datetime(df["InvoiceDate"], errors="coerce")
    df["Quantity"] = pd.to_numeric(df["Quantity"], errors="coerce")
    df["UnitPrice"] = pd.to_numeric(df["UnitPrice"], errors="coerce")

    # Convert CustomerID from float (e.g. 17850.0) to clean nominal string
    customer_num = pd.to_numeric(df["CustomerID"], errors="coerce")
    df["CustomerID"] = np.where(
        customer_num.notna(),
        customer_num.fillna(-1).astype(np.int64).astype(str),
        "Guest",
    )

    # 4. Flag cancellations & anomalies before dropping/filtering
    df["IsCancelled"] = df["InvoiceNo"].str.upper().str.startswith("C")
    report["cancelled_rows"] = int(df["IsCancelled"].sum())
    report["invalid_dates"] = int(df["InvoiceDate"].isna().sum())
    report["non_positive_quantity_rows"] = int((df["Quantity"] <= 0).sum())
    report["non_positive_price_rows"] = int((df["UnitPrice"] <= 0).sum())
    report["non_product_code_rows"] = int(df["StockCode"].isin(NON_PRODUCT_CODES).sum())

    # 5. Drop exact duplicate rows & unparseable dates
    df = df.drop_duplicates()
    df = df.dropna(subset=["InvoiceDate", "Quantity", "UnitPrice"])

    # Fill missing descriptions clearly so categorical visuals stay transparent
    df["Description"] = df["Description"].fillna("Unknown Product")

    # 6. Remove invalid prices (<= 0) and non-product service/adjustment codes
    df = df[df["UnitPrice"] > 0]
    df = df[~df["StockCode"].isin(NON_PRODUCT_CODES)]

    # 7. Engineer business & time features
    df["TotalPrice"] = (df["Quantity"] * df["UnitPrice"]).round(2)
    df["OrderStatus"] = np.where(df["IsCancelled"] | (df["Quantity"] < 0), "Cancelled", "Completed")
    df["YearMonth"] = df["InvoiceDate"].dt.to_period("M").astype(str)
    df["Date"] = df["InvoiceDate"].dt.date.astype(str)
    df["DayOfWeek"] = df["InvoiceDate"].dt.day_name()
    df["Hour"] = df["InvoiceDate"].dt.hour
    df["RegionGroup"] = np.where(df["Country"] == "United Kingdom", "United Kingdom", "International")

    # 8. Outlier detection on completed transactions (flagged, NOT blindly deleted)
    completed = df[df["OrderStatus"] == "Completed"].copy()
    q_stats = iqr_outlier_summary(completed["Quantity"])
    p_stats = iqr_outlier_summary(completed["UnitPrice"])
    t_stats = iqr_outlier_summary(completed["TotalPrice"])

    df["IsOutlier"] = (
        (df["OrderStatus"] == "Completed")
        & (
            (df["TotalPrice"] > t_stats["upper_fence"])
            | (df["TotalPrice"] < t_stats["lower_fence"])
        )
    )

    report["outliers_completed"] = {
        "Quantity": q_stats,
        "UnitPrice": p_stats,
        "TotalPrice": t_stats,
    }

    report["cleaned_rows"] = int(len(df))
    report["cleaned_cols"] = int(df.shape[1])
    report["rows_removed"] = int(report["raw_rows"] - report["cleaned_rows"])
    report["completed_rows"] = int((df["OrderStatus"] == "Completed").sum())
    report["cancelled_kept_rows"] = int((df["OrderStatus"] == "Cancelled").sum())
    report["guest_rows"] = int((df["CustomerID"] == "Guest").sum())
    report["unique_customers_known"] = int(df.loc[df["CustomerID"] != "Guest", "CustomerID"].nunique())
    report["unique_products"] = int(df["StockCode"].nunique())
    report["unique_countries"] = int(df["Country"].nunique())
    report["date_min"] = str(df["InvoiceDate"].min().date())
    report["date_max"] = str(df["InvoiceDate"].max().date())
    report["completed_revenue_gbp"] = round(float(completed["TotalPrice"].sum()), 2)
    report["cancelled_value_gbp"] = round(
        float(df.loc[df["OrderStatus"] == "Cancelled", "TotalPrice"].sum()), 2
    )
    report["missing_after"] = {k: int(v) for k, v in df.isna().sum().items()}

    return df, report


def main() -> None:
    parser = argparse.ArgumentParser(description="Preprocess UCI Online Retail dataset.")
    parser.add_argument(
        "--input",
        type=Path,
        default=Path("Online Retail.xlsx"),
        help="Path to raw Online Retail Excel (.xlsx) or CSV file.",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("online_retail_cleaned.csv"),
        help="Path to save the cleaned CSV file.",
    )
    parser.add_argument(
        "--report",
        type=Path,
        default=Path("data_quality_report.json"),
        help="Path to save the JSON data quality report.",
    )
    args = parser.parse_args()

    print(f"Loading raw dataset from: {args.input}")
    df_raw = load_raw_data(args.input)

    print("Running preprocessing & data quality audit...")
    df_clean, report = preprocess(df_raw)

    df_clean.to_csv(args.output, index=False)
    args.report.write_text(json.dumps(report, indent=2), encoding="utf-8")

    print("\n=== DATA QUALITY AUDIT SUMMARY ===")
    print(f"Raw rows:               {report['raw_rows']:,} ({report['raw_cols']} columns)")
    print(f"Exact duplicates found: {report['exact_duplicates']:,}")
    print(f"Cancelled invoices:     {report['cancelled_rows']:,}")
    print(f"Non-positive prices:    {report['non_positive_price_rows']:,}")
    print(f"Non-product codes:      {report['non_product_code_rows']:,}")
    print(f"Cleaned rows saved:     {report['cleaned_rows']:,} ({report['cleaned_cols']} columns)")
    print(f"Completed transactions: {report['completed_rows']:,}")
    print(f"Cancelled kept (audit): {report['cancelled_kept_rows']:,}")
    print(f"Known unique customers: {report['unique_customers_known']:,}")
    print(f"Total completed sales:  £{report['completed_revenue_gbp']:,.2f}")
    print(f"Saved cleaned data to:  {args.output}")
    print(f"Saved audit report to:  {args.report}")


if __name__ == "__main__":
    main()