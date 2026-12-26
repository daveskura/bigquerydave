/*
  -- Dave Skura, 2023
*/

SELECT _FILE_NAME as csv_filename,
A.* 
FROM `my-project`.mydataset.mytablename  A TABLESAMPLE SYSTEM (1 PERCENT)
LIMIT 100
