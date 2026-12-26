/*
  -- Dave Skura, 2022
*/
-- DROP TABLE `my-project`.mydataset.samplelog_new ;

CREATE TABLE `my-project`.mydataset.samplelog_new AS (
	SELECT _FILE_NAME as csv_filename,
		A.* 
	FROM `my-project.mydataset.samplelog` A 
);
