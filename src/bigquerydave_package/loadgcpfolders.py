"""
  Dave Skura, 2023

	Save the details of the folders in project_resource to folder_details.tsv,
	then to the table folder_details.

	py -m bigquerydave_package.loadgcpfolders
"""
from google.cloud import resourcemanager_v3

from bigquerydave_package import bqd, inventory, showfolders

class gcp_folders:
	def __init__(self):
		self.updated='Dec 25/2026'
		self.filename = 'folder_details.tsv'
		self.tablename = 'folder_details'

	def get_folder_details(self,client,folder_id):
		return bqd.tsv_line([folder_id]).rstrip('\n') + '\t' + showfolders.gcp_folders().get_folder_details(folder_id,client)

	def load_gcp_folder_resources(self,missingonly=False):
		db = inventory.get_db()
		sql = "SELECT DISTINCT resourceid FROM project_resource WHERE resourcetype = 'folder' "
		if missingonly:
			sql += inventory.if_table_exists(db,self.tablename,'AND resourceid NOT IN (SELECT id FROM folder_details)')
		folders = db.query(sql) or []

		client = resourcemanager_v3.FoldersClient()
		with inventory.open_file(self.filename,['id'] + showfolders.HEADINGS,missingonly) as f:
			for row in folders:
				print(row[0])
				try:
					f.write(self.get_folder_details(client,row[0]))
				except Exception as e:	# such as a folder you don't have access to
					print(str(e))
		print(self.filename + ' saved')

	def load_table(self):
		inventory.load_table(self.filename,self.tablename)

if __name__ == '__main__':
	inventory.menu([
		('Create file folder_details.tsv for all folders in project_resource.', lambda: gcp_folders().load_gcp_folder_resources(False)),
		('Append to folder_details.tsv for folders missing from table folder_details only.', lambda: gcp_folders().load_gcp_folder_resources(True)),
		('Create/Load table folder_details from folder_details.tsv.', gcp_folders().load_table),
	])
