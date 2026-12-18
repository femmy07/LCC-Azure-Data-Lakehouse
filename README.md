# LCC Azure Data Lakehouse

**Project 08 · Liberty Christian Connections · Independent portfolio simulation**

How can a reporting team trace a monthly figure back to its source and prove that a new aggregation preserves the previous annual results? This project rebuilds [Project 07](https://github.com/femmy07/LCC-Azure-Data-Factory-ETL) as a layered snapshot. All data is synthetic. No church records or actual financial results are represented.

## Run locally

Extract the archive. Open PowerShell in the folder containing Run-Lakehouse.ps1. Windows requires the Python launcher with Python 3.12.

~~~powershell
.\Run-Lakehouse.ps1 -Test
.\Run-Lakehouse.ps1
~~~

Alternatively run `python -m unittest -v test_lake` then `python lake.py` with Python 3.12. Open Dashboard.html under the printed directory. The local build uses only Python, CSV and SQLite. See [sample monthly output](sample/monthly.csv).

## Design

~~~mermaid
flowchart TD
 A[Nine synthetic CSV files] --> B[Bronze · exact copies]
 B --> C[Python validation]
 C --> D[Quarantine · record and reason]
 C --> E[Silver · CSV and SQLite]
 E --> F[Gold SQL · 60 months]
 F --> G[Compare five years with Project 07]
 G --> H[Dashboard and SUCCESS marker]
 B -. optional .-> I[Azure Databricks]
 E -. optional .-> I
 I --> J[ADLS Gen2 · Delta layers]
 F -. reconciliation .-> J
~~~

| Checkpoint | Expected result |
|---|---|
| Bronze | 100,870 rows with per-file SHA-256 in lineage.csv |
| Silver | 100,760 accepted, including 200 standardised digital records |
| Quarantine | 50 duplicates, 30 unknown members, 20 negative amounts, 10 invalid dates |
| Gold | 60 monthly rows, six measures, 30 annual comparisons |

The first valid ID per dataset wins. Record numbers in quarantine.csv count the header as record 1. Inspect the corresponding Bronze file to investigate. Dimensions load first so foreign keys and join dates can be checked. Workers and assets are retained in Silver for further analysis.

[Gold SQL](gold.sql) stacks event contributions before aggregation to avoid multiplying visits by transactions. Attendance counts visits, visitors and registrations count records, views sum recorded views. Offerings and donations count as income. Programme and operating costs count as expenditure. Money stays in integer pence. The dashboard shows 22,321 simulated visits in 2026, which cannot establish unique membership growth.

Each run builds a new output directory. Only consume snapshots with SUCCESS. Choose one snapshot per report to avoid double counting. A failed run leaves diagnostic files. Correct the input and rerun. The checks intentionally target the supplied fixture and [annual baseline](baseline.csv). Annual agreement alone cannot detect a shift between months within a year.

## Azure extension

[Databricks walkthrough](AZURE.md) covers the optional PySpark publisher. Cloud execution remains unverified. The included GitHub workflow tests the local Python build on Ubuntu and Windows and checks publisher syntax.

## Publishing

Use a clean extraction for GitHub. Upload its contents including .github/workflows/tests.yml and .gitignore. Keep output and Python caches local. Verify both jobs before tagging. Never replace the fixtures with personal or confidential data in a public repository.
