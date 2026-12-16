# Architecture Plan

## 1. Architectural Goals

The platform should be designed as a modular, data-driven product that can evolve from an MVP housing insight dashboard into a fuller intelligence platform over time.

Recommended principles:

- keep the first version simple and maintainable
- separate ingestion, transformation, analytics, API, and frontend concerns
- favour open-source tools where possible
- make it easy to swap data sources and ML components later
- support geospatial analysis from the start

---

## 2. Current High-Level Direction

The current direction is to build a data pipeline first, then expose the curated
data through a website:

- Python ingestion jobs collect data from APIs, files, and other sources.
- Airflow orchestrates ingestion and dbt runs. Setting up Airflow is the next
  planned piece of work.
- dbt transforms the ingested data into separate serving and analytics models.
- Serving models are stored in a database and read by the site's backend.
- Analytics models support analysis and model development, helping determine
  what insights the site should display. Results intended for the site should
  be published into serving models.
- The backend language and hosting platform are undecided. C# is one backend
  possibility; JavaScript or TypeScript is likely for the frontend.
- Docker and GitHub Actions are the current direction for development and CI.

### Simple system view

```mermaid
flowchart LR
    A[External Data Sources] --> B[Python Ingestion]
    O[Airflow] -. orchestrates .-> B
    B --> C[Raw Data]
    C --> D[dbt]
    O -. orchestrates .-> D
    D --> E[Serving Models]
    D --> F[Analytics Models]
    E --> G[Database]
    G --> H[Backend API - language undecided]
    H --> I[Website - JavaScript or TypeScript]
    F --> J[Analysis and Model Development]
    J --> E
```

---

## 3. Current Technology Direction and Open Decisions

### 3.1 Core Languages

- Python: ingestion, with additional analytics or model code only where needed.
- SQL: dbt transformations and querying.
- JavaScript or TypeScript: likely frontend language; framework not chosen.
- Backend language: undecided; C# is being considered.

### 3.2 Decisions to Make Later

- Database and raw-data storage: PostgreSQL/PostGIS is a candidate, not a
  confirmed choice.
- Backend framework and API implementation.
- Frontend framework.
- Hosting provider and deployment topology.

---

## 4. Ingestion Layer Design

This layer is responsible for collecting data from multiple sources and turning it into something usable.

### Likely responsibilities

- fetch data from public APIs
- download CSV/JSON/ZIP files
- normalize and validate incoming data
- manage schedules and retries
- track source freshness and data quality

### Suggested implementation

- Python scripts for extraction
- requests or httpx for API calls
- BeautifulSoup or lxml for scraping where necessary
- preserve source data in a raw layer; the storage format and provider are not
  yet decided
- use dbt for repeatable SQL transformations after ingestion

### Orchestration

- Airflow is the planned orchestrator for scheduling and coordinating
  ingestion and dbt runs.
- Airflow can manage task dependencies, retries, and run status.

### Recommended initial approach

Build Python ingestion tasks and orchestrate them with Airflow, then use dbt
to create the curated serving and analytics models.

---

## 5. Modelling and Analytics Layer

This layer turns raw data into analytic tables, summaries, and machine learning features.

### Responsibilities

- dbt owns the repeatable SQL transformations that create serving and analytics
  models.
- Analytics and machine-learning code can be added when there is a specific
  question or product need to answer.
- The database and any additional analytics tooling remain open decisions.

### Likely data model approach

Organise the pipeline around raw inputs and two distinct dbt outputs:

1. Raw (bronze) layer
   - source data exactly as received
   - preserved for auditability

2. Staging (silver) layer
   - cleaned and standardised records
   - consistent column names and types

3. Serving (gold_serving) models
   - database tables or views consumed by the backend and website
   - only include fields and metrics needed by product features

4. Analytics models (gold_analytics)
   - datasets for exploration, analysis, and model development
   - support decisions about which metrics and insights to expose on the site

### Initial approach

