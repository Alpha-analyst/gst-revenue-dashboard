# India GST Revenue Dashboard

**Live dashboard:** https://alpha-analyst.github.io/gst-revenue-dashboard/

State-wise GST collections for May to November 2026 against the same months of 2025, taken from the monthly GSTN reports. A Python step checks the figures, builds a star schema and feeds a web dashboard. The Power Query and DAX to build the same report in Power BI are included.

## What the data shows

All amounts are in ₹ crore, May to November 2026 against May to November 2025.

| | 2025 | 2026 | Growth |
|---|---:|---:|---:|
| Gross GST | 12,52,224 | 14,51,413 | 15.9% |
| Domestic | 9,08,579 | 10,00,138 | 10.1% |
| Imports | 3,43,645 | 4,51,275 | 31.3% |
| Refunds | 1,69,407 | 2,15,280 | 27.1% |
| Net GST | 10,82,816 | 12,36,133 | 14.2% |

- Imports are 31% of gross GST but 54% of its growth.
- In November, refunds rose 113.6%, so gross growth of 27.2% became net growth of 16.8%.
- Tamil Nadu is the only one of the ten largest states to fall over the seven months (-1.7%).
- Assam rose 162% in August and 88% in September. The reports give no reason, so the dashboard lists it as a question to ask.

## Run it

```
pip install pytest playwright
python -m gstbi.build
python -m pytest
```

The build uses only the Python standard library. Open `docs/index.html` in any browser. The browser tests need Google Chrome.

## How it works

| Step | Where |
|---|---|
| Published tables, one state and one national file a month | `data/raw`, links in `data/sources.csv` |
| Eight checks a month; the build stops if one fails | `gstbi/checks.py` |
| Star schema: two fact tables, a state table and a date table | `data/model` |
| Year-on-year, ranking, review list and expected results | `sql/views.sql` (SQLite) |
| Dashboard with month, region and state filters and CSV export | `docs/index.html` |
| Power Query, DAX measures and build steps | `powerbi` |

The checks compare state rows with the published total, recompute every published growth rate, and tie CGST, SGST, IGST, imports, refunds and net together. The tests plant a mistyped figure, a missing state, a wrong refund and two errors that cancel out, and confirm each one is caught.

## Limits

- The figures are provisional and rounded to a whole crore. State rows differ from the printed total by up to 3 crore.
- gst.gov.in PDFs were used for May and July. The other five months come from copies of the GSTN report on taxguru.in and blog.saginfotech.com.
- April 2026 is left out because its report has no state growth table.
- May 2025 included a one-time spectrum payment. The official May 2026 report puts gross growth at 9% after adjusting for it, against 3.2% unadjusted. This dashboard shows unadjusted figures.
- The 2025 figures are the ones printed in the 2026 reports. For October 2025 that is 1,88,125, against 1,95,936 first published. The gap matches the 7,812 of compensation cess in the first release.
- Small states show large percentage moves on tiny amounts, so the review list needs a base of at least 200 crore.
- Regions are this project's own grouping.
- The Power Query and DAX have not been run in Power BI Desktop yet. Tests only confirm that every column and measure they name exists.
