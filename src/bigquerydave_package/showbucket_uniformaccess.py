"""
  Dave Skura

	Show whether a bucket uses the same access rules for all its files.

	py -m bigquerydave_package.showbucket_uniformaccess
"""
from google.cloud import storage

class bucketula:
	def __init__(self,bucket_name=''):
		self.updated='Dec 25/2026'
		if bucket_name != '':
			self.print_bucket_ula(bucket_name)

	def print_bucket_ula(self,bucket_name,storage_client=None):
		"""Print and return whether uniform access is on."""
		bucket = (storage_client or storage.Client()).get_bucket(bucket_name)
		iam_configuration = bucket.iam_configuration
		enabled = bool(iam_configuration.uniform_bucket_level_access_enabled)

		if enabled:
			print('Uniform bucket-level access is enabled for {}.'.format(bucket.name))
			print('Bucket will be locked on {}.'.format(iam_configuration.uniform_bucket_level_access_locked_time))
		else:
			print('Uniform bucket-level access is disabled for {}.'.format(bucket.name))
		return enabled

if __name__ == '__main__':
	bucketula(input('bucket : '))
