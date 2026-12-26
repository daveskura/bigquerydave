"""
  Dave Skura

	Pick a project and list its storage buckets.

	py -m bigquerydave_package.showbuckets
"""
from google.cloud import storage

from bigquerydave_package import bqd

class bucketshow:
	def __init__(self,action=''):
		if action != '':
			self.show()

	def get_buckets(self,projectid):
		"""Print and return the names of the buckets in a project."""
		buckets = [bucket.name for bucket in storage.Client(project=projectid).list_buckets()]
		if buckets:
			print('You have access to these buckets:')
			for bucket in buckets:
				print('gs://' + bucket)
		else:
			print('There are no buckets you can access in project ' + projectid)
		return buckets

	def show(self):
		projectid = bqd.choose(bqd.get_projectids(),'select project: ')
		if projectid:
			self.get_buckets(projectid)

if __name__ == '__main__':
	bucketshow('doit')
