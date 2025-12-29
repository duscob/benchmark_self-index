import sys
import logging
import argparse
from pathlib import Path
import json

import matplotlib.pyplot as plt


def main():
    # Parsing args
    parser = argparse.ArgumentParser(
        description="Plot results of benchmarks for locate operation",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter
    )
    script_path = Path(__file__).resolve().parent
    parser.add_argument("-s", "--scatter_cfgs", default=script_path / "plots_scatters.json",
                        help="Scatter plot configs file")
    parser.add_argument("-a", "--axis_cfg", default=script_path / "plots_axis.json", help="Axis plot configs file")
    parser.add_argument("-i", "--indexes_cfgs", default="", help="Indexes plot configs file")
    parser.add_argument("-o", "--output_path", default="./", help="Output path")
    parser.add_argument("-g", "--group", action="store_true", help="Group of collections")
    parser.add_argument("collection_results_path", help="Path of benchmark results")
    args = parser.parse_args()

    # Reading plots configurations
    scatter_cfgs = json.load(open(args.scatter_cfgs))
    axis = json.load(open(args.axis_cfg))
    indexes_cfgs = {}
    if args.indexes_cfgs:
        indexes_cfgs[""] = json.load(open(args.indexes_cfgs))
    else:
        indexes_cfgs[""] = json.load(open(script_path / "plots_indexes.json"))
        indexes_cfgs["all"] = json.load(open(script_path / "plots_indexes_all.json"))
        indexes_cfgs["sri"] = json.load(open(script_path / "plots_indexes_sri.json"))

    collection_results_path = Path(args.collection_results_path).resolve()

    if args.group:
        # Processing collections group
        for child in collection_results_path.iterdir():
            if child.is_dir():
                process_collection_result(child, scatter_cfgs, axis, indexes_cfgs, args)
    else:
        # Processing single collection
        process_collection_result(collection_results_path, scatter_cfgs, axis, indexes_cfgs, args)


def esc(code):
    return f'\033[{code}m'


def process_collection_result(collection_results_path, scatter_cfgs, axis, indexes_cfgs, args):
    output_path = Path(args.output_path).resolve()

    # Creating output directory for the given collection
    collection_name = collection_results_path.name
    print(f"{esc('38;5;120')}Collection '{collection_name}'{esc(0)}")
    output_path = output_path / collection_name
    output_path.mkdir(parents=True, exist_ok=True)

    benchmarks = {"macro": {}, "micro": {}}

    for bm_result_path in collection_results_path.glob('*-locate.json'):
        # print(f"{esc('38;5;69')}Benchmark '{bm_result_path.name}'{esc(0)}")

        try:
            file_benchmarks = json.load(open(bm_result_path))["benchmarks"]
        except Exception as e:
            print(f"{esc('48;5;196;38;5;120')}Failed Benchmark '{bm_result_path.name}'{esc(0)}")
            logging.exception(e)
            continue

        for bm in file_benchmarks:
            if bm.get("aggregate_name", "") != "mean":
                continue

            bm["name_parts"] = bm["name"].split("/")
            bm_name, bm_type = bm["name_parts"][:2]
            benchmarks[bm_type][bm_name] = benchmarks[bm_type].get(bm_name, []) + [bm]

    custom_indexes_cfgs = {}
    if (collection_results_path / "plots_indexes.json").exists():
        custom_indexes_cfgs["custom"] = json.load(open(collection_results_path / "plots_indexes.json"))

    for key, value in {**indexes_cfgs, **custom_indexes_cfgs}.items():
        prefix = f"{key}-" if key else ""
        plot_collection_result(collection_name, benchmarks["macro"], scatter_cfgs, axis, value, f"{prefix}macro", args)
        plot_collection_result(collection_name, benchmarks["micro"], scatter_cfgs, axis, value, f"{prefix}micro", args)


def plot_collection_result(collection, benchmarks, scatter_cfgs, axis, indexes, suffix, args):
    plt.title(collection)

    # Plot primary indexes
    max_x_1, max_y_1 = plot_scatter_index(benchmarks, scatter_cfgs, axis, indexes["primary"], sys.maxsize, sys.maxsize)
    # Plot secondary indexes
    factors = indexes.get("factors", {})
    max_x = max_x_1 * factors.get("max_x", 1.2)
    max_y = max_y_1 * factors.get("max_y", 1.5)
    max_x_2, max_y_2 = plot_scatter_index(benchmarks, scatter_cfgs, axis, indexes["secondary"], max_x, max_y)

    plt.xlim(xmin=0, xmax=min(max_x, max(max_x_1, max_x_2) * 1.1))
    plt.ylim(ymin=0, ymax=min(max_y, max(max_y_1, max_y_2) * 1.1))

    plt.xlabel(axis["x"]["label"])
    plt.ylabel(axis["y"]["label"])

    plt.tight_layout()

    base_filename = f"{args.output_path}/{collection}/{collection}-locate-{suffix}"
    plt.savefig(f"{base_filename}-clean.png")
    plt.savefig(f"{base_filename}-clean.svg")
    plt.legend()
    plt.savefig(f"{base_filename}.png")
    plt.savefig(f"{base_filename}.svg")

    n_cols = len(plt.legend().axes.get_legend().texts)
    n_cols = int(8 if n_cols <= 8 else (n_cols + 1) / 2)
    legend = plt.legend(ncols=n_cols, loc='upper center', bbox_to_anchor=(0.5, -0.1), framealpha=1, frameon=False)
    legend.axes.axis("off")
    plt_legend = legend.figure
    plt_legend.canvas.draw()
    bbox = legend.get_window_extent().transformed(plt_legend.dpi_scale_trans.inverted())
    plt_legend.savefig(f"{base_filename}-leg.png", bbox_inches=bbox)
    plt_legend.savefig(f"{base_filename}-leg.svg", bbox_inches=bbox)

    plt.show()
    plt.clf()


def plot_scatter_index(benchmarks, scatter_cfgs, axis, indexes, max_x, max_y):
    local_max_x = 0
    local_max_y = 0
    for index in indexes:
        if not index["name"] in benchmarks:
            continue

        values = index.get("values", [])
        benchmark = [
            {"x": bm[axis["x"]["field"]] * axis["x"]["factor"], "y": bm[axis["y"]["field"]] * axis["y"]["factor"]}
            for bm in benchmarks[index["name"]] if not values or bm["name_parts"][2] in values]
        if not benchmark or not any(bm["x"] <= max_x and bm["y"] <= max_y for bm in benchmark):
            continue

        scatter_cfg = scatter_cfgs[index["name"]]

        x = [bm["x"] for bm in benchmark]
        local_max_x = max(x + [local_max_x])
        y = [bm["y"] for bm in benchmark]
        local_max_y = max(y + [local_max_y])

        plt.plot(x, y, color='black', linewidth=0.8)

        colors = [0.7]
        n = len(x)
        if n > 1:
            step = 1 / (n - 1)
            colors = [0.0]
            for j in range(n - 1):
                colors.append(colors[j] + step)

        plt.scatter(x, y, c=colors, marker=scatter_cfg["marker"], s=scatter_cfg["marker_size"] / 1.5,
                    cmap=scatter_cfg["cmap"], vmin=-1., vmax=1., alpha=0.7)
        plt.plot([], scatter_cfg["marker"], markersize=9, c=scatter_cfg["legend_color"], label=scatter_cfg["label"])

    return local_max_x, local_max_y


if __name__ == "__main__":
    main()
