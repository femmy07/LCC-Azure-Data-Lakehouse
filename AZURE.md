# Optional Azure Databricks lab

This is a design and runnable helper for an existing lab. Compute and storage may incur charges. It does not provision resources. Use only the synthetic snapshot.

1. Build locally. Copy one successful batch directory including its SUCCESS file, bronze, silver and gold folders to a Unity Catalog volume. Preserve its directory name. Place gold.sql beside the batch directory.
2. Use a dedicated Azure Databricks Python notebook with Delta support. Import publish_delta.py from the same workspace folder. Use an isolated session because Silver tables become temporary views. Configure access to read the input volume and write to a dedicated ADLS Gen2 external location using an approved storage identity. Keep credentials out of source control.
3. Replace example values and choose an unused destination prefix. The target must support direct Delta path access.

~~~python
from publish_delta import publish
batch = "REPLACE_WITH_BATCH_DIRECTORY_NAME"
base = "/Volumes/lab/analytics/landing"
target = "abfss://lake@ACCOUNT.dfs.core.windows.net/demo/" + batch
monthly = publish(spark, base + "/" + batch, target, base + "/gold.sql")
display(monthly)
display(spark.read.format("delta").load(target + "/manifest"))
~~~

The publisher reads locally prepared Bronze and Silver, writes each as nine Delta datasets, reads them back, then recomputes Gold with Spark SQL. Validation and quarantine run locally. Bronze Delta stores parsed strings. The local Bronze copies preserve original bytes. Gold must match all 60 local monthly rows in both directions. A final manifest identifies completed batches. There is no cross-table transaction.

If the job fails, withhold that prefix from consumers, inspect the failed table and retry with a new parent prefix. Retain the batch ID as the final path segment. Review permissions and retention before removing failed output. Stop lab compute after testing.
