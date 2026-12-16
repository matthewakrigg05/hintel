# HM Land Registry ingestion

This package ingests two public HM Land Registry sources:

- The UK House Price Index (HPI), a collection of monthly market datasets.
- Price Paid Data, a transaction-level record of residential property sales.

Accepted source files, JSON manifests, and run logs are stored below
`DATA_PATH`, outside the repository. When Databricks is configured, the raw
tables are loaded under `bronze.land_registry`.

## UK House Price Index

The HPI pipeline checks for the latest available monthly CSV for each
configured dataset. It probes from the current month backwards, up to 24
months, and uses the first available publication. Dataset identifiers and
source filename stems are defined in
[`hpi/config.py`](./hpi/config.py).

Configured datasets:

| Dataset ID | Dataset |
| --- | --- |
| `hpi_uk_full_file` | UK HPI full file |
| `hpi_average_prices` | Average prices |
| `hpi_average_prices_property_type` | Average prices by property type |
| `hpi_sales` | Sales |
| `hpi_cash_mortgage_sales` | Cash and mortgage sales |
| `hpi_first_time_buyer_former_owner_occupied` | First-time buyer and former owner-occupied |
| `hpi_new_and_old` | New and old properties |
| `hpi_indices` | Indices |
| `hpi_indices_seasonally_adjusted` | Seasonally adjusted indices |
| `hpi_average_price_seasonally_adjusted` | Seasonally adjusted average prices |
| `hpi_repossession` | Repossessions |

The datasets are written to correspondingly named tables, for example
`bronze.land_registry.hpi_average_prices`. A rerun that discovers the same
source URL reuses the accepted file.

Run all configured HPI datasets:

```powershell
python -m ingestion.land_registry.hpi.pipeline
```

Reprocess the accepted local files without checking for a newer publication:

```powershell
python -m ingestion.land_registry.hpi.pipeline --no-download
```

## Price Paid Data

Price Paid uses the public annual CSV files published by HM Land Registry.
By default, the pipeline processes years from 2018 through the current year.
The current-year file is refreshed on each download-enabled run; transaction
IDs from the previously accepted snapshot are used to identify newly added
rows. Earlier accepted years are reused when their source URL is unchanged.

The source columns are loaded as strings:

| Column | Description |
| --- | --- |
| `transaction_id` | Unique transaction identifier |
| `price` | Sale price |
| `date_of_transfer` | Transfer date |
| `postcode` | Property postcode |
| `property_type` | Property type code |
| `old_new` | New-build or established-property code |
| `duration` | Tenure code |
| `paon`, `saon` | Primary and secondary addressable-object names |
| `street`, `locality`, `town_city`, `district`, `county` | Address fields |
| `ppd_category_type` | Price Paid Data category |
| `record_status` | Record status |

All years are loaded to `bronze.land_registry.price_paid`. The accepted annual
snapshots remain on disk, including the refreshed current-year snapshot, so a
later run can compare transaction IDs.

Run the pipeline:

```powershell
python -m ingestion.land_registry.price_paid.pipeline
```

Reprocess accepted local files without downloading:

```powershell
python -m ingestion.land_registry.price_paid.pipeline --no-download
```

## Configuration

| Variable | Default | Purpose |
| --- | --- | --- |
| `DATA_PATH` | None | Required root for raw files, manifests, and logs. |
| `LAND_REGISTRY_API_KEY` | None | Optional authorization header for HPI requests. |
| `PRICE_PAID_START_YEAR` | `2018` | First Price Paid year to process. |
| `PRICE_PAID_END_YEAR` | Current year | Last Price Paid year to process. |
| `PRICE_PAID_BASE_URL` | `https://price-paid-data.publicdata.landregistry.gov.uk/pp-2026.csv` | Base URL template; the configured end year is replaced with each requested year. Update it if the provider changes its URL format. |
| `PRICE_PAID_BATCH_ROWS` | `50000` | Price Paid rows per upload batch. |
| `DATABRICKS_RAW_CATALOG` | `bronze` | Catalog for the raw tables. |
| `DATABRICKS_RAW_SCHEMA` | `land_registry` | Schema for the raw tables. |
| `DATABRICKS_RAW_VOLUME_PATH` | `/Volumes/<catalog>/<schema>/files` | Managed Volume used for uploads. |

Databricks loading also requires `DATABRICKS_SERVER_HOSTNAME`,
`DATABRICKS_HTTP_PATH`, and `DATABRICKS_TOKEN`; see the
[ingestion setup guide](../README.md#setup).

## Local files and validation

The HPI pipeline stores one raw file and `manifest.json` per dataset:

```text
<DATA_PATH>\land_registry\hpi\<dataset_id>\raw.csv
<DATA_PATH>\land_registry\hpi\<dataset_id>\manifest.json
<DATA_PATH>\land_registry\hpi\run_log.jsonl
```

Price Paid stores one annual snapshot and manifest per year:

```text
<DATA_PATH>\land_registry\price_paid\price_paid\raw_<year>.csv
<DATA_PATH>\land_registry\price_paid\price_paid\manifest_<year>.json
<DATA_PATH>\land_registry\price_paid\run_log.jsonl
```

Downloads are accepted only after the pipeline can read a header and at least
one data row. A candidate is rejected if it is smaller than the accepted file
or contains fewer rows; the accepted file is replaced only after validation.
Manifests record the source URL, period, columns, row count, file size,
checksum, and acceptance time.

The pipelines add ingestion metadata to raw rows. HPI and Price Paid run
outcomes are written to their local JSON Lines logs and, when Databricks is
configured, to `bronze.audit.ingestion_runs`.