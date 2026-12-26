"""
  Dave Skura, 2023

	Show the folders and organization that a project belongs to.

	py -m bigquerydave_package.showorg my-project
"""
import sys

from bigquerydave_package import bqd

class gcp_project_ancestry:
	def __init__(self):
		self.updated='Dec 25/2026'

	def get_project_ancestry(self,project_id):
		"""Return a tab separated line of type and id for the project and everything above it."""
		return ''.join([bqd.tsv_line(resource) for resource in bqd.get_ancestry(bqd.get_service(),project_id)])

if __name__ == '__main__':
	project_id = sys.argv[1] if len(sys.argv) > 1 else input('project : ')
	print('Project ancestry for ' + project_id)
	print(gcp_project_ancestry().get_project_ancestry(project_id))
