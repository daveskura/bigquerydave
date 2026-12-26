"""
  Dave Skura, 2023

	Show the size, partitions and cluster fields of each table in a dataset.

	py -m bigquerydave_package.showbqtables
"""
from google.cloud import bigquery

from bigquerydave_package import bqd

HEADINGS = ['project_id','dataset_id','table_id','location','partitioning_type','range_partitioning',
	'require_partition_filter','time_partitioning','clustering_fields','num_rows','num_bytes','expires','description']

class bqtables:
	def __init__(self):
		self.updated='Dec 25/2026'

	def get_bq_tables(self,project_id,dataset_id):
		"""Return one tab separated line for each table, in the order of HEADINGS."""
		client = bigquery.Client(project=project_id)
		content = ''
		for onetable in client.list_tables(dataset_id):
			names = [onetable.project, onetable.dataset_id, onetable.table_id]
			try:
				table = client.get_table(onetable)
				content += bqd.tsv_line(names + [getattr(table, heading) for heading in HEADINGS[3:]])
			except Exception as e:
				print('.'.join(names) + ': ' + str(e))
				content += bqd.tsv_line(names + [''] * (len(HEADINGS) - 3))
		return content

if __name__ == '__main__':
	project_id = input('project : ')
	dataset_id = input('dataset : ')
	print('\t'.join(HEADINGS))
	print(bqtables().get_bq_tables(project_id,dataset_id))
