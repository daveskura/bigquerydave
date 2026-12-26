"""
  Dave Skura, 2023

	Save the list of projects you can see to projects.tsv, then to the table gcp_projects.
	Do this one first: the other load modules read gcp_projects.

	py -m bigquerydave_package.loadgcpprojects
"""
from bigquerydave_package import bqd, inventory

class gcp_projects:
	def __init__(self):
		self.updated='Dec 25/2026'
		self.filename = 'projects.tsv'
		self.tablename = 'gcp_projects'

	def list_gcp_projects(self):
		headings = ['projectNumber','projectId','lifecycleState','name','createTime','parent_type','parent_id']
		projects = list(bqd.get_projects())
		with inventory.open_file(self.filename,headings) as f:
			for project in projects:
				parent = project.get('parent',{})	# a project outside an organization has no parent
				f.write(bqd.tsv_line([project.get(heading) for heading in headings[:5]] + [parent.get('type'), parent.get('id')]))
		print(self.filename + ' created with ' + str(len(projects)) + ' projects')

	def load_table(self):
		inventory.load_table(self.filename,self.tablename)

if __name__ == '__main__':
	inventory.menu([
		('Create file projects.tsv.', gcp_projects().list_gcp_projects),
		('Create/Load table gcp_projects from projects.tsv.', gcp_projects().load_table),
	])
