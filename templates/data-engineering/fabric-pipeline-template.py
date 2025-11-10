"""
Microsoft Fabric Data Pipeline Template
Template for creating data pipelines following medallion architecture
"""

from pyspark.sql import SparkSession, DataFrame
from pyspark.sql.functions import col, current_timestamp, when, coalesce
from pyspark.sql.types import StructType, StructField, StringType, IntegerType, DecimalType, DateType
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class FabricDataPipeline:
    """Base class for Fabric data pipelines following medallion architecture."""
    
    def __init__(self, spark_session: SparkSession, lakehouse_path: str):
        """
        Initialize the data pipeline.
        
        Args:
            spark_session: Active Spark session
            lakehouse_path: Path to the Fabric lakehouse
        """
        self.spark = spark_session
        self.lakehouse_path = lakehouse_path
        self.bronze_path = f"{lakehouse_path}/bronze"
        self.silver_path = f"{lakehouse_path}/silver"
        self.gold_path = f"{lakehouse_path}/gold"
    
    def ingest_to_bronze(self, source_path: str, table_name: str) -> DataFrame:
        """
        Ingest raw data to bronze layer.
        
        Args:
            source_path: Path to source data
            table_name: Name of the table
            
        Returns:
            DataFrame: Raw data with ingestion metadata
        """
        logger.info(f"Ingesting data to bronze layer: {table_name}")
        
        # Read raw data
        raw_df = self.spark.read.option("inferSchema", "true").csv(source_path, header=True)
        
        # Add ingestion metadata
        bronze_df = raw_df.withColumn("ingestion_timestamp", current_timestamp())
        
        # Write to bronze layer
        bronze_table_path = f"{self.bronze_path}/{table_name}"
        bronze_df.write.mode("overwrite").option("path", bronze_table_path).saveAsTable(f"bronze_{table_name}")
        
        logger.info(f"Successfully ingested {bronze_df.count()} records to bronze layer")
        return bronze_df
    
    def transform_to_silver(self, bronze_df: DataFrame, table_name: str) -> DataFrame:
        """
        Transform bronze data to silver layer with data quality checks.
        
        Args:
            bronze_df: Bronze layer DataFrame
            table_name: Name of the table
            
        Returns:
            DataFrame: Cleaned and validated data
        """
        logger.info(f"Transforming data to silver layer: {table_name}")
        
        # Data quality transformations (customize based on your data)
        silver_df = (bronze_df
            .filter(col("id").isNotNull())  # Remove null IDs
            .dropDuplicates(["id"])  # Remove duplicates
            .withColumn("processed_timestamp", current_timestamp())
        )
        
        # Write to silver layer
        silver_table_path = f"{self.silver_path}/{table_name}"
        silver_df.write.mode("overwrite").option("path", silver_table_path).saveAsTable(f"silver_{table_name}")
        
        logger.info(f"Successfully processed {silver_df.count()} records to silver layer")
        return silver_df
    
    def aggregate_to_gold(self, silver_df: DataFrame, table_name: str) -> DataFrame:
        """
        Aggregate silver data to gold layer for business consumption.
        
        Args:
            silver_df: Silver layer DataFrame
            table_name: Name of the table
            
        Returns:
            DataFrame: Business-ready aggregated data
        """
        logger.info(f"Aggregating data to gold layer: {table_name}")
        
        # Business logic aggregations (customize based on requirements)
        gold_df = (silver_df
            .groupBy("category")
            .agg(
                {"amount": "sum", "quantity": "sum", "id": "count"}
            )
            .withColumnRenamed("sum(amount)", "total_amount")
            .withColumnRenamed("sum(quantity)", "total_quantity")
            .withColumnRenamed("count(id)", "transaction_count")
            .withColumn("aggregation_timestamp", current_timestamp())
        )
        
        # Write to gold layer
        gold_table_path = f"{self.gold_path}/{table_name}"
        gold_df.write.mode("overwrite").option("path", gold_table_path).saveAsTable(f"gold_{table_name}")
        
        logger.info(f"Successfully aggregated {gold_df.count()} records to gold layer")
        return gold_df
    
    def run_full_pipeline(self, source_path: str, table_name: str) -> None:
        """
        Execute complete medallion pipeline: Bronze → Silver → Gold.
        
        Args:
            source_path: Path to source data
            table_name: Name of the table
        """
        logger.info(f"Starting full pipeline execution for: {table_name}")
        
        try:
            # Bronze layer
            bronze_df = self.ingest_to_bronze(source_path, table_name)
            
            # Silver layer
            silver_df = self.transform_to_silver(bronze_df, table_name)
            
            # Gold layer
            gold_df = self.aggregate_to_gold(silver_df, table_name)
            
            logger.info(f"Pipeline execution completed successfully for: {table_name}")
            
        except Exception as e:
            logger.error(f"Pipeline execution failed for {table_name}: {str(e)}")
            raise


# Example usage
def main():
    """Example pipeline execution."""
    # Initialize Spark session
    spark = SparkSession.builder.appName("FabricDataPipeline").getOrCreate()
    
    # Initialize pipeline
    lakehouse_path = "abfss://your-lakehouse@your-storage.dfs.core.windows.net"
    pipeline = FabricDataPipeline(spark, lakehouse_path)
    
    # Execute pipeline
    source_path = "abfss://raw-data@your-storage.dfs.core.windows.net/sales_data.csv"
    pipeline.run_full_pipeline(source_path, "sales_data")
    
    spark.stop()


if __name__ == "__main__":
    main()