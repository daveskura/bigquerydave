"""
  Dave Skura, 2023

	Shared code for the load modules, which keep a list of your Google Cloud
	projects, datasets, tables and buckets in tab separated files and in Postgres.

	Needs schemawizard:  pip install bigquerydave_package[inventory]
"""
import os

def get_schemawiz():
	try:
		from schemawizard_package.schemawizard import schemawiz
	except ImportError as e:
		raise ImportError('The load modules need schemawizard.  pip install bigquerydave_package[inventory]') from e
	return schemawiz()

def get_db():
	return get_schemawiz().dbthings.postgres_db

def open_file(filename, headings, append=False):
	"""Open a tab separated file for writing, with the headings on the first line only."""
	needs_headings = not append or not os.path.exists(filename) or os.path.getsize(filename) == 0
	# postgresdave reads files in this computer's own encoding
	f = open(filename, 'a' if append else 'w', errors='backslashreplace')
	if needs_headings:
		f.write('\t'.join(headings) + '\n')
	return f

def load_table(filename, tablename):
	"""Replace the rows of a table with a file.  The table is created if it isn't there."""
	schwiz = get_schemawiz()
	if schwiz.dbthings.postgres_db.does_table_exist(tablename):
		schwiz.justload_postgres_from_csv(filename, tablename, True)
	else:
		schwiz.createload_postgres_from_csv(filename, tablename)
	print(tablename + ' loaded')

def if_table_exists(db, tablename, condition):
	"""Return a condition that reads another table, or '' when that table isn't there yet."""
	return condition if db.does_table_exist(tablename) else ''

def sql_text(value):
	"""Quote a value for use in a query."""
	return "'" + str(value).replace("'", "''") + "'"

def show_missing(db, sql):
	"""Print the rows of a query, then how many there are."""
	rows = db.query(sql) or []
	for row in rows:
		print('.'.join([str(value) for value in row]))
	print('still to do: ' + str(len(rows)))

def menu(choices):
	"""Show a menu of (description, function) and run the one picked.  Enter cancels."""
	for itemnbr, (description, _) in enumerate(choices, 1):
		print(str(itemnbr) + '. ' + description)
	print(str(len(choices) + 1) + '. Cancel.')
	answer = input('select (1-' + str(len(choices) + 1) + '): ').strip()
	print('')
	if answer.isdigit() and 1 <= int(answer) <= len(choices):
		description, function = choices[int(answer) - 1]
		print(description)
		function()
	else:
		print('do nothing')
