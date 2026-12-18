"""Azure Databricks notebook helper. Use a fresh, dedicated output folder per run."""
from pathlib import Path
from pyspark.sql import functions as F


def publish(spark, snapshot, destination, sql_file):
    root = Path(snapshot)
    if not (root/'SUCCESS').is_file():
        raise ValueError('Missing successful local build')
    if not destination.startswith('abfss://') or not destination.endswith('/'+root.name):
        raise ValueError('Supply a new path on ADLS ending with the snapshot ID')
    tables = ('departments','members','attendance','finance','visitors',
              'workers','digital','registrations','assets')
    for layer, expected in [('bronze',100870), ('silver',100760)]:
        total = 0
        for name in tables:
            df = spark.read.option('header',True).option('mode','FAILFAST').csv(
                str(root/layer/(name+'.csv')))
            if layer == 'silver':
                df = df.select(*[F.col(c) if c in ('category','event_date')
                                 else F.col(c).cast('long').alias(c) for c in df.columns])
            target = f'{destination}/{layer}/{name}'
            df.write.format('delta').mode('errorifexists').save(target)
            saved = spark.read.format('delta').load(target)
            total += saved.count()
            if layer == 'silver':
                saved.createOrReplaceTempView(name)
        if total != expected:
            raise ValueError(f'{layer} count mismatch')
    gold = spark.sql(Path(sql_file).read_text())
    target = destination+'/gold/monthly'
    gold.write.format('delta').mode('errorifexists').save(target)
    actual = spark.read.format('delta').load(target)
    reference = spark.read.option('header',True).csv(str(root/'gold/monthly.csv'))
    strings = actual.select(*[F.col(c).cast('string').alias(c) for c in actual.columns])
    if (actual.count() != 60 or strings.exceptAll(reference).count()
            or reference.exceptAll(strings).count()):
        raise ValueError('Monthly reconciliation failed')
    spark.createDataFrame([(root.name, 60)], ['batch','months']).write.format('delta').mode('errorifexists').save(destination+'/manifest')
    return actual.orderBy('period')
