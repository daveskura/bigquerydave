/*
  -- Dave Skura, 2023

  There are ways to preview data free:
  1 - interactively, in the BQEditor, select the table, select preview
  	Select [hamburger menu][BigQuery][dataset][table]

  2 - Calling the BQ API you can ask for table metadata.  Metadata includes sample data.

  There is a way to query at a reduced cost, using TABLESAMPLE.
  * TABLESAMPLE only works on tables

*/


/* Table is 1.34 TB.
  table has 134 partitions, avg size ~ 10GB each
  smallest count 562 MB */
SELECT count(*) -- 16,336
FROM mydataset.sales_promo A -- TABLESAMPLE SYSTEM (1 PERCENT) -- 3.7 MB 
WHERE year_week = 202006 and vendor_number = '0000000001'  

-- Why 0 results ? because that partition/cluster is not in the randomly select 1% of the table

/*
SELECT TOTAL_PARTITIONS -- 134 partitions
FROM `region-northamerica-northeast1`.INFORMATION_SCHEMA.TABLE_STORAGE
WHERE project_id = 'my-project' AND 
      table_schema = 'mydataset' AND
      table_name = 'sales_promo'
*/