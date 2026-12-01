"""Development entry point for running every ingestion pipeline sequentially."""

import argparse

from ingestion.epc.england_wales.pipeline import run as run_epc_england_wales
from ingestion.epc.scotland.pipeline import run as run_epc_scotland
from ingestion.land_registry.hpi.pipeline import run_land_registry_all
from ingestion.land_registry.price_paid.pipeline import run as run_price_paid


def run_all(download: bool = True) -> None:
    """Run each configured ingestion pipeline in sequence."""
    print("=== Land Registry Price Paid ===")
    run_price_paid(download=download)

    print("=== Land Registry HPI ===")
    run_land_registry_all(download=download)

    print("=== England and Wales EPC domestic ===")
    run_epc_england_wales(download=download, dataset="domestic")

    print("=== England and Wales EPC non-domestic ===")
    run_epc_england_wales(download=download, dataset="non_domestic")

    print("=== Scotland EPC ===")
    run_epc_scotland(download=download, dataset="all")


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Run all ingestion pipelines sequentially."
    )
    parser.add_argument(
        "--no-download",
        action="store_true",
        help="Reprocess accepted local source files without downloading updates.",
    )
    args = parser.parse_args()
    run_all(download=not args.no_download)


if __name__ == "__main__":
    main()
