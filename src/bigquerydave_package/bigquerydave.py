"""
  Dave Skura, 2023

	Sign in once with:  gcloud auth application-default login
"""
from google.cloud import bigquery

from bigquerydave_package import bqd

class bq:
	"""Look at BigQuery.  Uses your default Google Cloud project unless you name one."""
	def __init__(self,project_id=None):
		self.project_id = project_id
		self.updated='Dec 25/2026'

	def client(self):
		return bigquery.Client(project=self.project_id)

	def estimate_query(self,query,default_dataset=None):
		"""Print and return how many bytes a query would read.  The query is not run, so this is free."""
		job_config = bigquery.QueryJobConfig(dry_run=True, use_query_cache=False)
		if default_dataset:
			job_config.default_dataset = default_dataset

		# A dry run query completes immediately.
		query_job = self.client().query(query, job_config=job_config)
		print('This query will process {} bytes.'.format(query_job.total_bytes_processed))
		return query_job.total_bytes_processed

	def list_bq_datasets(self):
		"""Print and return the names of the datasets in the project."""
		client = self.client()
		datasets = [dataset.dataset_id for dataset in client.list_datasets()]
		print('project: ' + client.project)
		for dataset_id in datasets:
			print('\tdataset: ' + dataset_id)
		return datasets

	def list_bq_tables(self,dataset_id):
		"""Print and return the names of the tables in a dataset, given as 'dataset' or 'project.dataset'."""
		client = self.client()
		if '.' not in dataset_id:
			dataset_id = client.project + '.' + dataset_id
		tables = []
		for table in client.list_tables(dataset_id):
			print(table.project, table.dataset_id, table.table_id)
			tables.append(table.table_id)
		return tables

class gcp:
	"""Look at Google Cloud projects."""
	def __init__(self):
		self.updated='Dec 25/2026'

	def list_gcp_projects(self):
		"""Print and return the ids of all the projects you can see."""
		projectids = bqd.get_projectids()
		for projectid in projectids:
			print(projectid)
		return projectids

if __name__ == '__main__':
	bq().estimate_query('SELECT CURRENT_TIMESTAMP')
