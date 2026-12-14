# hIntel

A housing intelligence platform designed to help people make better decisions when buying or moving home in the UK.

## Overview

hIntel brings together housing market data, local area information, and analytical insights into a single platform. The goal is to reduce the time and uncertainty involved in property research by combining trusted public datasets with clear visualisations and explainable analysis.

Rather than forcing users to visit multiple websites to understand a property or area, hIntel aims to provide an easier way to answer questions such as:

- Is a property priced fairly?
- How has the local market changed over time?
- Are there signs of future price growth or risk?
- What are the costs and characteristics of the surrounding area?
- How does one area compare with another?

## Problem it solves

Buying a home requires a large amount of research across several disconnected sources. Buyers often need to check:

- property listings
- historical sales data
- local price trends
- EPC and energy efficiency information
- transport links
- demographic and census data
- school, crime, and environmental information
- mortgage and affordability considerations

This information exists, but it is fragmented and difficult to interpret. hIntel is intended to aggregate this information and present it in a way that helps users understand value, risk, and opportunity.

## Product vision

The long-term vision is to become a comprehensive housing intelligence platform for the UK market. It will combine:

- public and open housing datasets
- historical market analysis
- location-based comparisons
- machine learning models
- AI-assisted explanations
- clean, actionable reporting for home buyers and investors

The platform is designed to support confident property decisions with data, not guesswork.

## Target users

### Primary users

- First-time buyers
- Home movers

These users typically need a clear, trustworthy summary of a property or area before making a major financial decision.

### Secondary users

- Property investors
- Mortgage advisers
- Estate agents

These groups may use the platform for market comparison, trend analysis, and broader area insights.

## Core goals

hIntel aims to:

- centralise housing and local-area data
- make complex housing information easier to understand
- provide comparable market insights across locations
- highlight whether a property or area appears good value
- support explainable insights rather than black-box outputs
- create a foundation for future AI-powered guidance and recommendations

## MVP scope

The first pass of the project is a browsing-only experience for exploring an
area or postcode. It will not include accounts or features that persist
user-specific data.

Planned MVP features include:

- search by postcode, town, or local authority
- historical house price data
- average property prices by property type
- transaction history where available
- EPC statistics for an area
- transport information
- demographic and census data
- interactive charts and trend visualisations
- map-based area exploration
- REST API for retrieving housing data
- automated data ingestion and updates
- responsive web interface

User accounts, saved properties, saved searches, and alerts are deferred to a
later phase.

## Future phases

### Version 2: Intelligent insights

- property price prediction
- area growth prediction
- area comparison tools
- affordability and mortgage estimates
- similar-property comparisons
- AI-generated summaries
- explainable model outputs

### Version 3: Personalised experience

- user accounts
- favourite locations
- saved properties
- alerts and watchlists
- personalised affordability profiles
- AI-driven recommendations

### Version 4: Commercial platform

- premium reports
- API access for partners
- investor dashboards
- estate agent tooling
- commercial subscriptions and integrations

## Architecture direction

The project is planned around a modern data and AI product stack:

- data ingestion pipelines for public housing and area datasets
- validation and transformation services
- relational data storage for structured market data
- analytics-ready models for querying trends and summaries
- REST API layer for application integration
- interactive frontend for search, charts, and map views
- machine learning and AI layers for forecasting and explanation
- cloud deployment with monitoring and CI/CD workflows

See [PROJECT_STRUCTURE.txt](./PROJECT_STRUCTURE.txt) for the repository map and
the intended flow from source ingestion through the core database, Databricks,
dbt, and the application.

## Python dependencies

From the repository root, install the Python dependencies for ingestion and
the dbt Databricks adapter with:

```powershell
python -m pip install -r requirements.txt
```

The dbt project also has dbt package dependencies; install those with the
`dbt deps` command documented in [the dbt project README](./dbt/h_intel/README.md).

## Land Registry HPI ingestion

