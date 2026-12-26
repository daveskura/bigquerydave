"""
  Dave Skura, 2023

	Show the details of a Google Cloud folder.

	py -m bigquerydave_package.showfolders 123456789
"""
import sys

from google.cloud import resourcemanager_v3

from bigquerydave_package import bqd

HEADINGS = ['name','parent','display_name','state','create_time','update_time']

class gcp_folders:
	def __init__(self):
		self.updated='Dec 25/2026'

	def get_folder_details(self,folder_id,client=None):
		"""Return one tab separated line, in the order of HEADINGS.  folder_id is a number, or 'folders/number'."""
		client = client or resourcemanager_v3.FoldersClient()
		name = 'folders/' + str(folder_id).split('/')[-1]
		folder = client.get_folder(request=resourcemanager_v3.GetFolderRequest(name=name))
		return bqd.tsv_line([folder.name, folder.parent, folder.display_name, folder.state.name, folder.create_time, folder.update_time])

if __name__ == '__main__':
	folder_id = sys.argv[1] if len(sys.argv) > 1 else input('folder number : ')
	print('\t'.join(HEADINGS))
	print(gcp_folders().get_folder_details(folder_id))
