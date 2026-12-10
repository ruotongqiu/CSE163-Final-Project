import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt


DATA_FOLDER = "data_processed"
OUTPUT_FOLDER = "figures"

FX_FILE = DATA_FOLDER + "/exchange_rates_clean.csv"
DOLLAR_FILE = DATA_FOLDER + "/dollar_index_clean.csv"
NBER_FILE = DATA_FOLDER + "/nber_recessions_clean.csv"
VOLATILITY_FILE = DATA_FOLDER + "/rolling_volatility.csv"
MERGED_FILE = DATA_FOLDER + "/merged_returns.csv"
CYCLE_VOLATILITY_FILE = DATA_FOLDER + "/cycle_volatility.csv"

CURRENCIES = ["EUR", "GBP", "CAD", "CNY", "JPY"]

RETURN_COLUMNS = ["EUR_Return", "GBP_Return",
    "CAD_Return", "CNY_Return", "JPY_Return"]


def load_data():
    """
    Loads the datasets needed for the visualizations.
    """
    fx = pd.read_csv(FX_FILE)
    dollar = pd.read_csv(DOLLAR_FILE)
    nber = pd.read_csv(NBER_FILE)
    volatility = pd.read_csv(VOLATILITY_FILE)
    merged = pd.read_csv(MERGED_FILE)
    cycle_volatility = pd.read_csv(CYCLE_VOLATILITY_FILE)
    return fx, dollar, nber, volatility, merged, cycle_volatility


def save_figure(filename):
    """
    Saves and closes the current figure.
    """
    plt.savefig(
        OUTPUT_FOLDER + "/" + filename,
        bbox_inches="tight"
    )
    plt.close()


def make_long_data(data, columns, value_name):
    """
    Creates long-format data
    """
    dates = []
    observations = []
    categories = []
    values = []

    for column in columns:
        for index in range(len(data)):
            dates.append(data.loc[index, "DATE"])
            observations.append(index)
            categories.append(column)
            values.append(data.loc[index, column])

    result = pd.DataFrame({
        "DATE": dates,
        "Observation": observations,
        "Category": categories,
        value_name: values
    })

    return result


def set_date_ticks(data):
    """
    Displaies a date label for every 500 observations.
    """
    ticks = []
    labels = []

    for index in range(0, len(data), 500):
        ticks.append(index)
        labels.append(data.loc[index, "DATE"])

    plt.xticks(ticks, labels, rotation=45)


def plot_exchange_rates(fx):
    """
    Plots historical exchange rates for five currencies.
    """
    data = make_long_data(fx, CURRENCIES, "Exchange_Rate")

    sns.relplot(x="Observation", y="Exchange_Rate",
        hue="Category", kind="line", data=data)

    plt.title("Historical Exchange Rates of Five Currencies")
    plt.xlabel("Date")
    plt.ylabel("Exchange Rate")
    save_figure("figure1_exchange_rates.png")


def plot_rolling_volatility(volatility):
    """
    Plots rolling volatility for five currencies.
    """
    volatility_columns = [
        "EUR_Volatility",
        "GBP_Volatility",
        "CAD_Volatility",
        "CNY_Volatility",
        "JPY_Volatility"
    ]

    data = make_long_data(volatility, volatility_columns, "Volatility")
    data = data.dropna()

    sns.relplot(x="Observation", y="Volatility",
            hue="Category", kind="line", data=data)

    plt.title("Rolling Volatility of Five Currencies")
    plt.xlabel("Date")
    plt.ylabel("30-Observation Rolling Volatility")
    save_figure("figure2_rolling_volatility.png")


def plot_dollar_index(dollar):
    """
    Plots the historical broad dollar index.
    """
    observations = []

    for index in range(len(dollar)):
        observations.append(index)

    plot_data = pd.DataFrame({"Observation": observations,
        "Broad_Dollar_Index": dollar["Broad_Dollar_Index"]})

    sns.relplot(
        x="Observation",
        y="Broad_Dollar_Index",
        kind="line",
        data=plot_data
    )

    plt.title("Historical Broad Dollar Index")
    plt.xlabel("Date")
    plt.ylabel("Broad Dollar Index")

    save_figure("figure3_dollar_index.png")


