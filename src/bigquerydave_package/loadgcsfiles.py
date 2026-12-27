"""
  Dave Skura

	Save the name and size of every file in the storage buckets of each project in
	gcp_projects to gcsbuckets.tsv, then to the table gcsbuckets.
	Google charges a little for listing files, which adds up when there are millions.

	py -m bigquerydave_package.loadgcsfiles
"""
from google.cloud import storage

from bigquerydave_package import bqd, loadgcsbuckets

class gcsbuckets(loadgcsbuckets.projectbuckets):
	filename = 'gcsbuckets.tsv'
	tablename = 'gcsbuckets'
	headings = ['project','bucket','storageclass','filename','size']

	def get_buckets(self,projectid):
		"""Return a tab separated line for each file.  A bucket with no files is left out."""
		try:
			buckets = list(storage.Client(project=projectid).list_buckets())
		except Exception as e:
			if not bqd.show_error(projectid,e):
				return ''
			return bqd.tsv_line([projectid,'no bucket access','','',''])

		if not buckets:
			return bqd.tsv_line([projectid,'no buckets','','',''])

		content = ''
		for bucket in buckets:
			try:
				for blob in bucket.list_blobs():
					content += bqd.tsv_line([projectid,bucket.name,blob.storage_class,blob.name,blob.size])
			except Exception as e:
				if not bqd.show_error(projectid + ' (stopped at bucket ' + bucket.name + ')',e):
					return ''
				content += bqd.tsv_line([projectid,bucket.name,'no file access','',''])

		return content or bqd.tsv_line([projectid,'no files','','',''])

if __name__ == '__main__':
	loadgcsbuckets.main(gcsbuckets())
