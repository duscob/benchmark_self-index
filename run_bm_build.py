import argparse
from pathlib import Path
import subprocess

benchmarks = {
    "sr-index": {
        "cmd": "sr-index-prefix/src/sr-index-build/benchmark/sr-index/bm_construct_ri"
    },
    "sr-csa": {
        "cmd": "sr-index-prefix/src/sr-index-build/benchmark/sr-csa/bm_construct_csa"
    }
}


def main():
    # Initialize parser
    parser = argparse.ArgumentParser(
        description="Run benchmarks for indexes construction",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter
    )

    parser.add_argument("-p", "--prefix", default="./build", help="Benchmarks path prefix")
    parser.add_argument("-o", "--output_path", default="./", help="Output path")
    parser.add_argument("collection", help="Collection path")

    args = parser.parse_args()

    process_collection(args.collection, args.output_path, args.prefix)


def process_collection(collection_path, output_path, bm_prefix_path):
    collection_path = Path(collection_path)
    output_path = Path(output_path)
    bm_prefix_path = Path(bm_prefix_path).absolute()

    # Create output directory for the given collection
    collection_name = collection_path.name
    output_path = output_path / collection_name
    output_path.mkdir(parents=True, exist_ok=True)

    # Create symbolic link to data file
    data_path = output_path / "data"
    if not data_path.exists():
        data_path.symlink_to(collection_path / "data")

    # Run each benchmark
    for key, value in benchmarks.items():
        cmd = str(bm_prefix_path / value["cmd"])
        cmd += " --benchmark_counters_tabular=true" \
               " --benchmark_out_format=json" \
               " --benchmark_out=" + collection_name + "-" + key + "-build.json"
        cmd += " --data=./data"

        subprocess.run(cmd, shell=True, cwd=output_path)


if __name__ == "__main__":
    main()
