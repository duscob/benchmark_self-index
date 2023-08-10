import sys
import argparse
from pathlib import Path
import json
import subprocess

import numpy as np
import pandas as pd

import matplotlib.pyplot as plt
import seaborn as sns
import warnings


def main():
    # Parsing args
    parser = argparse.ArgumentParser(
        description="Clean patterns for locate operation",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter
    )
    benchmarks_path = Path(__file__).resolve().parent / "benchmarks.json"
    parser.add_argument("-b", "--benchmarks", default=benchmarks_path, help="Path of benchmark configurations")
    parser.add_argument("-p", "--prefix", default="./build", help="Path prefix of benchmark commands")
    parser.add_argument("-o", "--output_path", default="./", help="Output path")
    parser.add_argument("-n", "--n_patterns", default=sys.maxsize, type=int, help="Number of patterns")
    parser.add_argument("-g", "--group", action="store_true", help="Group of collections")
    # parser.add_argument("-s", "--stats", action="store_true", help="Report statistics (mean, median, ...)")
    parser.add_argument("-d", "--distribution", action="store_true", help="Plot distribution")
    parser.add_argument("collection_path", help="Collection path")
    parser.add_argument("index_path", help="Index path")
    args = parser.parse_args()

    # Reading benchmark configurations
    benchmarks = json.load(open(args.benchmarks))

    collection_path = Path(args.collection_path).resolve()
    index_path = Path(args.index_path).resolve()
    if args.group:
        # Processing collections group
        for child in collection_path.iterdir():
            if child.is_dir():
                process_collection(benchmarks, child, index_path / child.name, args)
    else:
        # Processing single collection
        process_collection(benchmarks, collection_path, index_path, args)


def esc(code):
    return f'\033[{code}m'


def process_collection(global_benchmarks, collection_path, index_path, args):
    collection_path = Path(collection_path).resolve()
    index_path = Path(index_path).resolve()
    output_path = Path(args.output_path).resolve()
    bm_prefix_path = Path(args.prefix).resolve()

    # Creating output directory for the given collection
    collection_name = collection_path.name
    print(f"{esc('48;5;196;38;5;120')}Collection '{collection_name}'{esc(0)}")
    output_path = output_path / collection_name
    output_path.mkdir(parents=True, exist_ok=True)

    patterns_path = collection_path / "patterns"

    local_benchmarks_path = collection_path / Path(args.benchmarks).resolve().name
    benchmarks = global_benchmarks if not local_benchmarks_path.exists() else json.load(open(local_benchmarks_path))

    # Running count benchmark
    count_result_path = output_path / "result-count-R-Index.csv"
    if not count_result_path.exists():
        key = "sr-index"
        value = benchmarks[key]
        print(f"{esc('38;5;69')}Index '{key}'{esc(0)}")

        cmd = str(bm_prefix_path / value["cmd_count"])
        cmd += " --benchmark_counters_tabular=true" \
               " --benchmark_out_format=json" \
               " --benchmark_out=" + collection_name + "-" + key + "-count.json"
        cmd += " --data_dir=" + str(index_path / value.get("index_dir", ""))
        cmd += " --patterns=" + str(patterns_path)
        cmd += " --print_result"
        cmd += " --benchmark_filter=Print"
        cmd += " 2>" + key + "_count-error.txt"

        subprocess.run(cmd, shell=True, cwd=output_path)

    clean_patterns(count_result_path, output_path, args)


def clean_patterns(count_result_path, output_path, args):
    count_results = pd.read_csv(count_result_path, delimiter=',', encoding='utf-8')

    df_all = pd.DataFrame(count_results)
    df_all.columns = ["pattern", "count", "range_start", "range_end"]
    print("Patterns Description:")
    print(df_all.describe())

    # Plot distributions
    if args.distribution:
        warnings.filterwarnings("ignore")
        plt.figure(figsize=(16, 5))
        # plt.tight_layout()
        sns.distplot(df_all["count"])
        plt.savefig(f"{output_path}/distplot-1.png")
        sns.displot(data=df_all, x="count", kde=True)
        plt.savefig(f"{output_path}/displot-1.png")
        sns.displot(data=df_all, x="count", kind="kde")
        plt.savefig(f"{output_path}/displot-2.png")
        sns.histplot(data=df_all, x="count", kde=True)
        plt.savefig(f"{output_path}/histplot-1.png")

    df_count = pd.DataFrame(df_all["count"])
    df_count.columns = ['count']

    # Z-Score (normal distribution)
    zscore_lower_bound = max(1, df_all["count"].mean() - 3 * df_all["count"].std())
    zscore_upper_bound = df_all["count"].mean() + 3 * df_all["count"].std()
    remove_outliers("Z-Score", df_count, zscore_lower_bound, zscore_upper_bound, df_all, output_path, args)

    # IQR (skewed distribution)
    q1 = df_all["count"].quantile(0.25)
    q3 = df_all["count"].quantile(0.75)
    iqr = q3 - q1
    iqr_lower_bound = max(1, q1 - 1.5 * iqr)
    iqr_upper_bound = q3 + 1.5 * iqr
    remove_outliers("IQR", df_count, iqr_lower_bound, iqr_upper_bound, df_all, output_path, args)


def remove_outliers(measure_name, count_df, lower_bound, upper_bound, df_all, output_path, args):
    filtered_list = count_df[~((count_df < lower_bound) | (count_df > upper_bound)).any(axis=1)]
    print(f"\n{measure_name} Description:")
    print(filtered_list.describe())
    print(f"{measure_name} lowest allowed:", lower_bound)
    print(f"{measure_name} highest allowed:", upper_bound)

    n_patterns = min(args.n_patterns, len(filtered_list))
    filtered_patterns_idx = filtered_list.sample(n_patterns)
    np.savetxt(output_path / f"patterns-{measure_name}", df_all.pattern[sorted(filtered_patterns_idx.index)], fmt="%s")


if __name__ == "__main__":
    main()
