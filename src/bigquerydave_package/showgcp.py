"""
  Dave Skura, 2023

	List your projects, then the datasets in your default project.

	py -m bigquerydave_package.showgcp
"""
from bigquerydave_package.bigquerydave import bq, gcp

if __name__ == '__main__':
	print('projects:')
	gcp().list_gcp_projects()
	print('')
	bq().list_bq_datasets()
