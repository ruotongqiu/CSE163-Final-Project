
import pandas as pd

from data_cleaning import clean_exchange_rates
from analysis import ( calculate_returns, calculate_rolling_volatility,
                        classify_business_cycles)


def test_clean_exchange_rates():
    """
    Tests exchange rate cleaning.
    """
    data = pd.DataFrame({
        "Time Period": ["2000-01-03", None],
        "RXI$US_N.B.EU": [1.2, 1.3],
        "RXI$US_N.B.UK": [1.5, 1.6],
        "RXI_N.B.CA": [1.25, 1.26],
        "RXI_N.B.CH": [7.0, 7.1],
        "RXI_N.B.JA": [110.0, 111.0]
    })

    cleaned = clean_exchange_rates(data)

    assert len(cleaned) == 1
    assert list(cleaned.columns) == [
        "DATE", "EUR", "GBP", "CAD", "CNY", "JPY"
    ]
    assert cleaned.loc[0, "EUR"] == 1.2
    assert abs(cleaned.loc[0, "CAD"] - 0.8) < 0.0001


def test_calculate_returns():
    """
    Tests daily percentage return calculations.
    """
    data = pd.DataFrame({
        "DATE": ["2024-01-01", "2024-01-02", "2024-01-03"],
        "EUR": [100, 110, 99],
        "GBP": [100, 110, 99],
        "CAD": [100, 110, 99],
        "CNY": [100, 110, 99],
        "JPY": [100, 110, 99]
    })

    returns = calculate_returns(data,
        ["EUR", "GBP", "CAD", "CNY", "JPY"])

    assert pd.isnull(returns.loc[0, "EUR_Return"])
    assert abs(returns.loc[1, "EUR_Return"] - 0.1) < 0.0001
    assert abs(returns.loc[2, "EUR_Return"] - (-0.1)) < 0.0001


def test_calculate_rolling_volatility():
    """
    Tests the 30-observation rolling volatility calculation.
    """
    data = {
        "DATE": [],
        "EUR_Return": [],
        "GBP_Return": [],
        "CAD_Return": [],
        "CNY_Return": [],
        "JPY_Return": []
    }

    for index in range(30):
        data["DATE"].append("2024-01-01")
        data["EUR_Return"].append(0.01)
        data["GBP_Return"].append(0.01)
        data["CAD_Return"].append(0.01)
        data["CNY_Return"].append(0.01)
        data["JPY_Return"].append(0.01)

    returns = pd.DataFrame(data)
    volatility = calculate_rolling_volatility(returns)

    assert pd.isnull(volatility.loc[28, "EUR_Volatility"])
    assert abs(volatility.loc[29, "EUR_Volatility"]) < 0.0001


def test_classify_business_cycles():
    """
    Tests NBER business cycle classification.
    """
    data = pd.DataFrame({
        "DATE": [
            "2020-01-01",
            "2020-02-01",
            "2020-04-01",
            "2020-05-01"
        ],
        "EUR_Return": [0.01, 0.02, 0.03, 0.04],
        "GBP_Return": [0.01, 0.02, 0.03, 0.04],
        "CAD_Return": [0.01, 0.02, 0.03, 0.04],
        "CNY_Return": [0.01, 0.02, 0.03, 0.04],
        "JPY_Return": [0.01, 0.02, 0.03, 0.04],
        "Dollar_Index_Return": [0.01, 0.02, 0.03, 0.04]
    })

    nber = pd.DataFrame({
        "Peak_Month": ["2020-02-01"],
        "Trough_Month": ["2020-04-01"]
    })

    classified = classify_business_cycles(data, nber)

    assert classified.loc[0, "Business_Cycle"] == "Expansion"
    assert classified.loc[1, "Business_Cycle"] == "Recession"
    assert classified.loc[2, "Business_Cycle"] == "Recession"
    assert classified.loc[3, "Business_Cycle"] == "Unclassified"


def main():
    test_clean_exchange_rates()
    print("Test 1 passed: Exchange rate cleaning")

    test_calculate_returns()
    print("Test 2 passed: Daily returns")

    test_calculate_rolling_volatility()
    print("Test 3 passed: Rolling volatility")

    test_classify_business_cycles()
    print("Test 4 passed: Business cycle classification")
    print()
    print("All tests passed!")


if __name__ == "__main__":
    main()