# edr_vnext_to_staging.py
from data_pf_etl.common.logger import get_logger
from data_pf_etl.common.spark_manager import get_session
from data_pf_etl.processors.edr.edr_processor import ensure_rclone, build_env
import subprocess
import os
from pyspark.dbutils import DBUtils

def main():
    APP_NAME = "EDR Bronze Job"
    logger = get_logger(APP_NAME)
    spark = get_session(APP_NAME)
    dbutils = DBUtils(spark)

    CATALOG_NAME = "dgt_us_dev"
    SCHEMA_NAME = "bronze_edr"
    SOURCE_SYSTEM = "vnext_blob_storage"

    STAGING_PATH = (
        f"/Volumes/{CATALOG_NAME}/{SCHEMA_NAME}/landing_data/{SOURCE_SYSTEM}"
    )

    creds = {            
        "TENANT_ID": dbutils.secrets.get(scope="azure_creds", key="tenant-id"),
        "CLIENT_ID": dbutils.secrets.get(scope="azure_creds", key="client-id"),
        "CLIENT_SECRET": dbutils.secrets.get(scope="azure_creds", key="client-secret"),
        "CONTAINER_NAME": "adstatushdmap",
        "STORAGE_ACCOUNT_NAME": "stgushdmapsaadstatus"
    }

    SECRET_SCOPE = "xn3-dpf-stg-vnext-bs"

    rclone = ensure_rclone()

    os.makedirs(STAGING_PATH, exist_ok=True)

    cmd = [
        rclone,
        "copy",
        f"myblob:{creds["CONTAINER_NAME"]}",
        STAGING_PATH,
        "--include",
        "*.zip",
        "--transfers", "32",
        "--ignore-existing"
    ]

    result = subprocess.run(
        cmd,
        env=build_env(creds),
        capture_output=True,
        text=True,
    )

    for line in result.stdout:
        logger.info(line)


    if result.returncode != 0:
        raise RuntimeError(result.stderr)

    logger.info("ZIP files copied successfully to staging!")

if __name__ == "__main__":
    main()