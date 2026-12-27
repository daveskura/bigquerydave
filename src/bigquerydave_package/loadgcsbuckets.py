"""
  Dave Skura

	Save the storage buckets of each project in gcp_projects to projectbuckets.tsv,
	then to the table projectbuckets.

	py -m bigquerydave_package.loadgcsbuckets
"""
from google.cloud import storage

from bigquerydave_package import bqd, inventory

class projectbuckets:
	filename = 'projectbuckets.tsv'
	tablename = 'projectbuckets'
	headings = ['project','bucket']

	def __init__(self):
		self.updated = 'Dec 25/2026'

	def get_buckets(self,projectid):
		"""Return a tab separated line of project and bucket for each bucket."""
		try:
			buckets = [bucket.name for bucket in storage.Client(project=projectid).list_buckets()]
		except Exception as e:
			if not bqd.show_error(projectid,e):
				return ''
			buckets = ['no bucket access']

		return ''.join([bqd.tsv_line([projectid,bucket]) for bucket in buckets or ['no buckets']])

	def projects_sql(self,db,missingonly,project_like=''):
		sql = "SELECT DISTINCT projectid FROM gcp_projects WHERE projectid NOT LIKE 'sys-%' "
		if project_like != '':
			sql += 'AND projectid LIKE ' + inventory.sql_text(project_like) + ' '
		if missingonly:
			sql += inventory.if_table_exists(db,self.tablename,'AND projectid NOT IN (SELECT project FROM ' + self.tablename + ')')
		return sql

	def loadbuckets(self,missingonly=True,project_like=''):
		"""Save the file.  project_like limits the projects, for example '%sales%'."""
		db = inventory.get_db()
		projects = db.query(self.projects_sql(db,missingonly,project_like)) or []
		with inventory.open_file(self.filename,self.headings,missingonly) as f:
			for row in projects:
				print(row[0])
				f.write(self.get_buckets(row[0]))
		print(self.filename + ' saved')

	def showmissingprojects(self,project_like=''):
		db = inventory.get_db()
		inventory.show_missing(db,self.projects_sql(db,True,project_like))

	def load_table(self):
		inventory.load_table(self.filename,self.tablename)

def main(buckets):
	ask = lambda: input('only projects like (such as %sales%, Enter for all) : ').strip()
	inventory.menu([
		('Create file ' + buckets.filename + ' for the projects in gcp_projects.', lambda: buckets.loadbuckets(False,ask())),
		('Append to ' + buckets.filename + ' for projects missing from table ' + buckets.tablename + ' only.', lambda: buckets.loadbuckets(True,ask())),
		('Show projects in gcp_projects, missing from table ' + buckets.tablename + '.', lambda: buckets.showmissingprojects(ask())),
		('Create/Load table ' + buckets.tablename + ' from ' + buckets.filename + '.', buckets.load_table),
	])

if __name__ == '__main__':
	main(projectbuckets())
