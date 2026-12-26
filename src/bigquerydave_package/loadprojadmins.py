"""
  Dave Skura, 2023

	Save who has a BigQuery or admin role in each project in gcp_projects to
	bigquery_admin.tsv, then to the table bqadmins.  Service accounts are left out.

	py -m bigquerydave_package.loadprojadmins
"""
from bigquerydave_package import bqd, inventory

class gcpowners:
	def __init__(self):
		self.updated='Dec 25/2026'
		self.filename = 'bigquery_admin.tsv'
		self.tablename = 'bqadmins'

	def get_bqadmins(self,service,project_id):
		"""Return a tab separated line of project, role and member for each one."""
		try:
			policy = bqd.get_policy(service,project_id)
		except Exception as e:
			print(str(e))
			return bqd.tsv_line([project_id,'The caller does not have permission',''])

		admins = [(role,member) for role,member in policy
			if ('bigquery' in role or 'admin' in role.lower()) and 'serviceAccount' not in member]
		return ''.join([bqd.tsv_line([project_id,role,member]) for role,member in admins or [('none','')]])

	def loadprojadmins(self,missingonly=False):
		db = inventory.get_db()
		sql = "SELECT DISTINCT projectid FROM gcp_projects WHERE projectid NOT LIKE 'sys-%' "
		if missingonly:
			sql += inventory.if_table_exists(db,self.tablename,'AND projectid NOT IN (SELECT project_id FROM bqadmins)')
		projects = db.query(sql + ' ORDER BY projectid') or []

		service = bqd.get_service()
		with inventory.open_file(self.filename,['project_id','role','members'],missingonly) as f:
			for row in projects:
				print(row[0])
				f.write(self.get_bqadmins(service,row[0]))
		print(self.filename + ' saved')

	def load_table(self):
		inventory.load_table(self.filename,self.tablename)

if __name__ == '__main__':
	inventory.menu([
		('Create file bigquery_admin.tsv for all projects in gcp_projects.', lambda: gcpowners().loadprojadmins(False)),
		('Append to bigquery_admin.tsv for projects missing from table bqadmins only.', lambda: gcpowners().loadprojadmins(True)),
		('Create/Load table bqadmins from bigquery_admin.tsv.', gcpowners().load_table),
	])
