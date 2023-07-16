import argparse
from pathlib import Path
import json
import subprocess


def main():
    # Parsing args
    parser = argparse.ArgumentParser(
        description="Run benchmarks for indexes construction",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter
    )
    benchmarks_path = Path(__file__).resolve().parent / "benchmarks.json"
    parser.add_argument("-b", "--benchmarks", default=benchmarks_path, help="Path of benchmark configurations")
    parser.add_argument("-p", "--prefix", default="./build", help="Path prefix of benchmark commands")
    parser.add_argument("-o", "--output_path", default="./", help="Output path")
    parser.add_argument("-g", "--group", action="store_true", help="Is a group of collections")
    parser.add_argument("collection", help="Collection path")
    args = parser.parse_args()

    # Reading benchmark configurations
    benchmarks = json.load(open(args.benchmarks))

    collection_path = Path(args.collection)
    if args.group:
        # Processing collections group
        for child in collection_path.iterdir():
            if child.is_dir():
                process_collection(benchmarks, child, args.output_path, args.prefix)
    else:
        # Processing single collection
        process_collection(benchmarks, collection_path, args.output_path, args.prefix)


def esc(code):
    return f'\033[{code}m'


def process_collection(benchmarks, collection_path, output_path, bm_prefix_path):
    collection_path = Path(collection_path).resolve()
    output_path = Path(output_path).resolve()
    bm_prefix_path = Path(bm_prefix_path).resolve()

    # Creating output directory for the given collection
    collection_name = collection_path.name
    output_path = output_path / collection_name

    print(f"{esc('48;5;196;38;5;120')}Collection '{collection_name}'{esc(0)}")

    # Running each benchmark
    for key, value in benchmarks.items():
        print(f"{esc('38;5;69')}Index '{key}{esc(0)}'")

        # Creating output directory for the given collection
        index_output_path = output_path / value.get("index_dir", "")
        index_output_path.mkdir(parents=True, exist_ok=True)

        # Creating symbolic link to data file
        data_path = index_output_path / "data"
        if not data_path.exists():
            data_path.symlink_to(collection_path / "data")

        cmd = str(bm_prefix_path / value["cmd_build"])
        cmd += " --benchmark_counters_tabular=true" \
               " --benchmark_out_format=json" \
               " --benchmark_out=" + collection_name + "-" + key + "-build.json"
        cmd += " --data=./data"
        cmd += " 2>" + key + "_build-error.txt"

        subprocess.run(cmd, shell=True, cwd=index_output_path)


if __name__ == "__main__":
    main()
