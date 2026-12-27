"""
	Tests with stand-ins for Google and for Postgres, so no sign-in is needed.

	py -m unittest discover tests
"""
import contextlib
import io
import os
import sqlite3
import sys
import tempfile
import types
import unittest
from unittest import mock

from bigquerydave_package import (bigquerydave, bqd, inventory, loadbqdatasets, loadbqtabledef, loadbqtables,
	loadgcpfolders, loadgcpprojectresources, loadgcpprojects, loadgcsbuckets, loadgcsfiles, loadprojadmins,
	showbqdatasets, showbqtables, showbucketacl, showbuckets, showcost, showfolders, showiam, showorg, showsample)

NS = types.SimpleNamespace

class Call:
	def __init__(self,result):
		self.result = result

	def execute(self):
		if isinstance(self.result,Exception):
			raise self.result
		return self.result

class FakeProjects:
	"""Two pages of projects.  The second one has no parent."""
	pages = [
		{'projects': [{'projectNumber': '1', 'projectId': 'proj-a', 'lifecycleState': 'ACTIVE', 'name': 'A\tname',
			'createTime': '2023-01-01T00:00:00Z', 'parent': {'type': 'folder', 'id': '77'}}]},
		{'projects': [{'projectNumber': '2', 'projectId': 'proj-b', 'lifecycleState': 'ACTIVE', 'name': 'B',
			'createTime': '2023-01-02T00:00:00Z'}]},
	]

	def list(self):
		return Call(self.pages[0])

	def list_next(self,previous_request,previous_response):
		page = self.pages.index(previous_response) + 1
		return Call(self.pages[page]) if page < len(self.pages) else None


	def getIamPolicy(self, resource, body):
		FakeProjects.last_iam_policy_request = body
		if resource == 'proj-b':
			return Call(Refused('denied'))

		return Call({
			'bindings': [
				{
					'role': 'roles/owner',
					'members': ['user:owner@example.com']
				},
				{
								'role': 'roles/bigquery.admin',
								'members': [
												'user:a@example.com',
												'serviceAccount:x@example.com'
								]
				},
				{
								'role': 'roles/bigquery.admin',
								'members': ['user:conditional-admin@example.com'],
								'condition': {
												'title': 'temporary-admin',
												'expression': 'request.time < timestamp("2027-01-01T00:00:00Z")',
												'description': 'Temporary admin access'
								}
				},
				{
					'role': 'roles/viewer',
					'members': ['user:v@example.com']
				},
				{
					'role': 'roles/viewer',
					'members': ['user:c@example.com'],
					'condition': {
						'title': 'temporary-access',
						'expression': 'request.time < timestamp("2027-01-01T00:00:00Z")',
						'description': 'Temporary access'
					}
				}
			]
		})

	def getAncestry(self,projectId):
		if projectId == 'proj-b':
			return Call(Exception('denied'))
		return Call({'ancestor': [{'resourceId': {'type': 'project', 'id': projectId}}, {'resourceId': {'type': 'folder', 'id': '77'}}]})

class FakeService:
	def projects(self):
		return FakeProjects()

class Refused(Exception):
	code = 403

class FakeBigQuery:
	def __init__(self,project=None):
		self.project = project or 'my-default'

	def query(self,query,job_config):
		assert job_config.dry_run
		self.__class__.last = (query, job_config)
		return NS(total_bytes_processed=123)

	def list_datasets(self):
		if self.project == 'proj-b':
			raise Refused('not enabled')
		return [NS(project=self.project,dataset_id='ds1')]

	def get_dataset(self,dataset_id):
		return NS(project=self.project,dataset_id=dataset_id,friendly_name='F',description='D',labels={'k': 'v'})

	def list_tables(self,dataset):
		self.__class__.listed = dataset
		return [NS(project=self.project,dataset_id='ds1',table_id=t) for t in ('t1','v1')]

	def get_table(self,table):
		schema = [NS(name='id',field_type='INTEGER'), NS(name='note',field_type='STRING')]
		return NS(schema=schema,location='US',partitioning_type='DAY',range_partitioning=None,require_partition_filter=False,
			time_partitioning=None,clustering_fields=['a','b'],num_rows=5,num_bytes=10,expires=None,description='two\nlines')

	def list_rows(self,table_id,max_results):
		if table_id.endswith('v1'):
			raise Exception('cannot list a view')
		return [{'id': 1, 'note': 'has\ttab'}]

class FakeBucket:
	def __init__(self,name,broken=False):
		self.name = name
		self.broken = broken
		self.iam_configuration = NS(uniform_bucket_level_access_enabled=False,uniform_bucket_level_access_locked_time=None)
		self.acl = [{'role': 'OWNER', 'entity': 'user-a'}]

	def list_blobs(self):
		if self.broken:
			raise Refused('denied')
		return [NS(name='f.csv',size=9,storage_class='STANDARD')]

