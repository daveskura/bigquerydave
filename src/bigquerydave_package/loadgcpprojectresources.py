"""
  Dave Skura, 2023

	Save the folders and organization of each project in gcp_projects to
	project_resource.tsv, then to the table project_resource.

	py -m bigquerydave_package.loadgcpprojectresources
"""
from bigquerydave_package import bqd, inventory

class gcp_projectresources:
	def __init__(self):
		self.updated='Dec 25/2026'
		self.filename = 'project_resource.tsv'
		self.tablename = 'project_resource'

	def get_project_ancestry(self,service,project_id):
		return ''.join([bqd.tsv_line((project_id,) + resource) for resource in bqd.get_ancestry(service,project_id)])

	def load_gcp_project_resources(self,missingonly=False):
		db = inventory.get_db()
		sql = 'SELECT DISTINCT P.projectid FROM gcp_projects P '
		if missingonly:
			sql += inventory.if_table_exists(db,self.tablename,'WHERE P.projectid NOT IN (SELECT project_id FROM project_resource)')
		projects = db.query(sql) or []

		service = bqd.get_service()
		with inventory.open_file(self.filename,['project_id','resourcetype','resourceid'],missingonly) as f:
			for row in projects:
				print(row[0])
				try:
					f.write(self.get_project_ancestry(service,row[0]))
				except Exception as e:	# such as a project you can no longer see
					print(str(e))
		print(self.filename + ' saved')

	def load_table(self):
		inventory.load_table(self.filename,self.tablename)

if __name__ == '__main__':
	inventory.menu([
		('Create file project_resource.tsv for all projects in gcp_projects.', lambda: gcp_projectresources().load_gcp_project_resources(False)),
		('Append to project_resource.tsv for projects missing from table project_resource only.', lambda: gcp_projectresources().load_gcp_project_resources(True)),
		('Create/Load table project_resource from project_resource.tsv.', gcp_projectresources().load_table),
	])
