# Data ingestion

The ingestion package retrieves public housing and area datasets, keeps accepted
source files outside the repository, and loads raw records into Databricks
Bronze tables. The pipelines are designed to be rerun: they retain manifests
and checksums for accepted files, record run outcomes, and expose a
`--no-download` option for processing local copies.

## Source guides

| Source | Contents | Guide |
| --- | --- | --- |
| Energy Performance Certificates (EPC) | England and Wales domestic/non-domestic data and Scottish EPC datasets | [EPC ingestion](./epc/README.md) |
| HM Land Registry | UK House Price Index (HPI) and Price Paid transaction data | [Land Registry ingestion](./land_registry/README.md) |
| Office for National Statistics (ONS) | Candidate datasets and notes for future use; no ONS ingestion pipeline is currently included in the all-pipelines runner | [ONS dataset notes](./ons/README.md) |

## Setup

From the repository root, install the Python dependencies:

```powershell
python -m pip install -r requirements.txt
```

Set `DATA_PATH` to a writable directory for downloaded source files,
manifests, and run logs. Keeping this directory outside the repository avoids
committing large source files. For example, in PowerShell:

```powershell
$env:DATA_PATH = "D:\hIntel_data"
```

The pipelines load environment variables from `.env` when present. Do not put
credentials in source control. Configure the variables for the sources and
destination you intend to run:

| Variable | Used for | Notes |
| --- | --- | --- |
| `DATA_PATH` | All pipelines | Required; root directory for local data and logs. |
| `EPC_API_TOKEN` | England and Wales EPC | Required for the EPC Data API. Scotland's downloads do not use this token. |
| `LAND_REGISTRY_API_KEY` | HPI | Optional authorization header for Land Registry requests. Price Paid does not require it. |
| `DATABRICKS_SERVER_HOSTNAME` | Databricks | Required for uploads when using Databricks. |
| `DATABRICKS_HTTP_PATH` | Databricks | Required for the SQL connection. |
| `DATABRICKS_TOKEN` | Databricks | Required for the SQL connection and Volume uploads. |
| `DATABRICKS_RAW_CATALOG` | Shared raw destination | Defaults to `bronze`. |
| `DATABRICKS_RAW_SCHEMA` | HPI and Price Paid destination | Defaults to `land_registry`. |
| `DATABRICKS_RAW_VOLUME_PATH` | HPI and Price Paid uploads | Defaults to `/Volumes/<raw catalog>/<raw schema>/files`. |
| `DATABRICKS_EPC_SCHEMA` | EPC destination | Defaults to `epc`. |
| `DATABRICKS_EPC_RAW_VOLUME_PATH` | EPC uploads | Defaults to `/Volumes/<raw catalog>/<EPC schema>/files`. |
| `EPC_BATCH_ROWS` | EPC | Rows per upload batch; defaults to `50000`. |
| `PRICE_PAID_START_YEAR` | Price Paid | First year to process; defaults to `2018`. |
| `PRICE_PAID_END_YEAR` | Price Paid | Last year to process; defaults to the current year. |
| `PRICE_PAID_BATCH_ROWS` | Price Paid | Rows per upload batch; defaults to `50000`. |

The Databricks settings are only needed when loading into Databricks. Use the
source guides for each pipeline's exact settings and destination tables.

## Run pipelines

Run all configured ingestion pipelines in sequence from the repository root:

```powershell
python -m ingestion.run_all
```

To reprocess accepted local files without checking the source sites:

```powershell
python -m ingestion.run_all --no-download
```

The combined runner executes Price Paid, HPI, England and Wales domestic EPC,
England and Wales non-domestic EPC, and all four Scottish EPC resources. It
runs sequentially and stops if a pipeline fails. For an individual source,
use the commands in its guide; this makes it easier to rerun or troubleshoot
just that source.

## Data handling and operational notes

- Raw data is stored below `DATA_PATH`, organized by source and dataset.
  Each source guide documents its directory layout.
- Accepted files have JSON manifests with source details, checksums, and
  validation metadata. Downloads are validated before replacing accepted
  files where the pipeline supports candidate-file acceptance.
- Run outcomes are appended as JSON Lines (`run_log.jsonl`) below `DATA_PATH`.
  When Databricks is configured, ingestion events are also written to
  `bronze.audit.ingestion_runs`.
- Raw destination tables are intended as landing tables. Source values are
  generally preserved as strings; standardization and type conversion belong
  in downstream models.
- Do not delete accepted files or manifests if you plan to use `--no-download`.
  Some pipelines also need the accepted manifest to recover the source
  checksum.

## Potential sources to assess

These are research leads, not configured ingestion sources:

- [GetTheData APIs](https://www.getthedata.com/apis): investigate whether
  relevant local amenity or environmental data, such as flood risk, is
  available and suitable for the product.
- Review the [data.gov.uk land and property collection](https://www.data.gov.uk/collections/land-and-property/uk-house-prices)
  for additional land and property datasets or useful reference material.

Before adding a source, verify its coverage, update schedule, licensing,
access method, and how its geography and identifiers can be joined to the
existing housing data.
