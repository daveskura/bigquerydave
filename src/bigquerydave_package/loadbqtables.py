"""
  Dave Skura, 2023

	Save the tables of each dataset in bqdatasets to bqtables.csv, then to the table bqtables.

	py -m bigquerydave_package.loadbqtables
"""
from bigquerydave_package import bqd, inventory, showbqtables

class bqtables:
	def __init__(self):
		self.updated='Dec 25/2026'
		self.filename = 'bqtables.csv'
		self.tablename = 'bqtables'

	def get_bq_tables(self,project_id,dataset_id):
		print(project_id + '.' + dataset_id)
		content = ''
		try:
			content = showbqtables.bqtables().get_bq_tables(project_id,dataset_id)
		except Exception as e:
			if not bqd.show_error(project_id + '.' + dataset_id,e):
				return ''

		return content or bqd.tsv_line([project_id,dataset_id,'none'] + [''] * (len(showbqtables.HEADINGS) - 3))

	def datasets_sql(self,db,missingonly):
		# a name with a space in it is a note, such as 'no datasets'.  Dataflow makes the temporary ones.
		sql = """
			SELECT DISTINCT project,dataset
			FROM bqdatasets
			WHERE dataset NOT LIKE '% %' AND dataset NOT LIKE '%temp_dataset_beam%' """
		if missingonly:
			sql += inventory.if_table_exists(db,self.tablename,"AND project||'.'||dataset NOT IN (SELECT project_id||'.'||dataset_id FROM bqtables)")
		return sql

	def showmissingdatasets(self):
		db = inventory.get_db()
		inventory.show_missing(db,self.datasets_sql(db,True))

	def load_bq_tables(self,missingonly=False):
		db = inventory.get_db()
		datasets = db.query(self.datasets_sql(db,missingonly)) or []
		with inventory.open_file(self.filename,showbqtables.HEADINGS,missingonly) as f:
			for row in datasets:
				f.write(self.get_bq_tables(row[0],row[1]))
		print(self.filename + ' saved')

	def load_table(self):
		inventory.load_table(self.filename,self.tablename)

if __name__ == '__main__':
	inventory.menu([
		('Create file bqtables.csv for all datasets in bqdatasets.', lambda: bqtables().load_bq_tables(False)),
		('Append to bqtables.csv for the datasets missing from table bqtables only.', lambda: bqtables().load_bq_tables(True)),
		('Show datasets in bqdatasets, missing from table bqtables.', bqtables().showmissingdatasets),
		('Create/Load table bqtables from bqtables.csv.', bqtables().load_table),
	])
