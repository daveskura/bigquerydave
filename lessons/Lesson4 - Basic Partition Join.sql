/*

Create a temp table with a matching parttion

query to join on partition

compare bytescan

Lesson2: basic Joins support dynamic predicates.

*/

-- 225 MB (or 0.220 GB)
BEGIN
	CREATE TEMP TABLE FACADE (
		year_week INTEGER,
		vendor_number STRING
	) PARTITION BY RANGE_BUCKET(year_week, GENERATE_ARRAY(201801, 203052, 1)) -- 624 partitions
	;
	INSERT INTO FACADE(year_week,vendor_number) VALUES 
	(202006, '0000000001');

	SELECT *
	FROM mydataset.sales_promo 
    INNER JOIN FACADE USING (year_week,vendor_number)
  limit 10;

END;


SELECT project_id
  ,user_email
  ,creation_time
  ,job_type
  ,total_bytes_billed/1024/1024/1024 as gigabytes_billed
  ,query
FROM `region-northamerica-northeast1`.INFORMATION_SCHEMA.JOBS
WHERE date(creation_time) = current_date -- partition field
  AND project_id = 'my-project' -- cluster field
  AND job_type = 'QUERY' AND statement_type != 'SCRIPT'
  AND query like '%FACADE%'
  and user_email = 'you@example.com'
ORDER BY creation_time desc
LIMIT 10;