class FakeStorage:
	def __init__(self,project=None):
		self.project = project

	def list_buckets(self):
		return [FakeBucket('locked',True), FakeBucket('open')] if self.project == 'proj-a' else []

	def get_bucket(self,name):
		return FakeBucket(name)

	bucket = get_bucket

class FakeFolders:
	def get_folder(self,request):
		return NS(name=request.name,parent='organizations/1',display_name='Sales',state=NS(name='ACTIVE'),create_time='t1',update_time='t2')

class FakeSchemawiz:
	"""Loads files into sqlite, so the queries in the load modules really run."""
	def __init__(self,db):
		self.dbthings = NS(postgres_db=self)
		self.db = db

	def query(self,sql):
		return self.db.execute(sql).fetchall()

	def does_table_exist(self,tablename):
		return self.db.execute('SELECT count(*) FROM sqlite_master WHERE name = ?',(tablename,)).fetchone()[0] > 0

	def split_table_name(self,tablename):
		parts = tablename.split('.',1)
		return ('main',parts[0]) if len(parts) == 1 else tuple(parts)

	def getfielddefs(self,schema,tablename):
		return [
						NS(column_name=row[1])
						for row in self.db.execute('PRAGMA table_info(' + tablename + ')').fetchall()
		]
	def createload_postgres_from_csv(self,filename,tablename):
		with open(filename) as f:
			rows = [line.rstrip('\n').split('\t') for line in f]
		assert all(len(row) == len(rows[0]) for row in rows), rows
		self.db.execute('CREATE TABLE ' + tablename + ' (' + ','.join(rows[0]) + ')')
		self.db.executemany('INSERT INTO ' + tablename + ' VALUES (' + ','.join('?' * len(rows[0])) + ')',rows[1:])

	def justload_postgres_from_csv(self,filename,tablename,withtruncate):
		assert withtruncate
		self.db.execute('DROP TABLE ' + tablename)
		self.createload_postgres_from_csv(filename,tablename)

class Base(unittest.TestCase):
	def setUp(self):
		self.folder = tempfile.TemporaryDirectory()
		self.addCleanup(self.folder.cleanup)
		self.addCleanup(os.chdir,os.getcwd())
		os.chdir(self.folder.name)
		self.db = sqlite3.connect(':memory:')
		self.addCleanup(self.db.close)
		for target, stand_in in [
			('bigquerydave_package.bqd.get_service', FakeService),
			('google.cloud.bigquery.Client', FakeBigQuery),
			('google.cloud.storage.Client', FakeStorage),
			('google.cloud.resourcemanager_v3.FoldersClient', FakeFolders),
			('bigquerydave_package.inventory.get_schemawiz', lambda: FakeSchemawiz(self.db)),
		]:
			patcher = mock.patch(target,stand_in)
			patcher.start()
			self.addCleanup(patcher.stop)
		self.out = io.StringIO()
		redirect = contextlib.redirect_stdout(self.out)
		redirect.__enter__()
		self.addCleanup(redirect.__exit__,None,None,None)

	def answers(self,*answers):
		patcher = mock.patch('builtins.input',side_effect=answers)
		patcher.start()
		self.addCleanup(patcher.stop)

	def rows(self,tablename):
		return self.db.execute('SELECT * FROM ' + tablename).fetchall()

