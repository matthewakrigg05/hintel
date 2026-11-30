import unittest
from unittest.mock import call, patch

from ingestion import run_all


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


if __name__ == "__main__":
    unittest.main()
