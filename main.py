"""
Runs the complete exchange rate analysis project.
"""

import data_cleaning
import analysis
import visualization


def main():
    """
    Run data cleaning, analysis, and visualization.
    """

    print("STEP 1: DATA CLEANING")
    data_cleaning.main()

    print("\nSTEP 2: DATA ANALYSIS")
    analysis.main()

    print("\nSTEP 3: DATA VISUALIZATION")
    visualization.main()

    print("\nPROJECT COMPLETED!")


if __name__ == "__main__":
    main()
