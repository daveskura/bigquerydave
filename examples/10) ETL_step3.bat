@echo off

REM ----- SOURCE
SET SOURCE_DIR=./*.csv

REM ----- TARGET
SET TARGET_DIR=gs://my-gcp-bucket/FileAudit

echo Load daily csv files
echo on
DIR *.csv

gsutil mv %SOURCE_DIR% %TARGET_DIR%
