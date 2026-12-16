# Energy Performance Certificate (EPC) ingestion

The EPC pipelines retrieve certificate datasets for England and Wales and
Scotland. They keep downloaded archives and manifests under `DATA_PATH`, then
stream CSV records into raw Bronze tables in batches.

## Datasets

### England and Wales

The [EPC Data API](https://epc.opendatacommunities.org/) provides full-load
archives for:

| Dataset | API resource | Bronze table(s) |
| --- | --- | --- |
| Domestic | `/api/files/domestic/csv` | `bronze.epc.certificates` and `bronze.epc.recommendations` |
| Non-domestic | `/api/files/non-domestic/csv` | `bronze.epc.non_domestic` |

The domestic archive must contain both certificate and recommendation CSV
files. Non-domestic CSV files are loaded into the non-domestic table.

### Scotland

The Scottish pipeline retrieves the current and extended-history resources
published on [data.gov.scot](https://www.data.gov.scot/). Each resource has a
separate destination table:

| Resource | Bronze table |
| --- | --- |
| `domestic_current` | `bronze.epc.scotland_domestic_current` |
| `non_domestic_current` | `bronze.epc.scotland_non_domestic_current` |
| `domestic_extended` | `bronze.epc.scotland_domestic_extended` |
| `non_domestic_extended` | `bronze.epc.scotland_non_domestic_extended` |

The downloads are 7z archives. The pipeline extracts CSV files to a temporary
directory and processes them without combining current and extended-history
tables.

## Configuration

All EPC pipelines require `DATA_PATH`. England and Wales also require
`EPC_API_TOKEN`, a bearer token for the EPC Data API. Scottish downloads do
not require this API token.

| Variable | Default | Purpose |
| --- | --- | --- |
| `DATA_PATH` | None | Required root for archives, manifests, and run logs. |
| `EPC_API_TOKEN` | None | Required for England and Wales API access. |
| `DATABRICKS_RAW_CATALOG` | `bronze` | Catalog for EPC raw tables. |
| `DATABRICKS_EPC_SCHEMA` | `epc` | Schema for EPC raw tables. |
| `DATABRICKS_EPC_RAW_VOLUME_PATH` | `/Volumes/<catalog>/<EPC schema>/files` | Managed Volume used for uploaded CSV batches. |
| `EPC_BATCH_ROWS` | `50000` | Number of CSV rows processed per batch. |

When loading into Databricks, configure `DATABRICKS_SERVER_HOSTNAME`,
`DATABRICKS_HTTP_PATH`, and `DATABRICKS_TOKEN` as described in the
[ingestion setup guide](../README.md#setup).

## Run

Run the England and Wales domestic dataset:

```powershell
python -m ingestion.epc.england_wales.fetch_epc
```

Select non-domestic data:

```powershell
python -m ingestion.epc.england_wales.fetch_epc --dataset non_domestic
```

Reprocess an already accepted archive without checking the API:

```powershell
python -m ingestion.epc.england_wales.pipeline --dataset domestic --no-download
```

Run all four Scottish resources:

```powershell
python -m ingestion.epc.scotland.fetch_epc
```

Run one Scottish resource, or reprocess its accepted archive:

```powershell
python -m ingestion.epc.scotland.fetch_epc --dataset domestic_current
python -m ingestion.epc.scotland.pipeline --dataset domestic_current --no-download
```

The Scottish `--dataset` choices are `domestic_current`,
`non_domestic_current`, `domestic_extended`, and `non_domestic_extended`.
`--refresh` forces a new download; it cannot be combined with `--no-download`.

## Local files and run records

Archives, manifests, and JSON Lines run logs are stored outside the repository:

```text
<DATA_PATH>\epc\england_wales\domestic\raw.zip
<DATA_PATH>\epc\england_wales\non_domestic\raw.zip
<DATA_PATH>\epc\england_wales\run_log.jsonl

<DATA_PATH>\epc\scotland\<dataset>\raw.7z
<DATA_PATH>\epc\scotland\run_log.jsonl
```

Each dataset directory also contains `manifest.json`. England and Wales
downloads are skipped when the provider's `lastUpdated` value matches the
accepted manifest. Scotland downloads are skipped when an accepted archive
already exists, unless `--refresh` is used. Keep the archive and manifest
together to support `--no-download` runs and checksum-based ingestion.

Both pipelines add source metadata to the loaded records, including the source
dataset, archive member, archive checksum, and publication period where
available. Run outcomes and row counts are recorded locally and, when
Databricks is configured, in the shared `bronze.audit.ingestion_runs` table.