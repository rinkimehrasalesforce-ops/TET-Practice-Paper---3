# quality gate after the trusted layer: unreadable and rejected events of the
# delivery must stay within 2% of its events, or the run stops here. one audit
# row is appended per run, pass or fail

import sys

from pyspark.sql import SparkSession

catalog = sys.argv[1]
delivery_number = sys.argv[2]

spark = SparkSession.builder.getOrCreate()

delivery_file = f"shipment_events_batch_{int(delivery_number):02d}.json"

# events in the delivery, straight from the ingestion log
log_row = (spark.table(f"{catalog}.operational.ingestion_log")
           .where(f"file_name = '{delivery_file}'")
           .select("rows_read")
           .first())

if log_row is None:
    raise Exception(f"{delivery_file} is not in the ingestion log: the delivery was never loaded")

events_in_delivery = log_row[0]

# unreadable and rejected events of this delivery
rejected_and_unreadable = (spark.table(f"{catalog}.trusted.tracking_events_quarantine")
                           .where(f"_source_file = '{delivery_file}'")
                           .count())

rejected_pct = round(100.0 * rejected_and_unreadable / events_in_delivery, 2)

# the gate fails when they together exceed 2% of the delivery's events
check_result = "PASS" if rejected_and_unreadable <= 0.02 * events_in_delivery else "FAIL"

# row counts for the audit row
raw_events_rows = spark.table(f"{catalog}.raw.shipment_events").count()
trusted_events_rows = spark.table(f"{catalog}.trusted.tracking_events").count()
trusted_shipments_rows = spark.table(f"{catalog}.trusted.shipments").count()

# one audit row per run, appended even when the check fails
spark.sql(f"""
    CREATE TABLE IF NOT EXISTS {catalog}.operational.run_audit (
        delivery_number INT,
        delivery_file STRING,
        run_at TIMESTAMP,
        events_in_delivery BIGINT,
        rejected_and_unreadable_events BIGINT,
        rejected_pct DOUBLE,
        check_result STRING,
        raw_events_rows BIGINT,
        trusted_events_rows BIGINT,
        trusted_shipments_rows BIGINT
    )
""")

spark.sql(f"""
    INSERT INTO {catalog}.operational.run_audit
    VALUES ({int(delivery_number)}, '{delivery_file}', current_timestamp(),
            {events_in_delivery}, {rejected_and_unreadable}, {rejected_pct},
            '{check_result}', {raw_events_rows}, {trusted_events_rows}, {trusted_shipments_rows})
""")

print(f"delivery {delivery_number} ({delivery_file}): {rejected_and_unreadable} of "
      f"{events_in_delivery} events unreadable or rejected ({rejected_pct}%), check {check_result}")

# stop the run here when the gate fails, so driver history and the business model do not run
if check_result == "FAIL":
    raise Exception(f"quality check failed for delivery {delivery_number}: "
                    f"{rejected_and_unreadable} of {events_in_delivery} events "
                    f"({rejected_pct}%) were unreadable or rejected, above the 2% limit")