Start with useful, explainable descriptive analytics. Add predictive models
only when data quality and a clear product use case justify them. If analysis
or a model produces a result the site should show, publish that result into the
serving models.

---

## 6. API Layer Design

The API should provide structured access to the website and future clients.

### Suggested API responsibilities

- area search by postcode, town, or local authority
- area summary responses
- chart data for trends and comparisons
- property metrics and market statistics
- comparison endpoints for multiple areas

### Implementation status

The API framework and backend language have not been chosen. C# is a
possibility; FastAPI is another option if the backend is implemented in Python.
The backend should read the serving models rather than expose analytics
work-in-progress directly to the website.

### API shape

Example endpoints:

- GET /health
- GET /areas/search?q=postcode-or-town
- GET /areas/{id}/summary
- GET /areas/{id}/history
- GET /compare?areas=area1,area2,area3

### API options

- REST API: best fit for this project
- GraphQL: useful only if the frontend becomes very complex

REST with simple, documented JSON responses is a reasonable starting point;
the API style is not yet a final decision.

---

## 7. Website / Frontend Design

The website should be focused on clear discovery and insight, not just raw data.

### Suggested frontend experience

- search bar for postcode, town, or local authority
- area overview page with key metrics
- charts for price trends and local context
- map-based exploration of areas
- comparison view for multiple locations
- clear explanation of why a location is strong or weak

### Implementation status

JavaScript or TypeScript is likely for the frontend. The framework and UI,
charting, and mapping libraries have not been chosen.

### Website options

#### Option 1: Dashboard-first website

Best for MVP.

- simple landing page
- search-driven area pages
- charts and summaries
- public browsing without authentication

#### Option 2: Data-rich exploration platform

Better for growth.

- advanced filters
- compare multiple locations
- saved searches in a later personalised phase
- richer map interactions

#### Option 3: AI-assisted experience

Later-phase enhancement.

- chatbot-style assistant
- conversational questions about areas
- AI-generated summaries

Start with the smallest set of pages needed to present useful area insights.
The exact experience should follow the data and product questions that the
analytics work validates.

---

## 8. Database and Geospatial Design

Because this project is about places and areas, geospatial support should be considered from the start.

### Database candidate

PostgreSQL + PostGIS is a candidate, not a confirmed selection.

### Why this is a good fit

- supports geospatial queries well
- handles structured analytics efficiently
- works with Python data workflows and many backend options
- easy to evolve into a more complex analytical platform

### Datasets to Model

- area boundaries
- postcode-to-area mappings
- property price history
- demographic or census summaries
- transport and connectivity metrics
- EPC or energy-related datasets

---

## 9. Deployment and Operations

Hosting has not been decided. Keep the deployment setup portable while the
hosting choice remains open.

### Current direction

- Docker for consistent local development and packaging.
- GitHub Actions for CI; deployment automation can follow once hosting is
  selected.
- Add basic logging and visibility into failed ingestion and dbt runs.

### Operational concerns to plan for

- data freshness monitoring
- source failure handling
- schema change detection
- API uptime and latency
- data quality checks

---

## 10. Current MVP Direction

- Python ingestion, orchestrated by Airflow.
- dbt models split into serving and analytics outputs.
- A database for serving models; PostgreSQL/PostGIS remains a candidate.
- An API backend, with C# under consideration and the final choice open.
- A JavaScript or TypeScript frontend, with framework undecided.
- Docker and GitHub Actions for development and CI.
- Hosting provider undecided.

---

## 11. Evolution Path

### Phase 1: MVP

- implement Python ingestion for a small number of sources
- set up Airflow orchestration (the next planned work)
- use dbt to build initial serving and analytics models
- choose the database and implement the API and frontend needed for the first
  useful site features
- use Docker and GitHub Actions for local consistency and CI
- defer the hosting decision until deployment requirements are clearer

### Phase 2: Analytics maturity

- scheduled pipelines
- better data quality checks
- richer geospatial analysis
- improved dashboards

### Phase 3: Intelligence layer

- predictive models
- AI-generated explanations
- recommendations and personalisation
