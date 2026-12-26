"""
  Dave Skura, 2023

	Show the description, labels and tables of a dataset.

	py -m bigquerydave_package.showbqdatasets
"""
from google.cloud import bigquery

class gcpdatasets:
	def __init__(self):
		self.updated='Dec 25/2026'

	def showds(self,project_id,dataset_id):
		client = bigquery.Client(project=project_id)
		dataset = client.get_dataset(dataset_id)

		print("Got dataset '{}.{}' with friendly_name '{}'.".format(dataset.project, dataset.dataset_id, dataset.friendly_name))
		print('Description: {}'.format(dataset.description))

		print('Labels:')
		for label, value in dataset.labels.items():
			print('\t{}: {}'.format(label, value))
		if not dataset.labels:
			print('\tDataset has no labels defined.')

		print('Tables:')
		tables = list(client.list_tables(dataset))
		for table in tables:
			print('\t{}'.format(table.table_id))
		if not tables:
			print('\tThis dataset does not contain any tables.')

if __name__ == '__main__':
	gcpdatasets().showds(input('project : '),input('dataset : '))
