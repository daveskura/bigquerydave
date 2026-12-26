"""
  Dave Skura, 2023

	Show the first row of a table.  Reading rows this way is free, but it doesn't work on views.

	py -m bigquerydave_package.showsample
"""
from google.cloud import bigquery

from bigquerydave_package import bqd

class bqsamples:
	def __init__(self):
		self.updated='Dec 25/2026'

	def sample_table(self,project_id,dataset_id,tablename):
		client = bigquery.Client(project=project_id)
		rows = client.list_rows(project_id + '.' + dataset_id + '.' + tablename, max_results=1)
		content = ''.join([bqd.tsv_line(row.values()) for row in rows])
		print(content)
		return content

if __name__ == '__main__':
	bqsamples().sample_table(input('project : '),input('dataset : '),input('tablename : '))
