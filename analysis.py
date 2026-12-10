"""
Analyze exchange rates, the broad dollar index, and NBER business cycles.
"""

import pandas as pd


FX_FILE = "data_processed/exchange_rates_clean.csv"
DOLLAR_FILE = "data_processed/dollar_index_clean.csv"
NBER_FILE = "data_processed/nber_recessions_clean.csv"
OUTPUT_FOLDER = "data_processed"

CURRENCIES = ["EUR", "GBP", "CAD", "CNY", "JPY"]

RETURN_COLUMNS = [
    "EUR_Return",
    "GBP_Return",
    "CAD_Return",
    "CNY_Return",
    "JPY_Return",
    "Dollar_Index_Return"
]

ROLLING_WINDOW = 30


def load_data():
    """Load the cleaned exchange rate, dollar index, and NBER data."""
    fx = pd.read_csv(FX_FILE)
    dollar = pd.read_csv(DOLLAR_FILE)
    nber = pd.read_csv(NBER_FILE)

    return fx, dollar, nber


def calculate_returns(data, value_columns):
    """Calculate daily percentage returns for the selected columns."""
    returns = data[["DATE"]]

    for column in value_columns:
        return_values = []
        previous_value = None

        for index in range(len(data)):
            current_value = data.loc[index, column]

            if (pd.isnull(current_value) or
                    pd.isnull(previous_value) or
                    previous_value == 0):
                return_values.append(float("nan"))
            else:
                daily_return = (
                    current_value - previous_value
                ) / previous_value
                return_values.append(daily_return)

            previous_value = current_value

        returns[column + "_Return"] = return_values

    return returns


def calculate_rolling_volatility(returns):
    """Calculate 30-observation rolling standard deviations."""
    volatility = returns[["DATE"]]

    for currency in CURRENCIES:
        column = currency + "_Return"
        volatility_values = []

        for index in range(len(returns)):
            start = index - ROLLING_WINDOW + 1

            if start < 0:
                volatility_values.append(float("nan"))
            else:
                window_values = []

                for position in range(start, index + 1):
                    value = returns.loc[position, column]

                    if not pd.isnull(value):
                        window_values.append(value)

                if len(window_values) == ROLLING_WINDOW:
                    mean_value = (
                        sum(window_values) / len(window_values)
                    )

                    squared_differences = []

                    for value in window_values:
                        squared_differences.append(
                            (value - mean_value) ** 2
                        )

                    variance = (
                        sum(squared_differences) /
                        (len(window_values) - 1)
                    )

                    volatility_values.append(variance ** 0.5)
                else:
                    volatility_values.append(float("nan"))

        volatility[currency + "_Volatility"] = volatility_values

    return volatility


def calculate_dollar_returns(dollar):
    """Calculate daily percentage changes in the broad dollar index."""
    return calculate_returns(
        dollar,
        ["Broad_Dollar_Index"]
    ).rename(columns={
        "Broad_Dollar_Index_Return": "Dollar_Index_Return"
    })


def merge_returns(fx_returns, dollar_returns):
    """Merge currency and dollar index returns by date."""
    merged = fx_returns.merge(
        dollar_returns,
        on="DATE",
        how="inner"
    )

    return merged


def calculate_correlation(first_values, second_values):
    """Calculate the correlation between two lists of observations."""
    valid_first = []
    valid_second = []

    for index in range(len(first_values)):
        first = first_values[index]
        second = second_values[index]

        if not pd.isnull(first) and not pd.isnull(second):
            valid_first.append(first)
            valid_second.append(second)

    if len(valid_first) < 2:
        return float("nan")

    first_mean = sum(valid_first) / len(valid_first)
    second_mean = sum(valid_second) / len(valid_second)

    first_differences = []
    second_differences = []

    for index in range(len(valid_first)):
        first_differences.append(
            valid_first[index] - first_mean
        )
        second_differences.append(
            valid_second[index] - second_mean
        )

    numerator = 0
    first_squared_sum = 0
    second_squared_sum = 0

    for index in range(len(first_differences)):
        numerator += (
            first_differences[index] *
            second_differences[index]
        )

        first_squared_sum += first_differences[index] ** 2
        second_squared_sum += second_differences[index] ** 2

    denominator = (
        first_squared_sum * second_squared_sum
    ) ** 0.5

    if denominator == 0:
        return float("nan")

    return numerator / denominator


def calculate_correlations(merged):
    """Calculate correlations among the six daily return variables."""
    correlation_data = {}

    for first_column in RETURN_COLUMNS:
        correlation_values = []

        for second_column in RETURN_COLUMNS:
            correlation = calculate_correlation(
                merged[first_column],
                merged[second_column]
            )
            correlation_values.append(correlation)

        correlation_data[first_column] = correlation_values

    correlations = pd.DataFrame(
        correlation_data,
        index=RETURN_COLUMNS
    )

    return correlations


