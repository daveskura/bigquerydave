"""
  Dave Skura, 2023

	Show how many bytes a query would read, without running it.

	py -m bigquerydave_package.showcost "SELECT CURRENT_TIMESTAMP"
	py -m bigquerydave_package.showcost query.sql
"""
import os
import sys

from bigquerydave_package.bigquerydave import bq

class cost:
	def __init__(self,query=''):
		self.query=query
		self.updated='Dec 25/2026'
		if query != '':
			self.estimate_query()

	def estimate_query(self):
		return bq().estimate_query(self.query)

def main():
	if len(sys.argv) != 2:
		print('Usage: py -m bigquerydave_package.showcost "a query, or the name of a file with one in it"')
		return

	query = sys.argv[1]
	if os.path.isfile(query):
		with open(query,'r',encoding='utf-8-sig') as f:
			query = f.read()
	cost(query)

if __name__ == '__main__':
	main()