def plot_currency_dollar_relationship(merged):
    """
    Plots currency returns against dollar index returns.
    """
    currencies = []
    currency_returns = []
    dollar_returns = []

    for currency in RETURN_COLUMNS:
        for index in range(len(merged)):
            currencies.append(currency)
            currency_returns.append(merged.loc[index, currency])
            dollar_returns.append(merged.loc[index, "Dollar_Index_Return"])

    data = pd.DataFrame({ "Currency": currencies, "Currency_Return": currency_returns,
                         "Dollar_Index_Return": dollar_returns})
    data = data.dropna()

    sns.relplot(x="Dollar_Index_Return", y="Currency_Return",
        hue="Currency", kind="scatter", data=data)

    plt.title("Currency Returns vs. Dollar Index Returns")
    plt.xlabel("Daily Dollar Index Return")
    plt.ylabel("Daily Currency Return")
    save_figure("figure4_currency_dollar.png")


def calculate_recession_duration(nber):
    """
    Calculates recession duration in each month.
    """
    years = []
    durations = []

    for index in range(len(nber)):
        peak = nber.loc[index, "Peak_Month"]
        trough = nber.loc[index, "Trough_Month"]

        peak_year = int(peak[0:4])
        peak_month = int(peak[5:7])

        trough_year = int(trough[0:4])
        trough_month = int(trough[5:7])

        duration = ((trough_year - peak_year) * 12
            + trough_month - peak_month + 1)

        years.append(peak[0:4])
        durations.append(duration)

    data = pd.DataFrame({"Recession_Year": years,
        "Duration_Months": durations})

    return data


def plot_business_cycle_durations(nber):
    """
    Plots the duration of NBER recessions.
    """
    data = calculate_recession_duration(nber)

    sns.catplot(x="Recession_Year",
        y="Duration_Months", kind="bar", data=data)

    plt.title("Duration of U.S. Recessions")
    plt.xlabel("Recession Starting Year")
    plt.ylabel("Duration (Months)")
    plt.xticks(rotation=90)
    save_figure("figure5_recession_durations.png")


def plot_cycle_volatility(cycle_volatility):
    """
    Compares volatility during recessions and expansions.
    """
    data = cycle_volatility.reset_index()

    variables = [
        "EUR_Return",
        "GBP_Return",
        "CAD_Return",
        "CNY_Return",
        "JPY_Return",
        "Dollar_Index_Return"
    ]

    cycles = []
    names = []
    values = []
    for variable in variables:
        for index in range(len(data)):
            cycles.append(data.loc[index, "Business_Cycle"])
            names.append(variable)
            values.append(data.loc[index, variable])

    plot_data = pd.DataFrame({
        "Business_Cycle": cycles,
        "Variable": names,
        "Volatility": values
    })

    sns.catplot(
        x="Business_Cycle",
        y="Volatility",
        hue="Variable",
        kind="bar",
        data=plot_data
    )

    plt.title("Volatility During Recessions and Expansions")
    plt.xlabel("Business Cycle")
    plt.ylabel("Standard Deviation of Daily Returns")

    save_figure("figure6_cycle_volatility.png")


def main():
    """
    Generates and saves all six figures.
    """

    (
        fx,
        dollar,
        nber,
        volatility,
        merged,
        cycle_volatility
    ) = load_data()

    plot_exchange_rates(fx)
    print("Figure 1 saved.")

    plot_rolling_volatility(volatility)
    print("Figure 2 saved.")

    plot_dollar_index(dollar)
    print("Figure 3 saved.")

    plot_currency_dollar_relationship(merged)
    print("Figure 4 saved.")

    plot_business_cycle_durations(nber)
    print("Figure 5 saved.")

    plot_cycle_volatility(cycle_volatility)
    print("Figure 6 saved.")
    print()
    print("All six visualizations completed!")
    print("Figures saved in:", OUTPUT_FOLDER)


if __name__ == "__main__":
    main()