class TestShow(Base):
	def test_iam_requests_policy_version_3(self):
		service = FakeService()

		bqd.get_policy_bindings(service, 'proj-a')

		self.assertEqual(
			FakeProjects.last_iam_policy_request,
			{'options': {'requestedPolicyVersion': 3}}
		)

	def test_estimate(self):
		self.assertEqual(bigquerydave.bq().estimate_query('SELECT 1','p.d'),123)
		self.assertEqual(FakeBigQuery.last[1].default_dataset.dataset_id,'d')

	def test_lists(self):
		self.assertEqual(bigquerydave.bq().list_bq_datasets(),['ds1'])
		self.assertEqual(bigquerydave.bq().list_bq_tables('ds1'),['t1','v1'])
		self.assertEqual(FakeBigQuery.listed,'my-default.ds1')
		bigquerydave.bq().list_bq_tables('other.ds')
		self.assertEqual(FakeBigQuery.listed,'other.ds')

	def test_projects_on_every_page(self):
		self.assertEqual(bigquerydave.gcp().list_gcp_projects(),['proj-a','proj-b'])

	def test_cost_of_a_file(self):
		with open('q.sql','w',encoding='utf-8-sig') as f:
			f.write('SELECT 2')
		with mock.patch.object(sys,'argv',['showcost','q.sql']):
			showcost.main()
		self.assertEqual(FakeBigQuery.last[0],'SELECT 2')

	def test_sample_keeps_the_last_character(self):
		self.assertEqual(showsample.bqsamples().sample_table('p','d','t1'),'1\thas tab\n')

	def test_tables_lists_all(self):
		lines = showbqtables.bqtables().get_bq_tables('p','ds1').splitlines()
		self.assertEqual(len(lines),2)
		self.assertEqual(len(lines[0].split('\t')),len(showbqtables.HEADINGS))
		self.assertTrue(lines[0].endswith('two lines'))

	def test_dataset(self):
		showbqdatasets.gcpdatasets().showds('p','ds1')
		self.assertIn('k: v',self.out.getvalue())

	def test_choose(self):
		for answer, expected in [('2','b'), ('0',None), ('-1',None), ('3',None), ('',None), ('x',None)]:
			with mock.patch('builtins.input',return_value=answer):
				self.assertEqual(bqd.choose(['a','b'],'?'),expected)

	def test_buckets(self):
		self.answers('1')
		showbuckets.bucketshow('doit')
		self.assertIn('gs://open',self.out.getvalue())

	def test_bucket_acl(self):
		self.answers('1','2')
		showbucketacl.bucketaclshow('doit')
		self.assertIn('OWNER: user-a',self.out.getvalue())


	def test_iam(self):
		self.answers('1', 'y', '')
		showiam.iamshow('doit')

		with open('proj-a_iam.tsv', encoding='utf-8') as f:
			report = f.read()

		lines = report.splitlines()

		self.assertEqual(lines[0], 'role\tmembers\tcondition')
		self.assertEqual(len(lines), 7)
		self.assertIn('roles/owner\tuser:owner@example.com\t', report)
		self.assertIn('roles/bigquery.admin\tuser:a@example.com\t', report)
		self.assertIn('roles/viewer\tuser:v@example.com\t', report)
		self.assertIn(
			'roles/viewer\tuser:c@example.com\t'
			'request.time < timestamp("2027-01-01T00:00:00Z")',
			report
		)


	def test_org_and_folder(self):
		self.assertEqual(showorg.gcp_project_ancestry().get_project_ancestry('proj-a'),'project\tproj-a\nfolder\t77\n')
		for folder_id in (77,'77','folders/77'):
			self.assertTrue(showfolders.gcp_folders().get_folder_details(folder_id).startswith('folders/77\torganizations/1\tSales\tACTIVE'))

