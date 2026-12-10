
"""
Load and clean the three datasets for the exchange rate project.
"""

import pandas as pd


FX_FILE = "data_raw/FRB_H10.csv"
DOLLAR_FILE = "data_raw/FRB_dollar_index.csv"
NBER_FILE = "data_raw/business_cycle.csv"

OUTPUT_FOLDER = "data_processed"


def load_exchange_rates():
    """Load the daily foreign exchange rate data."""
    data = pd.read_csv(FX_FILE, skiprows=5)
    return data


def load_dollar_index():
    """Load the daily Federal Reserve dollar index data."""
    data = pd.read_csv(DOLLAR_FILE, skiprows=5)
    return data


def load_nber():
    """Load the NBER business cycle data."""
    data = pd.read_csv(NBER_FILE)
    return data


def clean_exchange_rates(data):
    """Clean and select the five exchange rate variables."""

    cleaned = pd.DataFrame({
        "DATE": data["Time Period"],
        "EUR": data["RXI$US_N.B.EU"],
        "GBP": data["RXI$US_N.B.UK"],
        "CAD": data["RXI_N.B.CA"],
        "CNY": data["RXI_N.B.CH"],
        "JPY": data["RXI_N.B.JA"]
    })

    # Remove rows without a date.
    cleaned = cleaned[cleaned["DATE"].notnull()]

    for currency in ["EUR", "GBP", "CAD", "CNY", "JPY"]:
        cleaned[currency] = pd.to_numeric(
            cleaned[currency],
            errors="coerce"
        )


    # Make the exchange rate directions consistent.
    cleaned["CAD"] = 1 / cleaned["CAD"]
    cleaned["CNY"] = 1 / cleaned["CNY"]
    cleaned["JPY"] = 1 / cleaned["JPY"]

    return cleaned


def clean_dollar_index(data):
    """Clean the nominal broad dollar index."""

    cleaned = pd.DataFrame({
        "DATE": data["Time Period"],
        "Broad_Dollar_Index": data["JRXWTFB_N.B"]
    })

    # Remove rows without a date.
    cleaned = cleaned[cleaned["DATE"].notnull()]

    # Convert dollar index values to numbers.
    # Non-numeric values such as "ND" become NaN.
    cleaned["Broad_Dollar_Index"] = pd.to_numeric(
        cleaned["Broad_Dollar_Index"],
        errors="coerce"
    )

    return cleaned





def clean_nber(data):
    """Clean the NBER peak and trough month information."""

    peak_column = "Peak month  (Peak Quarter)"
    trough_column = "Trough month (Trough Quarter)"

    peak_months = []
    trough_months = []

    for index in range(len(data)):
        peak = data.loc[index, peak_column]
        trough = data.loc[index, trough_column]

        if not pd.isnull(peak) and not pd.isnull(trough):
            peak = peak.split("(")[0].strip()
            trough = trough.split("(")[0].strip()

            # Convert dates such as "June 2009"
            # into "2009-06-01".
            peak = pd.to_datetime(
                peak,
                format="%B %Y"
            ).strftime("%Y-%m-%d")

            trough = pd.to_datetime(
                trough,
                format="%B %Y"
            ).strftime("%Y-%m-%d")

            peak_months.append(peak)
            trough_months.append(trough)

    cleaned = pd.DataFrame({
        "Peak_Month": peak_months,
        "Trough_Month": trough_months
    })

    return cleaned


def save_data(data, filename):
    """Save a cleaned DataFrame as a CSV file."""

    output_path = OUTPUT_FOLDER + "/" + filename

    data.to_csv(
        output_path,
        index=False
    )


def main():
    """Load, clean, and save all three datasets."""

    # Load raw datasets
    fx_raw = load_exchange_rates()
    dollar_raw = load_dollar_index()
    nber_raw = load_nber()

    # Clean datasets
    fx_clean = clean_exchange_rates(fx_raw)
    dollar_clean = clean_dollar_index(dollar_raw)
    nber_clean = clean_nber(nber_raw)

    # Save cleaned datasets
    save_data(fx_clean, "exchange_rates_clean.csv")
    save_data(dollar_clean, "dollar_index_clean.csv")
    save_data(nber_clean, "nber_recessions_clean.csv")

    # Dataset dimensions
    print("Exchange Rates:", fx_clean.shape)
    print("Dollar Index:", dollar_clean.shape)
    print("NBER:", nber_clean.shape)

    # Missing values
    print("\nExchange Rate Missing Values:")
    print(fx_clean.isnull().sum())

    print("\nDollar Index Missing Values:")
    print(dollar_clean.isnull().sum())

    # Date ranges
    print("\nDATE RANGES")

    print("Exchange Rates:")
    print(fx_clean["DATE"].min())
    print(fx_clean["DATE"].max())

    print("Dollar Index:")
    print(dollar_clean["DATE"].min())
    print(dollar_clean["DATE"].max())

    # Descriptive statistics
    print("\nEXCHANGE RATE SUMMARY")
    print(fx_clean.describe())

    print("\nDOLLAR INDEX SUMMARY")
    print(dollar_clean.describe())


if __name__ == "__main__":
    main()
