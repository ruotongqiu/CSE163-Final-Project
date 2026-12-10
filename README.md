Exchange Rate Analysis

Project Description
This project analyzes historical exchange rates, the U.S. Broad Dollar Index, and U.S. business cycles.
The project focuses on three questions:
Q1.How does exchange rate volatility differ among five major currencies?
Q2.How are currency returns related to each other and to the Broad Dollar Index?
Q3.How does exchange rate volatility differ between recessions and expansions?

Files
main.py: Runs the complete project.
data_cleaning.py: Loads and cleans the raw datasets.
analysis.py: Calculates daily returns, rolling volatility, correlations, and business cycle statistics.
visualization.py: Creates and saves six figures
test_project.py: Tests the main functions in the project.

Data
Place the following three CSV files in the data_raw folder:
FRB_H10.csv
FRB_dollar_index.csv
business_cycle.csv
These datasets contain exchange rates, the Broad Dollar Index, and NBER business cycle information.

Requirements
The project uses Python and the following libraries:
pandas, matplotlib, and seaborn

Install the required libraries using:
pip install pandas matplotlib seaborn

How to Run
Make sure the following folders exist in the project directory:
data_raw
data_processed
figures

To run the complete project, open a terminal in the project directory and run:
python main.py

This runs the following steps in order:
Loads and cleans the raw datasets.
Calculates returns, volatility, correlations, and business cycle statistics.
Generates six figures.
The processed data files are saved in data_processed, and the figures are saved in figures.
To run the tests separately, use:
python test_project.py

Results
The project produces CSV files containing the analysis results and six figures showing historical exchange rates, rolling volatility, dollar index movements, currency relationships, recession durations, and volatility across business cycles.