The HPI pipeline uses stable dataset IDs and filename stems. The monthly
publication period is discovered automatically by trying the current month and
then earlier months until a CSV is available. Do not add a month to
`dataset_id`; the stable ID keeps the local path and downstream dbt relation
unchanged.

Run the pipeline from the repository root:

```powershell
python -m ingestion.land_registry.hpi.pipeline
```

Set `DATA_PATH` before running. For example, the current raw file for average
prices is stored at:

```text
D:\hIntel_data\land_registry\hpi\hpi_average_prices\raw.csv
```

Each accepted file has a neighbouring `manifest.json` containing its source
URL, publication period, row count, file size, columns, checksum, and accepted
timestamp. A repeated run skips a dataset when the discovered URL matches the
accepted manifest and prints `Already retrieved`.

Candidate files are validated before replacing `raw.csv`. Empty files, files
smaller than the accepted version, and files with fewer rows are rejected. Run
outcomes are appended to:

```text
D:\hIntel_data\land_registry\hpi\run_log.jsonl
```

The log records `success`, `skipped`, and `failed` outcomes. Use
`--no-download` to reprocess the existing raw files without checking the
Land Registry URLs.

When Databricks is configured, the pipeline uploads each dataframe as a
checksum-named CSV to the managed Volume
`/Volumes/<catalog>/<schema>/files/` and bulk-loads it with `COPY INTO`. The
default path follows `DATABRICKS_RAW_CATALOG` and `DATABRICKS_RAW_SCHEMA`.
Raw Delta tables are created under `bronze.land_registry`, for example
`bronze.land_registry.hpi_average_prices`. Set
`DATABRICKS_RAW_VOLUME_PATH` only if the managed Volume uses a different path.
Raw tables preserve source columns as strings; dbt staging models own type
conversion and standardised naming. If a table was created by the earlier
typed SQL writer, set `DATABRICKS_RESET_RAW_TABLES=true` for one run to rebuild
the raw table, then remove the setting.

For durable monitoring, the pipeline also writes audit events to the Delta
table `bronze.audit.ingestion_runs` when Databricks is configured. Set
`DATABRICKS_SERVER_HOSTNAME`, `DATABRICKS_HTTP_PATH`, and `DATABRICKS_TOKEN` in
the runtime environment. Install the dependencies from `requirements.txt`.
The table is created on demand and includes the shared pipeline `run_id`,
dataset, publication period, status, row count, timestamps, and failure text.
Local JSONL logging remains available when Databricks is unavailable.

## England and Wales EPC ingestion

The England and Wales EPC pipeline downloads the provider's full-load CSV ZIP
and streams its members into bounded dataframe batches. Set `EPC_API_TOKEN` to
the bearer token from the Energy Performance of Buildings Data API account.
Set `DATA_PATH` and the Databricks credentials as described above, then run
from the repository root:

```powershell
python -m ingestion.epc.england_wales.fetch_epc
```

The default dataset is domestic. Select non-domestic data using the
`/api/files/non-domestic/csv` endpoint:

```powershell
python -m ingestion.epc.england_wales.fetch_epc --dataset non_domestic
```

This fetch entry point can also be run directly with
`python ingestion\epc\england_wales\fetch_epc.py --dataset non_domestic` from
the repository root.

The ZIP and manifest are stored separately under
`<DATA_PATH>\epc\england_wales\domestic\raw.zip` or
`<DATA_PATH>\epc\england_wales\non_domestic\raw.zip`. Runs skip an unchanged
publication based on the provider's `lastUpdated` value. Use `--no-download`
to reprocess an accepted archive, for example
`python -m ingestion.epc.england_wales.pipeline --dataset non_domestic --no-download`.
Batch size defaults to 50,000 rows and can be changed with `EPC_BATCH_ROWS`.
Existing archives under the previous `<DATA_PATH>\epc\domestic` and
`<DATA_PATH>\epc\non_domestic` paths remain available to no-download runs.

