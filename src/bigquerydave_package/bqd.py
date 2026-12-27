"""
	Dave Skura, 2023

	Shared code for the other modules.

	Sign in once with:  gcloud auth application-default login
"""
import google.auth
from googleapiclient import discovery

SCOPES = ['https://www.googleapis.com/auth/cloud-platform.read-only']


def get_service():
	"""Connect to the Google service that lists projects, using your default sign-in."""
	credentials, _ = google.auth.default(scopes=SCOPES)
	return discovery.build('cloudresourcemanager', 'v1', credentials=credentials, cache_discovery=False)


def get_projects(service=None):
	"""Yield the details of every project you can see. Google returns them a page at a time."""
	service = service or get_service()
	request = service.projects().list()
	while request is not None:
		response = request.execute()
		for project in response.get('projects', []):
			yield project
		request = service.projects().list_next(previous_request=request, previous_response=response)


def get_projectids(service=None):
	return [project['projectId'] for project in get_projects(service)]


def get_policy_bindings(service, project_id, version=3):
	"""Return IAM policy bindings, preserving conditions and other binding details."""
	policy = (
		service.projects()
		.getIamPolicy(
			resource=project_id,
			body={'options': {'requestedPolicyVersion': version}},
		)
		.execute()
	)
	return policy.get('bindings', [])


def get_policy(service, project_id, version=3):
	"""Return who has access as a list of (role, member) pairs.

	This compatibility helper intentionally flattens bindings.
	Use get_policy_bindings() when conditional IAM information is required.
	"""
	return [
		(binding['role'], member)
		for binding in get_policy_bindings(service, project_id, version)
		for member in binding.get('members', [])
	]


def get_ancestry(service, project_id):
	"""Return the project, its folders and its organization, as a list of (type, id)."""
	details = service.projects().getAncestry(projectId=project_id).execute()
	return [(a['resourceId']['type'], a['resourceId']['id']) for a in details.get('ancestor', [])]


def no_access(error):
	"""True when Google refused the request, so asking again won't help.

	False for anything that may pass, such as a lost connection or too many requests.
	"""
	code = getattr(error,'code',None) or getattr(getattr(error,'resp',None),'status',None)
	try:
		refused = int(code) in (400,403,404)
	except (TypeError,ValueError):
		return False
	reason = str(error).lower().replace(' ','')
	return refused and 'ratelimitexceeded' not in reason and 'quotaexceeded' not in reason

def show_error(name,error):
	"""Print an error, and say so when the item is left out of the file.  Returns True when it was refused for good."""
	print(str(error))
	if no_access(error):
		return True
	print(name + ' was not saved. Use the missing only choice to try it again.')
	return False

def tsv_line(values):
	"""Join values with tabs. Tabs and line breaks inside a value become spaces, and None is blank."""
	return '\t'.join(['' if v is None else ' '.join(str(v).split()) for v in values]) + '\n'


def choose(items, prompt):
	"""Show a numbered list and return the item picked, or None."""
	for itemnbr, item in enumerate(items, 1):
		print(str(itemnbr) + ') ' + str(item))
	print('')
	answer = input(prompt).strip()
	print('')
	if answer.isdigit() and 1 <= int(answer) <= len(items):
		return items[int(answer) - 1]

	print('Nothing selected.')
	return None
