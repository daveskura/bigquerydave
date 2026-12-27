"""
  Dave Skura, 2023

	Save the columns of the tables in bqtables to bqcolumns.csv, with one sample value
	for each column, then to the table bqcolumns.

	The sample values are real data from your tables, so take care where you keep the file.

	py -m bigquerydave_package.loadbqtabledef
"""
from google.cloud import bigquery

from bigquerydave_package import bqd, inventory

class bqtabledefs:
	def __init__(self):
		self.updated='Dec 25/2026'
		self.filename = 'bqcolumns.csv'
		self.tablename = 'bqcolumns'


	def get_columns(self, project, dataset, tablename, include_sample_data=False):
		"""Return column names and types, with sample values only when explicitly requested."""
		client = bigquery.Client(project=project)
		table_id = project + '.' + dataset + '.' + tablename
		schema = client.get_table(table_id).schema

		sample = {}

		if include_sample_data:
			try:
				for row in client.list_rows(table_id, max_results=1):
					sample = {
						field.name: row[field.name]
						for field in schema
					}
					break
			except Exception as e:
				print('Could not retrieve sample data from ' + table_id + ': ' + str(e))

		return [
			(field.name, field.field_type, sample.get(field.name))
			for field in schema
		]

	def get_bq_tabledef(self, project_id, dataset_id='', tablename='', appendtofile=False, include_sample_data=False):
		db = inventory.get_db()
		sql = "SELECT project_id,dataset_id,table_id FROM bqtables WHERE table_id <> 'none' AND project_id = " + inventory.sql_text(project_id)
		if dataset_id != '':
			sql += ' AND dataset_id = ' + inventory.sql_text(dataset_id)
		if tablename != '':
			sql += ' AND table_id = ' + inventory.sql_text(tablename)
		if appendtofile:
			sql += inventory.if_table_exists(db,self.tablename,
				" AND project_id||'.'||dataset_id||'.'||table_id NOT IN (SELECT project_id||'.'||dataset_id||'.'||tablename FROM bqcolumns)")
		sql += ' ORDER BY project_id,dataset_id,table_id'
		tables = db.query(sql) or []

		irow = 0
		headings = ['project_id','dataset_id','tablename','fieldname','fieldtype','sampledata_text']
		with inventory.open_file(self.filename,headings,appendtofile) as f:
			for names in tables:
				try:
					columns = self.get_columns(*names, include_sample_data=include_sample_data)
				except Exception as e:
					print('.'.join(names) + ': ' + str(e))
					f.write(bqd.tsv_line(list(names) + ['None','None','']))
					continue

				for column in columns:
					f.write(bqd.tsv_line(list(names) + list(column)))
					irow += 1

		print(self.filename + ' saved with ' + str(irow) + ' columns')

	def load_table(self):
		inventory.load_table(self.filename,self.tablename)


def ask(appendtofile):
	project_id = input('project : ')
	dataset_id = input('dataset (Enter for all) : ')
	tablename = input('tablename (Enter for all) : ')
	include_sample_data = input(
		'Include one real sample value per column? y/n [n]: '
	).strip().upper() == 'Y'

	bqtabledefs().get_bq_tabledef(
		project_id,
		dataset_id,
		tablename,
		appendtofile,
		include_sample_data
	)


if __name__ == '__main__':
	inventory.menu([
		('Create file bqcolumns.csv for selected project/dataset/table.', lambda: ask(False)),
		('Append to bqcolumns.csv for selected project/dataset/table.', lambda: ask(True)),
		('Create/Load table bqcolumns from bqcolumns.csv.', bqtabledefs().load_table),
	])
