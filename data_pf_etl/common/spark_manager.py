# spark_manager.py

from pyspark.sql import SparkSession

def get_session(app_name: str, custom_configs: dict = None) -> SparkSession:
    builder = SparkSession.builder.appName(app_name)
    
    spark = builder.getOrCreate()
        
    spark.conf.set("spark.sql.session.timeZone", "UTC")
    spark.conf.set("spark.sql.shuffle.partitions", 32)

    if custom_configs:
        for key, value in custom_configs.items():
            spark.conf.set(key, value)

    try:
        actual_id = spark.conf.get("spark.app.id", "id_pending")
        print(f"Spark Session Started. Version: {spark.version} | ID: {actual_id}")
    except Exception:
        print(f"Spark Session Started. Version: {spark.version} (Metadata ID suppressed)")
            
    return spark