import sys

import matplotlib.pyplot as plt
import seaborn as sns

import numpy as np

import pandas as pd
from scipy import stats

if __name__ == "__main__":
    # Count the arguments
    arguments = len(sys.argv) - 1

    if arguments < 3:
        print("The script must be called with: "
              "file of patterns and counts"
              "number of patterns"
              "new file of filtered patterns")
        exit()

    filename_patterns = sys.argv[1]
    n_patterns = int(sys.argv[2])
    filename_filtered_patterns = sys.argv[3]
    patterns = pd.read_csv(filename_patterns, delimiter=',', encoding='utf-8')

    pattern_df = pd.DataFrame(patterns)
    pattern_df.columns = ['pattern', 'c']
    print("Patterns Description:")
    print(pattern_df.describe())

    count_df = pd.DataFrame(pattern_df.c)
    count_df.columns = ['c']

    # pattern_df.c.hist(bins=100)
    # plt.show()
    # sns.boxplot(x=patterns['count'])
    # plt.show()

    z = np.abs(stats.zscore(count_df))
    # print(np.where(z > 3))
    z_pattern = count_df[(z < 3).all(axis=1)]
    print("\nZScore Description:")
    print(z_pattern.describe())

    Q1 = pattern_df.c.quantile(0.25)
    Q3 = pattern_df.c.quantile(0.75)
    IQR = Q3 - Q1
    lower_bound = Q1 - 1.5 * IQR
    upper_bound = Q3 + 1.5 * IQR

    IQR_pattern = count_df[~((count_df < lower_bound) | (count_df > upper_bound)).any(axis=1)]
    print("\nIQR Description:")
    print(IQR_pattern.describe())
    print("Highest allowed: ", lower_bound)
    print("Lowest allowed: ", upper_bound)

    filtered_patterns_idx = IQR_pattern.sample(n_patterns)
    print("\nFiltered Patterns Description:")
    print(filtered_patterns_idx.describe())

    np.savetxt(filename_filtered_patterns, pattern_df.pattern[sorted(filtered_patterns_idx.index)], fmt="%s")