class TestLoad(Base):
	def setUp(self):
		super().setUp()
		loadgcpprojects.gcp_projects().list_gcp_projects()
		loadgcpprojects.gcp_projects().load_table()

	def test_projects(self):
		self.assertEqual(self.rows('gcp_projects')[0][3],'A name')
		self.assertEqual(self.rows('gcp_projects')[1][5:],('',''))

	def test_resources_and_folders(self):
		resources = loadgcpprojectresources.gcp_projectresources()
		resources.load_gcp_project_resources(True)	# before the table exists
		resources.load_table()
		resources.load_gcp_project_resources(True)	# nothing new, and no second heading
		resources.load_table()
		self.assertEqual(self.rows('project_resource'),[('proj-a','project','proj-a'),('proj-a','folder','77')])

		folders = loadgcpfolders.gcp_folders()
		folders.load_gcp_folder_resources(True)
		folders.load_table()
		folders.load_gcp_folder_resources(True)
		folders.load_table()
		self.assertEqual(self.rows('folder_details'),[('77','folders/77','organizations/1','Sales','ACTIVE','t1','t2')])

	def test_datasets_tables_and_columns(self):
		datasets = loadbqdatasets.gcpdatasets()
		datasets.load_bq_datasets()
		datasets.load_table()
		self.assertEqual(self.rows('bqdatasets'),[('proj-a','ds1'),('proj-b','has not enabled BigQuery.')])
		datasets.showmissingprojects()
		self.assertIn('still to do: 0',self.out.getvalue())

		tables = loadbqtables.bqtables()
		tables.showmissingdatasets()
		self.assertIn('proj-a.ds1\nstill to do: 1',self.out.getvalue())
		tables.load_bq_tables()
		tables.load_table()
		self.assertEqual([row[:3] for row in self.rows('bqtables')],[('proj-a','ds1','t1'),('proj-a','ds1','v1')])
		tables.load_bq_tables(True)
		tables.load_table()
		self.assertEqual(len(self.rows('bqtables')),2)


		columns = loadbqtabledef.bqtabledefs()

		# Default: collect schema only, without real sample values.
		columns.get_bq_tabledef('proj-a', appendtofile=True)
		columns.load_table()

		self.assertEqual(self.rows('bqcolumns'), [
			('proj-a', 'ds1', 't1', 'id', 'INTEGER', ''),
			('proj-a', 'ds1', 't1', 'note', 'STRING', ''),
			('proj-a', 'ds1', 'v1', 'id', 'INTEGER', ''),
			('proj-a', 'ds1', 'v1', 'note', 'STRING', '')
		])

		# Explicit opt-in: sample values are retrieved when requested.
		columns.get_bq_tabledef(
			'proj-a', 'ds1', 't1',
			appendtofile=False,
			include_sample_data=True
		)

		self.assertEqual(
			columns.get_columns('proj-a', 'ds1', 't1', include_sample_data=True),
			[('id', 'INTEGER', 1), ('note', 'STRING', 'has\ttab')]
		)

		columns.get_bq_tabledef("o'brien")


	def test_passing_errors_are_not_saved(self):
		class TooMany(Exception):
			code = 429
		class Slow(Exception):
			code = 403
		for error in (ConnectionError('no network'),TooMany('slow down'),Slow('rateLimitExceeded')):
			self.assertFalse(bqd.no_access(error),error)
			with mock.patch.object(FakeBigQuery,'list_datasets',side_effect=error), mock.patch.object(FakeBigQuery,'list_tables',side_effect=error):
				self.assertEqual(loadbqdatasets.gcpdatasets().get_datasets('proj-a'),'')
				self.assertEqual(loadbqtables.bqtables().get_bq_tables('proj-a','ds1'),'')
		self.assertIn('proj-a was not saved',self.out.getvalue())

	def test_buckets(self):
		buckets = loadgcsbuckets.projectbuckets()
		buckets.loadbuckets()
		buckets.load_table()
		buckets.loadbuckets()
		buckets.load_table()
		self.assertEqual(self.rows('projectbuckets'),[('proj-a','locked'),('proj-a','open'),('proj-b','no buckets')])
		buckets.loadbuckets(False,'%-b')
		buckets.load_table()
		self.assertEqual(self.rows('projectbuckets'),[('proj-b','no buckets')])

	def test_files(self):
		files = loadgcsfiles.gcsbuckets()
		files.loadbuckets()
		files.load_table()
		self.assertEqual(self.rows('gcsbuckets'),[('proj-a','locked','no file access','',''),
			('proj-a','open','STANDARD','f.csv','9'), ('proj-b','no buckets','','','')])

	def test_table_columns_do_not_fetch_sample_data_by_default(self):
		columns = loadbqtabledef.bqtabledefs()

		with mock.patch.object(FakeBigQuery, 'list_rows') as list_rows:
						result = columns.get_columns('proj-a', 'ds1', 't1')

		self.assertEqual(
			result,
			[('id', 'INTEGER', None), ('note', 'STRING', None)]
		)
		list_rows.assert_not_called()

	def test_admins_rejects_old_table_schema(self):
		self.db.execute(
						'CREATE TABLE bqadmins (project_id TEXT, role TEXT, members TEXT)'
		)
		self.db.execute(
						"INSERT INTO bqadmins VALUES ('existing-project', 'roles/owner', 'user:existing@example.com')"
		)

		with open('admins.tsv', 'w', encoding='utf-8') as f:
						f.write('project_id\trole\tmembers\tcondition\n')
						f.write('new-project\troles/owner\tuser:new@example.com\t\n')

		inventory.load_table('admins.tsv', 'bqadmins')

		self.assertEqual(
						self.rows('bqadmins'),
						[('existing-project', 'roles/owner', 'user:existing@example.com')]
		)
		self.assertIn('outdated schema', self.out.getvalue())

	def test_admins(self):
		admins = loadprojadmins.gcpowners()
		admins.loadprojadmins(True)
		admins.load_table()
		admins.loadprojadmins(True)
		admins.load_table()
		self.assertEqual(self.rows('bqadmins'), [
						('proj-a', 'roles/owner', 'user:owner@example.com', ''),
						('proj-a', 'roles/bigquery.admin', 'user:a@example.com', ''),
						('proj-a', 'roles/bigquery.admin', 'user:conditional-admin@example.com',
						 'request.time < timestamp("2027-01-01T00:00:00Z")'),
						('proj-b', 'The caller does not have permission', '', '')
		])

	def test_menu(self):
		picked = []
		choices = [('one',lambda: picked.append(1)),('two',lambda: picked.append(2))]
		for answer in ('','3','x','2'):
			with mock.patch('builtins.input',return_value=answer):
				inventory.menu(choices)
		self.assertEqual(picked,[2])

if __name__ == '__main__':
	unittest.main()
