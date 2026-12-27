
"""
	Dave Skura

	Pick a project and show who has access to it, or save that to a file.

	py -m bigquerydave_package.showiam
"""
from bigquerydave_package import bqd


class iamshow:
	def __init__(self, action=''):
		self.policy = ''
		if action != '':
			self.show()

	def get_policy(self, project_id, version=3):
		"""Return a tab-separated IAM report, including conditional bindings."""
		self.policy = 'role\tmembers\tcondition\n'

		bindings = bqd.get_policy_bindings(bqd.get_service(), project_id, version)

		for binding in bindings:
			condition = binding.get('condition') or {}
			condition_text = condition.get('expression', '')

			for member in binding.get('members', []):
				self.policy += bqd.tsv_line([
					binding['role'],
					member,
					condition_text
				])

		return self.policy

	def savepolicyfile(self, projectid, csvfilename=''):
		csvfilename = csvfilename or projectid + '_iam.tsv'
		policy = self.get_policy(projectid)
		with open(csvfilename, 'w', encoding='utf-8') as f:
			f.write(policy)
		print('saved ' + csvfilename)

	def show(self):
		projectid = bqd.choose(bqd.get_projectids(), 'select project: ')
		if not projectid:
			return

		if input('Save to file y/n ? ').strip().upper() == 'Y':
			self.savepolicyfile(projectid, input('filename ? (' + projectid + '_iam.tsv): ').strip())
		else:
			print(self.get_policy(projectid))


if __name__ == '__main__':
	iamshow('doit')