def classify_business_cycles(data, nber):
    """Classify dates as recession, expansion, or unclassified."""
    classified = data

    classified["Business_Cycle"] = "Unclassified"

    peak_months = []
    trough_months = []

    for index in range(len(nber)):
        peak_months.append(nber.loc[index, "Peak_Month"][0:7])
        trough_months.append(nber.loc[index, "Trough_Month"][0:7])

    last_trough = trough_months[-1]

    for index in range(len(classified)):
        date_month = classified.loc[index, "DATE"][0:7]

        if date_month > last_trough:
            classified.loc[index, "Business_Cycle"] = "Unclassified"
        else:
            classified.loc[index, "Business_Cycle"] = "Expansion"

            for cycle_index in range(len(peak_months)):
                if (date_month >= peak_months[cycle_index] and
                        date_month <= trough_months[cycle_index]):
                    classified.loc[
                        index, "Business_Cycle"
                    ] = "Recession"

    return classified


def calculate_cycle_volatility(classified):
    """Calculate return standard deviations by business cycle."""
    cycle_names = ["Expansion", "Recession", "Unclassified"]
    cycle_data = {}

    for column in RETURN_COLUMNS:
        standard_deviations = []

        for cycle in cycle_names:
            values = []

            for index in range(len(classified)):
                if classified.loc[index, "Business_Cycle"] == cycle:
                    value = classified.loc[index, column]

                    if not pd.isnull(value):
                        values.append(value)

            if len(values) < 2:
                standard_deviations.append(float("nan"))
            else:
                mean_value = sum(values) / len(values)
                squared_differences = []

                for value in values:
                    squared_differences.append(
                        (value - mean_value) ** 2
                    )

                variance = (
                    sum(squared_differences) / (len(values) - 1)
                )

                standard_deviations.append(variance ** 0.5)

        cycle_data[column] = standard_deviations

    cycle_volatility = pd.DataFrame(
        cycle_data,
        index=cycle_names
    )

    cycle_volatility.index.name = "Business_Cycle"

    return cycle_volatility


def calculate_cycle_counts(classified):
    """Count valid observations for each return variable by cycle."""
    cycle_names = ["Expansion", "Recession", "Unclassified"]
    cycle_data = {}

    for column in RETURN_COLUMNS:
        counts = []

        for cycle in cycle_names:
            count = 0

            for index in range(len(classified)):
                if classified.loc[index, "Business_Cycle"] == cycle:
                    if not pd.isnull(classified.loc[index, column]):
                        count += 1

            counts.append(count)

        cycle_data[column] = counts

    cycle_counts = pd.DataFrame(
        cycle_data,
        index=cycle_names
    )

    cycle_counts.index.name = "Business_Cycle"

    return cycle_counts


def save_results(data, filename):
    """Save an analysis result as a CSV file."""
    output_path = OUTPUT_FOLDER + "/" + filename
    data.to_csv(output_path, index=True)


def main():
    """Run the complete data analysis."""

    # Load cleaned data
    fx, dollar, nber = load_data()

    print("DATA LOADED")
    print("Exchange Rates:", fx.shape)
    print("Dollar Index:", dollar.shape)
    print("NBER:", nber.shape)

    # Q1: Currency returns and rolling volatility
    fx_returns = calculate_returns(fx, CURRENCIES)
    rolling_volatility = calculate_rolling_volatility(fx_returns)

    print("\nQ1: CURRENCY RETURNS")
    print("\nDaily Return Summary (EUR):")
    print(fx_returns["EUR_Return"].describe())

    print("\nReturn Standard Deviations:")
    print(fx_returns[
        [
            "EUR_Return",
            "GBP_Return",
            "CAD_Return",
            "CNY_Return",
            "JPY_Return"
        ]
    ].describe().loc["std"])

    # Q2: Currency returns and dollar index returns
    dollar_returns = calculate_dollar_returns(dollar)
    merged_returns = merge_returns(fx_returns, dollar_returns)
    correlations = calculate_correlations(merged_returns)

    print("\nQ2: CURRENCY AND DOLLAR INDEX RELATIONSHIP")
    print("\nMerged Dataset Size:", merged_returns.shape)
    print("\nCorrelation Matrix:")
    print(correlations)

    # Q3: Business cycle classification and volatility
    classified = classify_business_cycles(merged_returns, nber)

    cycle_counts = calculate_cycle_counts(classified)
    cycle_volatility = calculate_cycle_volatility(classified)

    print("\nQ3: BUSINESS CYCLE ANALYSIS")
    print("\nValid Observation Counts:")
    print(cycle_counts)

    print("\nVolatility by Business Cycle:")
    print(cycle_volatility)

    # Save results for visualizations
    save_results(fx_returns, "exchange_returns.csv")
    save_results(rolling_volatility, "rolling_volatility.csv")
    save_results(dollar_returns, "dollar_returns.csv")
    save_results(merged_returns, "merged_returns.csv")
    save_results(correlations, "correlation_matrix.csv")
    save_results(classified, "business_cycle_returns.csv")
    save_results(cycle_volatility, "cycle_volatility.csv")
    save_results(cycle_counts, "cycle_counts.csv")
    print()
    print("ANALYSIS COMPLETE")
    print("All analysis results saved to:", OUTPUT_FOLDER)


if __name__ == "__main__":
    main()