CSV members whose names start with `certificates` and `recommendations` are
loaded separately into `bronze.epc.certificates` and
`bronze.epc.recommendations` for domestic data. Both formats must be present
in that archive. Non-domestic CSV members are loaded into
`bronze.epc.non_domestic`.
Upload files are stored in the managed Volume `/Volumes/bronze/epc/files`.
Set `DATABRICKS_EPC_SCHEMA` to change the schema or
`DATABRICKS_EPC_RAW_VOLUME_PATH` when the EPC Volume uses a custom path. EPC
run outcomes and per-table row counts are appended to
`<DATA_PATH>\epc\england_wales\run_log.jsonl` and the shared
`bronze.audit.ingestion_runs` table.

## Scotland EPC ingestion

The Scotland pipeline downloads the domestic and non-domestic current and
extended-history resources to `<DATA_PATH>\epc\scotland`. The data.gov.scot
downloads are 7z archives, extracted and streamed into the configured EPC
schema in batches. Install dependencies from `requirements.txt`, including
`py7zr`, before running:

```powershell
python -m ingestion.epc.scotland.fetch_epc
```

Run one resource with `--dataset domestic_current`,
`non_domestic_current`, `domestic_extended`, or `non_domestic_extended`.
Use `--no-download` to process accepted archives again, or `--refresh` to
download the resources again. Each resource loads into its own table:
`scotland_domestic_current`, `scotland_non_domestic_current`,
`scotland_domestic_extended`, and `scotland_non_domestic_extended`, avoiding
overwriting or combining the current and extended-history sources. Run logs
are appended to `<DATA_PATH>\epc\scotland\run_log.jsonl`.

## Land Registry Price Paid ingestion

Price Paid uses the annual public CSV files published by HM Land Registry.
The downloader checks each year from 2018 through 2026 and skips a year when
its accepted raw file and manifest are already present. Missing years are
requested from the API and stored at:

```text
D:\hIntel_data\land_registry\price_paid\price_paid\raw_<year>.csv
```

The current-year file is refreshed on every run. Existing transaction IDs are
compared with the refreshed snapshot, and only new transactions are sent to
the Bronze table. The full refreshed snapshot remains on disk for the next
monthly comparison.

Large Price Paid years are uploaded in row batches to keep each Databricks
Volume request bounded. The default is 50,000 rows per batch and can be
changed with `PRICE_PAID_BATCH_ROWS`.

Run it from the repository root:

```powershell
python -m ingestion.land_registry.price_paid.pipeline
```

Use `--no-download` to process the existing annual raw files. Each accepted
file has a year-specific manifest beside it and outcomes are appended to
`D:\hIntel_data\land_registry\price_paid\run_log.jsonl`. Price Paid source
columns are preserved as strings in the raw Bronze table, including the
transaction and property address fields.

## Run all ingestion pipelines

For development, run every current ingestion pipeline sequentially from the
repository root:

```powershell
python -m ingestion.run_all
```

By default, pipelines check for or download source updates. To reprocess only
the accepted local files, use:

```powershell
python -m ingestion.run_all --no-download
```

The runner includes Price Paid, all Land Registry HPI datasets, England and
Wales domestic and non-domestic EPC data, and all four Scottish EPC datasets.
It stops and reports the error if a pipeline fails. Set the required
`DATA_PATH`, source API credentials, and Databricks settings before running.

## Data and insight philosophy

The project prioritises:

- accurate, trustworthy data
- explainable insights over opaque predictions
- user-centric product design
- incremental delivery
- maintainable architecture
- scalability for future growth

## Project status

This repository is currently in the planning and design phase. The project direction is intentionally focused on building a real-world, portfolio-quality platform that demonstrates modern data engineering, analytics, and AI product development in the UK housing space.

## Why this matters

Home-buying decisions are high-stakes and high-friction. Many people struggle to interpret large amounts of fragmented information. hIntel is intended to make that process clearer, faster, and more evidence-based.

The project is not trying to replace estate agents or listing websites. Instead, it aims to provide a more intelligent, more analytical, and more user-friendly layer on top of the housing market data that already exists.
