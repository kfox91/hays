import argparse

import dlt

from stripe_source import stripe


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--test", action="store_true", help="load one page per resource and start fresh")
    args = parser.parse_args()

    # settings come from .dlt/config.toml, or env vars like DESTINATION_NAME=filesystem
    destination = dlt.config["destination_name"]
    dataset = dlt.config["dataset_name"]

    # initialize pipeline 
    pipeline = dlt.pipeline(pipeline_name="stripe", destination=destination, dataset_name=dataset)

    source = stripe()
    refresh = None

    if args.test:
        # one page of 100 per resource, and drop old tables and watermarks
        source = source.add_limit(1)
        refresh = "drop_sources"

    # print LoadInfo to get some info on the pipeline post-run
    print(pipeline.run(source, refresh=refresh, loader_file_format="parquet"))


if __name__ == "__main__":
    main()


# view data
#dlt pipeline stripe show
#duckdb duckdb.duckdb -c "select * from stripe.charges limit 10"
