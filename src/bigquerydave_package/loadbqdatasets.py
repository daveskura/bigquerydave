"""
  Dave Skura, 2023

	Save the datasets of each project in gcp_projects to bqdatasets.csv, then to the table bqdatasets.
	This can take a long time when you have many projects.

	py -m bigquerydave_package.loadbqdatasets
"""
from google.cloud import bigquery

from bigquerydave_package import bqd, inventory

class gcpdatasets:
	def __init__(self):
		self.updated='Dec 25/2026'
		self.filename = 'bqdatasets.csv'
		self.tablename = 'bqdatasets'

	def get_datasets(self,project_id):
		"""Return a tab separated line of project and dataset for each dataset."""
		try:
			datasets = [dataset.dataset_id for dataset in bigquery.Client(project=project_id).list_datasets()]
		except Exception as e:
			if not bqd.show_error(project_id,e):
				return ''
			datasets = ['has not enabled BigQuery.']

		return ''.join([bqd.tsv_line([project_id,dataset]) for dataset in datasets or ['no datasets']])

	def projects_sql(self,db,missingonly):
		# Apps Script makes projects named sys-something, which never have datasets
		sql = "SELECT DISTINCT projectid FROM gcp_projects WHERE projectid NOT LIKE 'sys-%' "
		if missingonly:
			sql += inventory.if_table_exists(db,self.tablename,'AND projectid NOT IN (SELECT project FROM bqdatasets)')
		return sql

	def showmissingprojects(self):
		db = inventory.get_db()
		inventory.show_missing(db,self.projects_sql(db,True))

	def load_bq_datasets(self,missingonly=False):
		db = inventory.get_db()
		projects = db.query(self.projects_sql(db,missingonly)) or []
		with inventory.open_file(self.filename,['project','dataset'],missingonly) as f:
			for row in projects:
				print(row[0])
				f.write(self.get_datasets(row[0]))
		print(self.filename + ' saved')

	def load_table(self):
		inventory.load_table(self.filename,self.tablename)

if __name__ == '__main__':
	inventory.menu([
		('Create file bqdatasets.csv for all projects in gcp_projects.', lambda: gcpdatasets().load_bq_datasets(False)),
		('Append to bqdatasets.csv for projects missing from table bqdatasets only.', lambda: gcpdatasets().load_bq_datasets(True)),
		('Show projects in gcp_projects, missing from table bqdatasets.', gcpdatasets().showmissingprojects),
		('Create/Load table bqdatasets from bqdatasets.csv.', gcpdatasets().load_table),
	])
