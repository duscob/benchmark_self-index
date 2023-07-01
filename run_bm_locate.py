import argparse
from pathlib import Path
import subprocess

benchmarks = {
    "sr-index": {
        "cmd": "sr-index-prefix/src/sr-index-build/benchmark/sr-index/bm_locate_ri"
    },
    "sr-csa": {
        "cmd": "sr-index-prefix/src/sr-index-build/benchmark/sr-csa/bm_locate_csa"
    }
}


def main():
    # Parse args
    parser = argparse.ArgumentParser(
        description="Run benchmarks for locate operation",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter
    )

    parser.add_argument("-p", "--prefix", default="./build", help="Path prefix of benchmark commands")
    parser.add_argument("-o", "--output_path", default="./", help="Output path")
    parser.add_argument("-s", "--set_collection", action="store_true", help="Is a set collection")
    parser.add_argument("-d", "--details", action="store_true", help="Print detailed result")
    parser.add_argument("collection_path", help="Collection path")
    parser.add_argument("index_path", help="Index path")

    args = parser.parse_args()

    collection_path = Path(args.collection_path).absolute()
    index_path = Path(args.index_path).absolute()
    if args.set_collection:
        for child in collection_path.iterdir():
            if child.is_dir():
                process_collection(child, index_path / child.name, args.output_path, args.prefix, args.details)
    else:
        process_collection(collection_path, index_path, args.output_path, args.prefix, args.details)


def process_collection(collection_path, index_path, output_path, bm_prefix_path, details):
    collection_path = Path(collection_path).absolute()
    index_path = Path(index_path).absolute()
    output_path = Path(output_path).absolute()
    bm_prefix_path = Path(bm_prefix_path).absolute()

    # Create output directory for the given collection
    collection_name = collection_path.name
    output_path = output_path / collection_name
    output_path.mkdir(parents=True, exist_ok=True)

    patterns_path = collection_path / "patterns"

    # Run each benchmark
    for key, value in benchmarks.items():
        cmd = str(bm_prefix_path / value["cmd"])
        cmd += " --benchmark_counters_tabular=true" \
               " --benchmark_out_format=json" \
               " --benchmark_out=" + collection_name + "-" + key + "-locate.json"
        cmd += " --data_dir=" + str(index_path)
        cmd += " --patterns=" + str(patterns_path)
        if details:
            cmd += " --print_result"

        subprocess.run(cmd, shell=True, cwd=output_path)


if __name__ == "__main__":
    main()
