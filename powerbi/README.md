# Build the report in Power BI

Status: the code here has not been run in Power BI Desktop yet. Compare the results with `data/model/expected_results.csv`.

1. In Power BI Desktop, open Transform data and create a text parameter `ModelFolder` that points to `data\model\`, with the final backslash.
2. Create one blank query for each block in `power_query.pq`. Name each one as shown and paste only its own block.
3. In Model view, create these one-to-many, single-direction relationships:
   - `dim_date[date]` to `fact_state_gst[date]`
   - `dim_date[date]` to `fact_national_gst[date]`
   - `dim_state[state_code]` to `fact_state_gst[state_code]`
4. Mark `dim_date` as the date table on `date`. Sort `month_year` by `month_key`, and `month` by `fiscal_month_no`.
5. Add each measure from `measures.dax`. Format those with % in the name as percentages.
6. Set a filter on all pages: `fiscal_year` is FY 2026-27.
7. Build three pages:
   - **Overview:** cards for gross, refunds, net and refund rate, and a column chart of Total Gross by `month_year`.
   - **States:** a bar chart of GST Change by state and a matrix of GST Growth % by state and month. Leave out blank months.
   - **State detail:** a drill-through page on `dim_state[state]` with GST Crore, GST Last Year, State Share % and State Rank.
8. Check it. With only the fiscal-year filter on, Maharashtra must show 2,19,132 this year, 1,98,373 last year and 10.5% growth.
