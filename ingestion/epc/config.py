import os

from dotenv import load_dotenv

from ingestion.destinations.databricks.databricks import RAW_CATALOG

load_dotenv()

EPC_SCHEMA = os.getenv("DATABRICKS_EPC_SCHEMA", "epc")
EPC_BATCH_ROWS = int(os.getenv("EPC_BATCH_ROWS", "50000"))
EPC_VOLUME_PATH = os.getenv(
    "DATABRICKS_EPC_RAW_VOLUME_PATH",
    f"/Volumes/{RAW_CATALOG}/{EPC_SCHEMA}/files",
)
