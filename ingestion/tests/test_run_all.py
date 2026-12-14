import unittest
from unittest.mock import call, patch

from ingestion import run_all
from ingestion.land_registry.hpi import pipeline as hpi_pipeline
from ingestion.land_registry.price_paid import pipeline as price_paid_pipeline


class _Frame:
    attrs = {
        "price_paid_period": "2024",
        "price_paid_download_skipped": False,
        "price_paid_manifest": {},
        "hpi_period": "2024",
        "hpi_download_skipped": False,
        "hpi_manifest": {},
    }
    columns = ["value"]

    def __len__(self) -> int:
        return 2


class RunAllTests(unittest.TestCase):
    def test_run_all_runs_each_pipeline_in_order_with_download_setting(self) -> None:
        with (
            patch("ingestion.run_all.run_price_paid") as run_price_paid,
            patch("ingestion.run_all.run_land_registry_all") as run_land_registry_all,
            patch("ingestion.run_all.run_epc_england_wales") as run_epc_england_wales,
            patch("ingestion.run_all.run_epc_scotland") as run_epc_scotland,
            patch("builtins.print"),
        ):
            run_all.run_all(download=False)

        run_price_paid.assert_called_once_with(download=False)
        run_land_registry_all.assert_called_once_with(download=False)
        self.assertEqual(
            run_epc_england_wales.call_args_list,
            [
                call(download=False, dataset="domestic"),
                call(download=False, dataset="non_domestic"),
            ],
        )
        run_epc_scotland.assert_called_once_with(download=False, dataset="all")

    def test_price_paid_run_returns_row_counts_not_dataframes(self) -> None:
        frame = _Frame()
        with (
            patch.object(price_paid_pipeline, "candidate_years", return_value=[2024]),
            patch.object(price_paid_pipeline, "ingest_dataset", return_value=frame),
            patch.object(price_paid_pipeline, "write_bronze_batches", return_value=7),
            patch.object(price_paid_pipeline, "new_run_id", return_value="run-id"),
            patch.object(price_paid_pipeline, "write_ingestion_event"),
            patch.object(price_paid_pipeline, "append_run_log"),
            patch("builtins.print"),
        ):
            result = price_paid_pipeline.run()

        self.assertEqual(result, {2024: 7})

    def test_hpi_run_returns_row_counts_not_dataframes(self) -> None:
        frame = _Frame()
        with (
            patch.object(
                hpi_pipeline,
                "LAND_REGISTRY_DATASETS",
                [{"dataset_id": "test"}],
            ),
            patch.object(hpi_pipeline, "ingest_dataset", return_value=frame),
            patch.object(hpi_pipeline, "bronze_write", return_value={"row_count": 5}),
            patch.object(hpi_pipeline, "new_run_id", return_value="run-id"),
            patch.object(hpi_pipeline, "write_ingestion_event"),
            patch.object(hpi_pipeline, "append_run_log"),
            patch("builtins.print"),
        ):
            result = hpi_pipeline.run_land_registry_all()

        self.assertEqual(result, {"test": 5})


if __name__ == "__main__":
    unittest.main()
