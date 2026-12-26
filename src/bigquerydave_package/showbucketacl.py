"""
  Dave Skura

	Pick a project and a bucket, and show who has access to the bucket.

	py -m bigquerydave_package.showbucketacl
"""
from google.cloud import storage

from bigquerydave_package import bqd
from bigquerydave_package.showbucket_uniformaccess import bucketula

class bucketaclshow:
	def __init__(self,action='',projectid=None):
		self.projectid = projectid
		if action != '':
			self.show()

	def client(self):
		return storage.Client(project=self.projectid)

	def print_bucket_acl(self,bucket_name):
		for entry in self.client().bucket(bucket_name).acl:
			print('{}: {}'.format(entry['role'], entry['entity']))

	def bucket_has_acl(self,bucket_name):
		"""A bucket with uniform access has no access list of its own."""
		return not bucketula().print_bucket_ula(bucket_name,self.client())

	def show(self):
		self.projectid = bqd.choose(bqd.get_projectids(),'select project: ')
		if not self.projectid:
			return

		buckets = [bucket.name for bucket in self.client().list_buckets()]
		if not buckets:
			print('There are no buckets you can access in project ' + self.projectid)
			return

		print('You have access to these buckets:')
		bucket_name = bqd.choose(buckets,'select bucket: ')
		if bucket_name and self.bucket_has_acl(bucket_name):
			self.print_bucket_acl(bucket_name)

if __name__ == '__main__':
	bucketaclshow('doit')
